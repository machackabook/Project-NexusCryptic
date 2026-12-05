# AZAZEL Voice — Product Design Brief

**Product:** AZAZEL Voice  
**Platform:** CRYPTIC COMMSAT  
**Brief ID:** TDOC-COMMSAT-DESIGN-001  
**Status:** Design handoff; no prototype generated.

## User outcome

A Cryptic member can enroll a trusted device, find another enrolled member, send an end-to-end encrypted message, and place a private IP voice call. The interface must make device trust and transport state understandable without implying that private IP service is a public telephone service.

## Primary user journey

1. Authenticate to a Cryptic account.
2. Enroll or select a trusted device.
3. Verify device fingerprint / pairing confirmation.
4. Open the private directory.
5. Start a conversation or voice call.
6. See clear message and call lifecycle receipts.
7. Manage device trust, active sessions, and recovery.

## Required screens

- Identity and device enrollment.
- Trusted device list and revocation confirmation.
- Contact directory / presence.
- E2EE conversation view.
- Voice call incoming / outgoing / active / ended states.
- Message delivery and verification details.
- Network/transport status (LAN, VPN, relay, unavailable).
- Privacy, keys, and recovery settings.
- Admin/operator console (separate privileged surface).

## Visual and interaction requirements

- Dark Cryptic visual system with restrained cyan/gold/emerald status accents.
- Accessible contrast, scalable text, focus states, keyboard support, and screen-reader labels.
- Distinguish informational status from verified evidence.
- Explain when a message is encrypted, queued, delivered, or read.
- Explain when media uses a relay and when a call leaves the private network.
- Never display fabricated presence, telemetry, encryption status, or delivery receipts.
- Do not expose private keys or recovery material in the UI.

## Out of scope for first prototype

- Public PSTN calling, SMS/MMS, carrier billing, emergency calling.
- Satellite provisioning or spacecraft operations.
- Contact discovery from phone address books without explicit permission.
- Call recording.
- Any claim of carrier-grade availability or production readiness.

## Prototype acceptance

A clickable prototype should demonstrate the complete private-device journey with clear empty, loading, offline, denied, revoked, and failure states. Product Design must review and select a visual direction before implementation begins.
