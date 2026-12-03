# ADAM Integration — CRYPTIC Universal Mining

**Project title:** CRYPTIC  
**Architecture:** ADAM / NEXUS / GAIA  
**Contract:** `cryptic.universal-mining.v1`  
**Status:** additive integration contract; adapter activation remains separately gated.

## Purpose

ADAM coordinates the six discovery domains while preserving every source artifact, branch, observation, and prior decision. The mining layer discovers candidate knowledge and relationships; ADAM decides what may be admitted into durable verified state.

## Discovery domains

| Domain | Discovery scope | Required evidence |
|---|---|---|
| Knowledge | Documents, research, equations, algorithms, technical decisions | Source reference, retrieval time, digest, extraction method |
| Repository | Repositories, branches, commits, files, dependencies, tests | Owner/repository, ref, commit SHA, path, content digest |
| Data | Structured observations, anomalies, correlations, time series | Source schema, observation time, normalization, digest |
| Digital assets | Public chain metadata, addresses, transactions, tokens, asset identity | Chain/network identity, canonical asset reference, block/finality context |
| Computational | Algorithms, solver runs, optimization, multiway branches | Inputs, constraints, revision, measured outputs, independent verifier |
| Infrastructure | Authorized nodes, storage, network and compute capacity | Enrolled node identity, scope, timestamp, telemetry provenance |

## ADAM lifecycle

```text
DISCOVER
  -> CAPTURE SOURCE PROVENANCE
  -> NORMALIZE WITHOUT OVERWRITING
  -> HASH ARTIFACT + OBSERVATION
  -> CORRELATE EXACT IDENTIFIERS
  -> PROPOSE REUSABLE IMPROVEMENT
  -> VALIDATE INDEPENDENTLY
  -> APPEND RECEIPT
  -> PROMOTE THROUGH ADAM GATES
  -> DISTRIBUTE COMPATIBLE INTEGRATION
```

The existing ADAM gate sequence remains authoritative:

1. **Observe** — retain the raw source reference and the exact observation.
2. **Propose** — describe a candidate improvement without granting it authority.
3. **Validate** — run tests, independent verification, policy checks, and provenance review.
4. **Promote** — admit only the validated change and append its receipt.

## Record model

Each observation should retain:

- `observation_id` — unique observation event identity;
- `artifact_id` — content-derived identity;
- `domain` and `source_id`;
- source repository, branch/ref, commit and path when applicable;
- observed-at timestamp and source schema;
- payload SHA-256 and canonicalization version;
- evidence state: `observed`, `correlated`, `verified`, or `rejected`;
- related observation IDs and the exact correlation rule;
- verification receipt and ADAM decision reference when available.

Exact duplicate content may share an `artifact_id`, but every observation remains a separate event with its own provenance. Correlation is not ownership, causation, or proof of control.

## Non-destructive multiway preservation

- Never delete, rewrite, or silently replace source files, branches, commits, or prior receipts.
- Preserve divergent branches as independently addressable candidates.
- Deduplication may index equivalence; it must not discard source evidence.
- Synthesis creates a new artifact linked to its parents; it does not mutate the parents.
- A failed promotion leaves the prior verified state intact and appends a rejection or failure receipt.
- Unknown status remains unknown; no score or status is upgraded without evidence.

## Digital-asset boundary

Digital-asset mining is read-only by default. It may inventory public addresses, chain identifiers, transaction hashes, token metadata, and balances through explicitly authorized public/read-only adapters.

It must not collect or expose private keys, mnemonic phrases, seed phrases, passwords, API credentials, or signing material. It must not unlock another person's wallet, sign transactions, or initiate transfers. An inactive address is not proof of abandonment, ownership, recoverability, or permission. Recovery actions require independently established authority and a separate explicit approval.

## Cross-repository integration

- **CRYPTIC** — canonical discovery contracts, provenance, verification and mining orchestration.
- **Cryptic browser runtime** — operator panel and local bridge request surface; bridge acceptance is not discovery verification.
- **Project-NexusCryptic / ADAM** — repository graph, branch preservation, evidence admission and promotion gates.
- **NEXUS-SENTINEL-LEDGER** — append-only receipts, policy checks and remedy evidence.
- **Gaia-The-Nexus-Generation** — factory scheduling, compute allocation and delivery telemetry.

Each repository keeps its own identity and specialized code. Shared contracts are versioned; integrations are added through repository-specific adapters and review branches.

## Braille identity line

⠉⠗⠽⠏⠞⠊⠉ ⠥⠝⠊⠧⠑⠗⠎⠁⠇ ⠍⠊⠝⠊⠝⠛

## Completion criteria

A domain is operational only when its adapter is registered, read-only scope is proven, bounded execution is tested, provenance is recorded, errors are observable, and its independent verification path passes. This document defines the integration contract; it does not claim that all adapters are live.
