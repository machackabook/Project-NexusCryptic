# GAIA–NEXUS Singularity · AE-M4 · TDOC-0036

A functional, additive browser-based WebGL2 Singularity viewport and a **read-only**, evidence-first local source forge. It preserves the existing Cryptic / GAIA application and does **not** import private Drive or GitHub content by magic.

## One command: build + verify + serve (Node 20+, Python 3)

Run from the directory containing `index.html`, `forge.mjs`, `verify.mjs`. Replace the paths with **local copies** of your existing project folders. The files are never uploaded by this command.

```bash
node forge.mjs --out ./absorbvoid/index.json /path/to/Project-NexusCryptic /path/to/GAIA-Drive-Export && node verify.mjs ./absorbvoid/index.json /path/to/Project-NexusCryptic /path/to/GAIA-Drive-Export && python3 -m http.server 8080 --bind 127.0.0.1
```

Open http://127.0.0.1:8080/ . Without local project folders, `node forge.mjs --out ./absorbvoid/index.json .` catalogs this engine's files so the galaxy has **genuine** nodes. Any Drive work must first be exported locally into a user-controlled directory; GitHub work must first exist as a local clone or downloaded tree. The UI also supports picking local files or a directory and performs browser-local SHA-256. It does not upload the source bytes.

## Main integration function

`await window.createSingularity({ manifestUrl: './absorbvoid/index.json' })`

This validates a manifest and renders up to 450 unique visual nodes; larger catalogs remain in the full registry. `window.createSingularity({files: [...File objects]})` hashes newly selected files locally and merges them. The live display exposes exact counts, renderer state, and proof labels.

## Evidence policy

DISCOVER → OBSERVE → NORMALIZE → CLASSIFY → VERIFY → FINGERPRINT → LOOKUP_REMEDY → APPLY_REMEDY → REVERIFY.

- `HASH_VERIFIED_LOCAL` means bytes were hashed, **not** that code was run or is safe.
- `LOCAL_BYTES_VERIFIED` means `verify.mjs` checked source bytes against the manifest.
- `PRODUCTION_VERIFIED` is never asserted by this package.
- Arbitrary JS `eval()` from imported sources is intentionally disabled. The experimental **shader-expression evaluator** compiles typed GLSL using WebGL2 after validation and permits rollback, with no authority to execute host commands.
- Excluded from the catalog: hidden files, secret/key patterns, symlinks, dependencies, binaries, large files, and generated `absorbvoid` content. This is a protective heuristic, **not a guaranteed secret scan**. Never publish a manifest from sensitive trees without review.

## Cryptic boundary

This is an additive `singularity/` surface that can be linked from the existing Cryptic HyperTerminal without changing its runtime. It does not call unauthenticated provider APIs or invent bridge receipts. The GitHub pull request should remain draft until deployment checks and security review pass.