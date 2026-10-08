# CRYPTIC Communications — Universal Access Point

**Current review target:** [Routing Table v6.0](routing-table/v6.0/README.md) · [Mandatory TDOC template](routing-table/v6.0/docs/TDOC_CANONICAL_V6.md) · [macOS migration](routing-table/v6.0/docs/MACOS_MIGRATION.md) · [Android DEV APK source](routing-table/v6.0/android/)

**Predecessor preserved:** [v5.5 routing table](routing-table/v5.5/README.md), including its [legacy archive](routing-table/v5.5/legacy/).

This access point joins Samsung/Chromebook profiles and prior ADAM/Synapse/GAIA artifacts through **device-aware adapters and linear versioned TDOC receipts**. It does **not** grant access to a disabled Crostini container, mount an APFS sparsebundle, publish private credentials, automatically pair Tailscale/SSH or provide unrestricted remote execution.

The Android application is a Storage Access Framework client for explicitly selected Drive/Files documents and Quick Share handoffs. A compiled APK must first pass the [GitHub Actions debug build](../../.github/workflows/cryptic-dev-apk.yml); production promotion requires on-device evidence and review.

The v6 source is currently on the `feature/cryptic-routing-table-v5-5` review branch, not yet merged to `main`.
