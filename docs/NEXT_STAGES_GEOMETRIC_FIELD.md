# Next Stages: Geometric Field Runtime Integration

**Date:** 2026-10-18  
**Context:** Enhancement of LLM-driven parametric geometry morphing (torus, infinity/lemniscate, Hamiltonian, triangular, +extensions) into the Nexus / Gaia Mathematical Field Runtime.
Session holds advanced on gaia-visualizer to stage 721 (full update(t) kernel held as pinned session source). Paste not rewritten. Sibling living-bibliography-continuity-engine advanced to HOP-722 holding external drivers (gravityPull, toroidalWeave).

## Immediate Enhancements Delivered
- Extracted and hardened the core `update(t)` particle logic into a reusable `GeometricFieldParticle` + `GeometricFieldManager`.
- Added Möbius strip and helical forms (runtime only; not session).
- Reduced per-frame allocations via cached Vector3 (sessionMode uses fresh Vector3 for stage 637/602 holds).
- Adaptive lerp factor and optional quaternion alignment (disabled in sessionMode).
- Explicit shared uniforms (`uTime`, `uGravity`) for future shader work.
- Geometry validation and console logging for LLM state changes.
- **2026-10-14:** Added `sessionMode` option to force exact chat-paste formulas matching stages 631-639 holds. Default remains enhanced.

## Stage 1 — Integration (Current Sprint)
1. Place `geometric_field_renderer.js` under `app/visualization/` or `Resonance/field/`.
2. Wire into existing ecosystem orchestration (`ECOSYSTEM_INTEGRATION.js` / Quantum Orchestrator).
3. Expose `setGeometry(name)` and `setState({gravityPull, toroidalWeave})` via the LLM bridge / MCP tools.
4. Add a simple HTML/Three.js demo scene that cycles geometries on a timer or keyboard.
5. Optional: expose `sessionMode: true` for verification against session pins.

## Stage 2 — Mathematical Field Depth
1. Replace hard-coded parametric equations with a declarative field description consumed by both solver and renderer (aligns with ADAM_CORE Mathematical Field Runtime).
2. Support Clifford / quaternion rotors for orientation.
3. Add SDF / implicit surface sampling for hybrid particle + volume rendering.
4. Certificate residuals: compute and expose how closely the particle cloud matches the ideal parametric surface.

## Stage 3 — LLM Control Surface
1. Structured output schema for `targetState`:
   ```json
   {
     "geometry": "infinity",
     "parameters": { "major": 12, "minor": 4, "twist": 1.2 },
     "forces": { "gravityPull": 1.4, "toroidalWeave": 0.8 },
     "transition": "smooth"
   }
   ```
2. Multi-geometry blending (lerp between two parametric forms).
3. Audio / gesture forcing mapped to `state` uniforms.
4. Group consciousness synchronization: multiple clients share the same `targetState` via the harmonic network.

## Stage 4 — Performance & Runtime Targets
- InstancedMesh for >1k particles.
- WebGPU compute shader path for position updates (GPU/WebGPU target listed in ADAM).
- Offscreen branch states for speculative geometry evaluation.
- Integration with Wolfram for exact symbolic validation of parametric forms.

## Stage 5 — Recovery & Provenance
- Hash the renderer module and register it in ADAM_CORE/state.json.
- Add TDOC entry linking the geometric field to the Chronosphere / Mindstone canvas.
- Ensure the module is included in the cascade/sync workflows from `nexus-repo-sync`.

## Sibling Continuity Note (2026-10-18 20:10 CDT)
Sibling gaia-visualizer advanced to **stage 721**: hold full update(t) kernel as pinned session source of truth. Living path may optimize allocations. Prior holds: phi unread (720), lerp alpha 0.05 + Vector3 alloc (719), torus tube (718), triangular floor (717), hamiltonian hScale=major (716), infinity denom (715), switch sole four-case (714), major/minor before switch (713), uniforms order (712), theta step (711). Session hash beec41f1 held. Living path continues enhancements. Next compiled stages: 722 (external drivers), 723 (geometry dispatcher), 724 (radius formulas). living-bibliography-continuity-engine advanced to HOP-722. This document remains the higher-level field integration roadmap; the hop-by-hop holds live on gaia-visualizer / The-Hive / bibliography.

## Acceptance Criteria
- Particle field morphs between all supported geometries without allocation spikes (except pure sessionMode stage-637/602 path).
- LLM can set geometry and force parameters in <100 ms round-trip.
- Visual state remains stable under gravityPull in [0.2, 3.0].
- Module is referenced from ADAM_CORE and survives repository advancement workflows.
- sessionMode reproduces exact session paste formulas for verification.

## Immediate Next Action
Continue waterfall to continuity-ledger-cycle. Geometric field renderer integration remains open for Stage 1. Session holds continue hop-by-hop on visualizer and siblings.
