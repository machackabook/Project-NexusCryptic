# ADAM + Acode Integration

Acode is the mobile IDE/operator surface for the Samsung A15 runtime. Current Google Play documentation describes Acode as an Android code editor/web IDE with a Linux terminal powered by proot, APK package management, Git/SSH, project file management, preview, JavaScript console, and community plugins. It is therefore a suitable operator surface for ADAM, while ADAM remains platform-neutral.

## Integration model

```text
Samsung A15
  └── Acode
      ├── editor / preview
      ├── Acode terminal
      ├── Git / SSH
      └── plugins
          │
          ▼
      ADAM Universal Controller
          │
          ├── Termux adapter
          ├── repository adapter
          ├── provenance scanner
          ├── mathematical field runtime
          └── Gaia's Window adapter
```

## AcodeX / terminal adapter

AcodeX is an optional plugin path. Its published documentation describes in-app terminal integration with Termux and an `acodex-server`/`axs` runtime. ADAM should detect this capability rather than assume it exists.

## Authentication boundary

Authentication remains operator-controlled. ADAM must never embed GitHub, SSH, API, or cloud credentials in source. The terminal/IDE performs interactive authentication and ADAM consumes only the resulting capability status.

## First learning corpus

The field canvas begins with algebraic equations and quantum-mathematics-inspired operator notation as a learning/visualization corpus. The system must distinguish mathematical visualization from claims about physical quantum hardware.

## Plugin policy

Plugins are declarative capabilities. Each plugin gets:
- name
- version
- source
- capabilities
- dependencies
- health check
- enable/disable state
- provenance
- rollback metadata

Unknown plugins are not executed automatically.
