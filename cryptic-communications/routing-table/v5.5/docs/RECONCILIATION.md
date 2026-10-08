# NEXUS / GAIA / ADAM reconciliation v5.5

The new Cryptic Routing Table is a compatibility layer, **not a rewrite** of historical projects. It deliberately does not run old macOS launcher scripts, reconfigure devices, or assume remote mounts exist. This document inventories integration seams and states their evidence requirements.

| Previous subsystem | Existing anchor | Integration action | Runtime proof |
|---|---|---|---|
| ADAM | `ADAM_CORE/README.md` | call `cryptic-route doctor --repo-root <checkout>` | anchor observed; ledger validated |
| Recovery anchors | `ADAM_CORE/RECOVERY_ANCHORS.md` | preserve, link | artifact path plus source digest |
| Gemini engram mesh | `app/storage/gemini.md` | reference, no overwrite | independent ledger audit |
| Synapse / Chimera | `synapse_core.js`, `launch_chimera.sh` | catalogue only; platform-dependent | host-specific gates |
| Samsung pipe | `legacy/tdoc_nexus_mesh_pipe_v5_4.sh` | preserve + accept v5.4 data packets | export→quarantine→replay rejection |
| ChromeOS UI | `legacy/nexus_chrome_satellite_v5.3.html` | offline/manual manifest handoff | browser runtime evidence |
| MIDI/voice | `legacy/nexus_midi_voice_v5_4.html` | preserve web-permission boundary | device MIDI and speech tests |
| Cloud preflight | `legacy/nexus_chatgpt_cloud_preflight_v5.1.sh` | inspect capacity/tools | run on named device |
| Tailscale | Android apps / Linux CLI if available | overlay underlay, no implicit SSH grants | both peers visible and authenticated |
| Drive / Shared with me | manual offline file exchange | quarantine, no implicit sender authentication | observed sync + ACL |
| OTA/PXE | future home LAN imaging service | manifests only, disabled writes | backup and physical approval |

The **next** release may add tested adapters for live SSH receive and Drive metadata once real on-device outputs are captured. Do not assert automatic bidirectional file sync or uninterrupted Chromebook headless execution without those receipts.