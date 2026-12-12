# GAIA OMNIMESH Runtime Integration Contract v1

Status: proposed adapter contract; upstream implementation remains under review in [Cryptic PR #35](https://github.com/machackabook/Cryptic/pull/35).

## Component boundaries

- GPUComputeProvider: discover and invoke explicitly installed compute providers; no assumed hardware and no synthetic fallback.
- EvolutionThread: Observe → Propose → Validate → Promote, with static validation, isolated execution, regression checks, separate CAIN/ABEL evidence, explicit authorization, and append-only receipts.
- CompactTargetEngine: decode Bitcoin compact targets and verify the 80-byte header proof-of-work. Full consensus and network acceptance remain separate.
- OmniMeshTransport: authenticated mTLS receipt transport; no remote execution authority implied.
- TDOC-CRYPTIC-QUINE: deterministic file manifest and integrity verification; signing and publisher identity require a separate signature trust chain.

## ADAM gates

ORCHBENCH → LIVE_EXECUTION → ADAM_PROOF_GATES → PRODUCTION_VERIFIED → ARCHBENCHSHOP.

The upstream library does not itself promote code or execute a proposal. The ADAM orchestrator owns authorization, sandboxing, regression evidence, independent CAIN/ABEL checks, and append-only provenance. Missing evidence blocks promotion.

## Integration rules

1. Preserve this repository's existing ADAM history and runtime.
2. Consume the upstream implementation only after its PR is merged and CI is successful.
3. Pin an immutable commit or signed release; do not follow a moving branch.
4. Validate every adapter against this contract before runtime registration.
5. Record source hash, version, test evidence, and operator authorization in the ledger.
6. Never interpret proof-of-work as block consensus or network acceptance.

No live GPU, mesh node, miner, or autonomous evolution worker is activated by this contract.
