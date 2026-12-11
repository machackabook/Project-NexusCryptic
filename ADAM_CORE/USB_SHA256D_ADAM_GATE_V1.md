# ADAM USB ASIC Evidence Gate v1

Pipeline: OBSERVE → REPRODUCE → VALIDATE → ACCOUNT → POOL_VERIFY → CONSENSUS_VERIFY → CHAIN_VERIFY → PROMOTE.

Required observations: exact source commit for CRYPTIC driver and NCBRE adapter; enrolled host/device identity and mining scope; miner model, VID/PID, chipset, firmware and driver digest; authenticated job identity, network, header prefix, target, nonce interval and expiry; gateway receipt with exact 80-byte header, nonce and independently recomputed SHA256d; driver attempt/telemetry provenance; append-only ledger sequence/hash; pool response if submitted; Bitcoin node consensus and active-chain observations.

Cain reproduces header serialization, SHA256d, target comparison, nonce range, receipt digest and lineage. Abel independently challenges job freshness, device authorization, pool evidence, node validation, chain status and driver provenance. Neither trusts a producer verified flag.

Unknown driver, stale job, invalid nonce/digest, broken ledger link, absent pool response, failed consensus, or absent chain evidence blocks the corresponding later state. Unknown remains unknown. Rejection appends a new event; it never rewrites history. WORK_VERIFIED cannot become CHAIN_CONFIRMED without independent node evidence.
