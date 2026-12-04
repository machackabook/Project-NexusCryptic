// CRYPTIC v6.0 macOS/ChromeOS/Linux/Windows-safe Synapse compatibility facade.
// This intentionally does NOT import legacy synapse_core.js (which auto-initializes).
import os from 'node:os';
import path from 'node:path';
import fs from 'node:fs';

const platform = os.platform();
const operatorRoot = process.env.CRYPTIC_HOME || path.join(os.homedir(), 'Æ', 'cryptic-universal');
const legacyBundle = process.env.NEXUS_SPARSEBUNDLE_PATH || '';
const componentRoot = path.join(operatorRoot, 'synapse-components');
const bundleExists = legacyBundle ? fs.existsSync(legacyBundle) : false;
const bundleType = bundleExists ? (fs.statSync(legacyBundle).isDirectory() ? 'directory' : 'file') : 'not_observed';
const snapshot = {
  schema: 'cryptic.synapse.compat.v6',
  runtime: platform === 'darwin' ? 'macos' : platform === 'win32' ? 'windows' : platform === 'linux' ? 'linux' : 'unknown',
  original_source: 'synapse_core.js',
  compatibility_mode: 'diagnostic_only',
  componentRoot,
  legacySparseBundle: legacyBundle ? { configured: true, exists: bundleExists, type: bundleType, mounted: 'not_verified' } : { configured: false },
  preboot_access: 'disabled',
  resize: 'disabled',
  auto_initialization: 'disabled',
  requirements: 'explicit operator configuration and verified per-device permissions'
};
if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(new URL(import.meta.url).pathname)) {
  console.log(JSON.stringify(snapshot, null, 2));
}
export { snapshot };