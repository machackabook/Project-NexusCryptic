# GAIA Spatial Mesh v6 — Deployment Track
Release scope: authenticated WebSocket signaling, browser-based WebRTC duplex audio, Web Audio HRTF spatial render, user-initiated Web Bluetooth GATT / WebUSB device selection, read-only GAIA Telemetry v5.1 health bridge.

**Deployment status:** Source bundle is supplied separately as `GAIA_SPATIAL_MESH_v6.0.0.zip` for hardware/operator review. This repository branch holds the evidence-gated CI contract. CI intentionally fails until the operator imports `gaia_spatial_mesh_v6.py` and `spatial_mesh.html` under `spatial-audio/v6/` with the bundled README. Failing closed is preferable to marking an uninstalled system production verified.

## Target topology
Samsung A15 (Termux/Chrome), GAIASWINDOW (Windows), and Chromebook (Linux/Chrome) join the same HTTPS/WSS signaling hub using a separately provisioned strong session key. They exchange encrypted WebRTC media and render each remote participant through browser Web Audio positioning controls. Windows/GitHub-runner checks do NOT verify Windows 8.1 compatibility or physical device behavior.

## Boundaries
No automatic updates to personal devices, no passwords or certificates committed, no Amazon Sidewalk passthrough, no direct Echo BLE audio, no Fire TV/ADB pairing, and no unattended microphone/USB authorization. Echo A2DP is an operating-system speaker sink where the exact model supports it; Alexa control requires a separately authorized skill/add-on. Fire TV requires a supported media receiver or user-configured playback path. Sidewalk sensor data requires provisioned AWS IoT Core for Amazon Sidewalk endpoints, not speaker PCM.

## Promotion
ORCHBENCH → LIVE_EXECUTION → ADAM_PROOF_GATES → PRODUCTION_VERIFIED → ARCHBENCHSHOP. Do not promote on CI-only evidence; capture physical playback, duplex mic, echo cancellation, latency, and transport proof receipts.
