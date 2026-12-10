# NEXUS NCBRE ↔ ADAM Admission Contract v1

**Status:** contract-only; no automatic promotion or repository cascade.

NCBRE may submit a candidate job, integration, or release proposal into the ADAM governance cycle:

**Observe → Propose → Validate → Promote**

## Evidence packet

A proposal must include:
- exact source repository and commit;
- requested capability and declared boundary;
- authorization decision;
- resource/capacity budget;
- test and independent verification evidence;
- security/privacy review;
- receipt-chain reference;
- unresolved limitations and rollback plan.

## Admission rules

Authorization, Capacity, Verification, Boundary, and Provenance/privacy are independently evaluated. A parent status cannot hide a failed or unknown child check. Missing evidence remains YELLOW; a failed required predicate is RED.

## Non-destructive rule

ADAM may record and evaluate proposals. NCBRE must not self-promote, force-push, rewrite historical branches, or dispatch cross-repository writes based only on a mining event. Any promotion requires explicit policy approval and an auditable receipt.
