#!/usr/bin/env node
/** Recalculate the manifest's hashes against local source roots. Never executes source code. */
import {promises as fs, createReadStream} from 'node:fs';
import {createHash} from 'node:crypto';
import path from 'node:path';
const args=process.argv.slice(2);
if(args.length<2){console.error('Usage: node verify.mjs <absorbvoid/index.json> <source-1-folder> [source-2-folder ...]');process.exit(2);}
const manifestPath=path.resolve(args[0]);const raw=await fs.readFile(manifestPath);const doc=JSON.parse(raw);
if(doc.schema!=='gaia.singularity.manifest.v1' || !Array.isArray(doc.entries))throw Error('Unsupported or invalid manifest');
const receiptPath=path.join(path.dirname(manifestPath),'receipt.json');
let receipt=null;try{receipt=JSON.parse(await fs.readFile(receiptPath,'utf8'));}catch{}
const manifestHash=createHash('sha256').update(raw).digest('hex');
if(receipt && receipt.manifestSha256!==manifestHash)throw Error('Manifest receipt hash mismatch');
const roots=new Map(args.slice(1).map((r,i)=>[`source-${i+1}`,path.resolve(r)]));
let pass=0; const failures=[]; const seen=new Set();
for(const e of doc.entries){
 if(!e || typeof e.root!=='string' || typeof e.relative!=='string' || typeof e.sha256!=='string' || !/^[0-9a-f]{64}$/.test(e.sha256)){failures.push('INVALID_ENTRY');continue;}
 const base=roots.get(e.root);if(!base){failures.push(`UNMAPPED_ROOT ${e.root}`);continue;}
 const rel=e.relative.split('/');if(rel.some(s=>s==='..'||s==='.'||!s) || path.isAbsolute(e.relative)){failures.push(`UNSAFE_PATH ${e.path}`);continue;}
 const full=path.resolve(base,...rel);if(!full.startsWith(base+path.sep)){failures.push(`ESCAPE ${e.path}`);continue;}
 if(seen.has(e.path)){failures.push(`DUPLICATE_PATH ${e.path}`);continue;}seen.add(e.path);
 try {const st=await fs.lstat(full);if(!st.isFile() || st.isSymbolicLink() || st.size!==e.bytes){failures.push(`SIZE_OR_TYPE ${e.path}`);continue;}
  const hash=createHash('sha256'); await new Promise((resolve,reject)=>{const stream=createReadStream(full);stream.on('data',c=>hash.update(c));stream.on('error',reject);stream.on('end',resolve);});
  if(hash.digest('hex')!==e.sha256){failures.push(`HASH_MISMATCH ${e.path}`);continue;} pass++;
 }catch(err){failures.push(`READ_ERROR ${e.path}: ${err.code||err.message}`);}
}
console.log(JSON.stringify({status:failures.length?'BLOCKED':'LOCAL_BYTES_VERIFIED',verified:pass,expected:doc.entries.length,manifestSha256:manifestHash,receipt:!!receipt,failures},null,2));
if(failures.length)process.exitCode=1;
