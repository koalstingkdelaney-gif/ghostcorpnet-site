# Host a GhostCorp Node (preview)

This is the public packaging and safety specification for the volunteer node program. It is **not yet an operational installer**. Do not run an unverified binary or grant this project access to your device.

## Supported targets planned

- Windows 10/11 (x64)
- macOS (Apple Silicon and Intel)
- Linux (x64/ARM64)
- Android and other devices only after a separately tested, platform-native package exists

## Before launch

The coordinator API, signed release pipeline, enrollment flow, node identity, heartbeat protocol, resource limits, revocation, and update verification must be implemented and security-tested. The installer must show the exact permissions and resource limits before enrollment. A node must run unprivileged, in an isolated workspace, with outbound access limited to documented coordinator endpoints. It must never expose a device's files, credentials, local network, or compute to arbitrary jobs.

## Volunteer controls

Enrollment must be explicit and revocable. Hosts must be able to pause, stop, uninstall, inspect resource use, and delete local node data. Default CPU and memory limits must be conservative, and idle scheduling must be opt-in. No cryptocurrency mining, hidden workloads, credential collection, or persistence after uninstall.

## Release status

**Preview specification only.** No executable installer is published by this repository yet. A downloadable release will be linked here only after reproducible builds, signed checksums, platform tests, and a security review are complete.
