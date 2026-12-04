#!/usr/bin/env node
/** GAIA NEXUS AE-M4: read-only local source discovery + content-hash catalog. */
import {createHash} from 'node:crypto';
import {promises as fs, createReadStream} from 'node:fs';
import path from 'node:path';
import {pipeline} from 'node:stream/promises';

const EXCLUDED = new Set(['.git','.svn','node_modules','.next','dist','build','target','venv','.venv','__pycache__','.cache','vendor','.terraform','.gradle','coverage','.idea','.vscode','absorbvoid']);
const ALLOWED = /\.(?:html?|css|js|mjs|cjs|jsx|ts|tsx|json|jsonl|md|txt|glsl|vert|frag|wgsl|py|rs|go|java|sh|ps1|yml|yaml|toml|xml|svg)$/i;
const RESTRICTED = /(^|[./_-])(?:secret|password|credential|private.?key|id_rsa|id_ed25519|token|\.env|\.npmrc|\.pypirc|\.ssh|keychain|wallet|seed.?phrase)(?:[./_-]|$)/i;
const MAX_FILES=12000, MAX_SIZE=8*1024*1024, MAX_DEPTH=24;
const args=process.argv.slice(2);
let out='absorbvoid/index.json';
const roots=[];
for(let i=0;i<args.length;i++) { if(args[i]==='--out'){ out=args[++i]; if(!out) throw Error('Missing --out path'); } else if(args[i]==='--help') {console.log('Usage: node forge.mjs --out ./absorbvoid/index.json <local-project-folder> [...]');process.exit(0);} else roots.push(args[i]); }
if(!roots.length) roots.push('.');
const entries=[];let skipped=0,dirs=0, errors=[];
async function digest(file){return new Promise((resolve,reject)=>{const h=createHash('sha256');const s=createReadStream(file);s.on('error',reject);s.on('data',c=>h.update(c));s.on('end',()=>resolve(h.digest('hex')));});}
async function walk(root,rel,rootLabel,depth) {
  if(depth>MAX_DEPTH) {skipped++;return;}
  const folder=path.join(root,rel);let items;
  try{items=await fs.readdir(folder,{withFileTypes:true});}catch(e){errors.push(`${rootLabel}/${rel}: ${e.code||'READ_ERROR'}`);return;}
  dirs++;
  items.sort((a,b)=>a.name.localeCompare(b.name));
  for(const item of items){
    if(entries.length>=MAX_FILES){skipped++;return;}
    const name=item.name;
    if(item.isSymbolicLink() || EXCLUDED.has(name) || name.startsWith('.') || RESTRICTED.test(name)) {skipped++;continue;}
    const next=path.join(rel,name);
    if(item.isDirectory()){await walk(root,next,rootLabel,depth+1);continue;}
    if(!item.isFile() || !ALLOWED.test(name)){skipped++;continue;}
    try {const stat=await fs.stat(path.join(root,next));if(stat.size>MAX_SIZE){skipped++;continue;}
      const sha=await digest(path.join(root,next));const p=next.split(path.sep).join('/');
      entries.push({id:sha,hash:sha,sha256:sha,label:name,name,path:`${rootLabel}/${p}`,relative:p,root:rootLabel,bytes:stat.size,status:'HASH_VERIFIED_LOCAL'});
    } catch(e){errors.push(`${rootLabel}/${next}: ${e.code||'HASH_ERROR'}`);}
  }
}
for(let i=0;i<roots.length;i++){const root=path.resolve(roots[i]);const st=await fs.stat(root);if(!st.isDirectory())throw Error('Input must be a directory: '+root);await walk(root,'',`source-${i+1}`,0);}
entries.sort((a,b)=>a.path.localeCompare(b.path));
const unique=new Set(entries.map(x=>x.sha256)).size;
const doc={schema:'gaia.singularity.manifest.v1',version:'4.0.0',generatedAt:new Date().toISOString(),sourceRoots:roots.map((_,i)=>`source-${i+1}`),entries,stats:{files:entries.length,uniqueHashes:unique,skipped,folders:dirs,errors}};
await fs.mkdir(path.dirname(path.resolve(out)),{recursive:true});
await fs.writeFile(out,JSON.stringify(doc,null,2)+'\n',{flag:'w',mode:0o600});
const manifestSha=createHash('sha256').update(await fs.readFile(out)).digest('hex');
const receipt={schema:'gaia.singularity.receipt.v1',manifestSha256:manifestSha,manifest: path.basename(out),files:entries.length,uniqueHashes:unique,errors,verification:'MANIFEST_GENERATED_NOT_PRODUCTION_VERIFIED'};
const receiptPath=path.join(path.dirname(out),'receipt.json');await fs.writeFile(receiptPath,JSON.stringify(receipt,null,2)+'\n',{mode:0o600});
console.log(JSON.stringify({manifest:out,receipt:receiptPath,manifestSha256:manifestSha,...doc.stats},null,2));
if(errors.length)process.exitCode=2;
