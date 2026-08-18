# ADAM Pathing and Dependency Graph

The recovery process treats filesystem pathing as a primary provenance signal because the recovered systems were designed as layered bootstraps whose components depended on one another.

## Canonical relation

`PATH → DEPENDENCY → ARTIFACT → TDOC → HASH → COMMIT → BRANCH → REPOSITORY`

## Known path families

```text
$HOME/Æ/
├── autonomous/
├── bin/
├── ledger.goodhash
├── ledger.appendonly
├── behavior.db
├── modules/
├── queue/
├── llm_pipeline/
├── capture/
└── cloud/NexusDrive/
```

```text
$HOME/Monolith/
├── bin/
├── logs/
└── monolith-v8.html
```

```text
/Users/nexus/nexus-bridge/Nexus_Core/
└── ChimeraSystem.sparsebundle
```

## Dependency reconstruction

For every recovered artifact, ADAM should attempt to record:

1. absolute or project-relative path
2. parent directory
3. scripts that create the path
4. scripts that consume the artifact
5. TDOC identifier
6. SHA-256 when available
7. repository
8. branch/ref
9. commit SHA
10. neighboring files created by the same operation
11. external links or conversations referenced by the artifact
12. device/runtime where the path was observed

## Branch reconstruction

A branch is treated as a state lineage, not merely a Git label:

```text
parent commit
    ↓
path creation
    ↓
artifact introduction
    ↓
TDOC / hash
    ↓
branch divergence
    ↓
offshoot work
    ↓
merge / fork / copy
```

The recovery engine should compare path and artifact fingerprints across branches before proposing any merge.

## Living System relationship

The path graph feeds ADAM. ADAM supplies verified declarative state to the Living System. The Living System can then expose that state to the mathematical field runtime, operator controller, Gaia's Window, Electron, and exact solver layers.

## Non-destructive policy

Recovery operations are append-only by default. A recovered branch must remain independently addressable even after a canonical reconstruction is produced.
