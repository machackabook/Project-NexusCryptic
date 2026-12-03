# CRYPTIC Pathing & Feature Integration — ADAM Admission

**Contract:** `cryptic.universal-mining.v1`  
**Source:** https://github.com/machackabook/Project-NexusCryptic/blob/enhancement/universal-mining-adam-v1-20261203/ADAM_CORE/UNIVERSAL_MINING_INTEGRATION.md

| Feature | Contract element | Path | Integration |
|---|---|---|---|
| Discovery domains | Six-domain table | `ADAM_CORE/UNIVERSAL_MINING_INTEGRATION.md` | Defines evidence requirements per lane |
| Admission lifecycle | Observe → Propose → Validate → Promote | same | Promotion remains gated |
| Observation identity | observation_id / artifact_id | same | Separate event identity from content identity |
| Branch preservation | Non-destructive multiway rules | same | Divergent branches and rejected attempts remain addressable |
| Admission configuration | universal mining manifest | `ADAM_CORE/universal_mining_manifest.json` | Declares gates, policy and source capabilities |

## Canonical function handoff

- Discovery producer: `UniversalMiningEngine.register_source()` and `UniversalMiningEngine.run()` in https://github.com/Azazeleous/CRYPTIC/blob/enhancement/universal-mining-v1-20261203/src/mining/universal.py.
- Receipt validator contract: https://github.com/machackabook/NEXUS-SENTINEL-LEDGER/blob/enhancement/universal-mining-receipts-v1-20261203/schemas/cryptic.universal-mining-receipt.v1.schema.json.
- Factory consumer: https://github.com/machackabook/Gaia-The-Nexus-Generation/blob/enhancement/cryptic-universal-mining-factory-v1-20261203/factory/cryptic-universal-mining-v1.json.

## Important distinction

This branch defines the ADAM integration contract and gate semantics. It does not activate a production admission service or bypass existing authorization.