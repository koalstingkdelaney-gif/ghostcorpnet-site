# GhostCorp Unified Operating System

Status: architecture contract and implementation plan. This document does not claim that unbuilt services are running.

## Product rule
GhostCorp is one operating system with multiple connected surfaces—not a collection of unrelated demos, websites, repositories, or agents. The existing website, immersive VR client, Jarvis runtime, AI fleet, research lab, academy, business operations, and owner controls must share one identity, one API contract, one event model, one persistent data layer, and one release pipeline.

## Canonical project
- Existing public site and VR source repository: koalstingkdelaney-gif/ghostcorpnet-site.
- Existing immersive entry point: vr/index.html.
- Existing web surfaces include the VR headquarters, AI chat, and Action Center.
- Do not create a second VR app or duplicate repository for the same product. New components belong in this repository unless a concrete deployment/security boundary requires a separate service; any such service must be linked here and use the same contracts.

## Shared architecture
1. Experience layer: website, Quest immersive client, and future desktop/mobile clients. Clients render and send commands; they do not own durable state.
2. API gateway: one versioned authenticated API for identity, world state, agents, tasks, research, business workflows, telemetry, and publishing.
3. Jarvis orchestrator: persistent task queue, scheduler, agent coordination, capability registry, policy checks, checkpoints, retries, and recovery.
4. World service: server-authoritative world state, room/scene definitions, object transforms, NPC state, interaction events, world revisions, and per-agent workspaces. VR disconnect must not stop this service.
5. AI model router: local models first when available; approved free quotas as optional burst capacity; explicit quota/rate-limit tracking; no paid fallback. Model outputs are artifacts/checkpoints, not the only copy of memory.
6. Persistent data: durable database for users, permissions, tasks, checkpoints, world revisions, agent state, research artifacts, and audit events. Backups are encrypted; secrets and customer data are never committed to Git.
7. Capability/integration layer: provider adapters, tool permissions, health checks, and evidence records. No third-party compute or accounts without the owner's/provider's authorization.
8. Build/release pipeline: one source of truth, automated lint/test/build, artifact versioning, staged deployment, health checks, and rollback. Website edits and VR updates flow through the same release process.

## Movement and visual quality are first-class features
The VR client should have responsive, high-speed locomotion: smooth stick movement, sprint, air control, jump, momentum-aware acceleration/deceleration, and optional dash. Include comfort controls: snap/smooth turning, vignette, seated mode, and adjustable speed. Fast movement must not cause motion sickness by default. The visual pass follows the locomotion foundation: coherent art direction, high-quality lighting/materials, environmental depth, readable wayfinding, optimized geometry, animation, restrained particles, and Quest performance budgets. Do not copy another game's assets or distinctive design.

## Shared event and state contract
All surfaces consume the same versioned entities and events:
- TaskCreated / TaskUpdated / TaskCheckpointed / TaskCompleted / TaskFailed
- AgentStatusChanged / CapabilityVerified / CapabilityUnavailable
- WorldRevisionCreated / WorldObjectChanged / WorldScenePublished
- ResearchArtifactCreated / ExperimentResultRecorded
- ApprovalRequested / ApprovalGranted / ApprovalDenied
- ReleaseBuilt / ReleaseDeployed / ReleaseRolledBack

Every event has an ID, timestamp, actor, correlation ID, schema version, and audit reference. Idempotent commands and checkpointed tasks prevent duplicate work after reconnects.

## Authority and safety
- Jarvis may autonomously perform reversible, low-risk operations within explicitly configured permissions.
- Owner approval remains required for spending, payouts, legal agreements, identity checks, account ownership changes, granting third-party access, and destructive or externally consequential actions.
- World-building authority does not imply authority over business funds, customer data, or third-party infrastructure.
- Secrets stay in server-side secret storage. Never put tokens in browser code, VR assets, logs, or Git.
- Public/academy areas are separated from private owner and business systems by server-side authorization—not merely hidden UI.

## Offline and resilience behavior
- The VR client can disconnect without stopping Jarvis or the world service.
- The client caches only safe public assets and explicitly approved offline data.
- When internet or inference is unavailable, local deterministic services continue: saved chat context, task queue, world state, notes, and status. AI-dependent tasks checkpoint and wait for a local model or eligible free quota.
- On reconnect, clients reconcile from server revisions; conflicts are surfaced rather than silently overwriting newer state.
- Restore tests must prove backups can be recovered.

## Definition of done
A feature is not working because a file exists. It must have:
1. An implemented path connected to the shared API/data model.
2. Automated tests for normal, failure, reconnect, and permission cases.
3. A deployed build and health check where deployment is available.
4. A recorded test result and version/commit.
5. A rollback path for changes to production.

## Ordered implementation sequence
1. Inventory existing routes, scripts, assets, workflows, and deployment configuration; identify the actual live entry points.
2. Establish shared API schemas, identity/authorization middleware, persistent task/event storage, and health endpoints.
3. Connect Jarvis task orchestration and checkpoint/recovery to the shared backend.
4. Connect the VR client to server-authoritative world state and shared identity; prove the world survives headset shutdown.
5. Implement and test fast locomotion, comfort settings, and Quest performance telemetry.
6. Apply the unified visual overhaul to the existing world, not a new project.
7. Connect AI chat, model routing, research lab, academy, and Action Center through the same backend contracts.
8. Add encrypted backups, restore drills, release automation, staged deployment, and rollback.
9. Run end-to-end tests across website, backend, Jarvis, and Quest client; publish an evidence-based status report.

## Current verified state
- The existing repository contains vr/index.html.
- A FastAPI shared backend now exists under backend/app/main.py.
- The backend persists task queue/checkpoints, versioned world entities, agent status, and append-only events in SQLite.
- The world API supports scene creation/listing, object transforms (position/rotation/scale), object upsert/delete, world snapshots, and optimistic revision checks that reject stale writes with HTTP 409.
- Bearer-token protection is required for every /api/v1 route; missing server configuration fails closed with HTTP 503.
- Automated API tests and a GitHub Actions backend CI workflow have been added.
- Docker packaging and operational setup documentation are present.
- These files have been fetched back from GitHub to verify their contents.
- CI execution, live deployment, persistent production storage, Quest-client integration, and end-to-end operation are NOT yet verified. GitHub Actions is a test runner, not the always-on backend host.
## Agent Memory and Treasury Vault

The vault is a private backend capability shared by Jarvis and approved agents. It is not a public VR room, a shared password folder, or a wallet that every agent can freely drain. The VR interface is only a view into server-authorized vault operations; the backend remains the authority.

### Separate data compartments

- **Memory:** durable agent-specific memories, goals, task checkpoints, decisions, and learned operating notes. Store provenance, source, creation time, expiry/retention policy, confidence, and access scope. Agents may read only their own memory plus explicitly shared project knowledge.
- **Work artifacts:** plans, code patches, research, test evidence, and generated assets. Each artifact has an owner, project, version, integrity hash, classification, and retention state.
- **Credential references:** store provider/secret-manager references and metadata only. Do not store plaintext passwords, API tokens, recovery phrases, or private keys in memory records, logs, browser storage, prompts, or Git.
- **Wallet registry:** record agent-to-wallet ownership, chain/network, public address, signer type, policy, spending limits, and lifecycle state. This registry is not the wallet key store.
- **Treasury ledger:** keep separate double-entry ledgers for each agent/business, with pending, available, reserved, settled, refunded, and disputed balances. Reconcile only from provider- or chain-confirmed events.

### Wallet and key custody

- Give each approved business agent a separate wallet identity and address where the selected chain and wallet provider support it. Do not reuse addresses merely for convenience.
- Prefer non-custodial signing or a policy-enforcing signer. Private keys or seed phrases must be generated and protected in an appropriate secure signing boundary; they must never be returned to an LLM, browser, VR client, public repository, or ordinary application logs.
- The vault may hold encrypted key material only where the selected custody design supports it safely. Use envelope encryption, key rotation, strict service identity, and an owner-controlled recovery path. A signer should accept a narrowly scoped transaction request and return a signature/result, not disclose the key.
- Require owner approval or a separately approved policy for first wallet creation, ownership changes, large transfers, contract interactions, chain bridging, swaps, and recovery actions. Enforce per-agent and per-business limits, daily caps, allowlists, and a global kill switch.
- A blockchain address is generally publicly observable. Separate addresses improve compartmentalization but do not make on-chain activity anonymous. Do not promise an invisible or untraceable wallet.

### Identity and provider constraints

- Prefer tools and wallet infrastructure that agents can actually call through documented APIs, supported SDKs, and authorized service credentials. Record capability evidence and test connectivity before advertising an integration as available.
- Use self-custody and providers that do not require identity checks where legally available and supported. Never evade KYC/AML, sanctions screening, age restrictions, tax reporting, provider terms, or account-ownership rules. Fiat on-ramps, exchanges, custodians, and payout providers may require human identity verification even when a wallet itself does not.
- Agents may not create accounts by impersonating people, borrow another person's identity, bypass verification, or use third-party infrastructure without permission. If a provider requires human action, mark the capability blocked pending that action rather than pretending it is automated.
- Keep owner distributions and business treasury settlement distinct from agent operating wallets. A crypto-to-fiat payout is complete only after the provider confirms settlement to the owner's authorized destination.

### Memory and financial isolation

- Agent A cannot read Agent B's private memory, wallet metadata, credentials, or transaction history unless a narrowly scoped share grant exists. Revocation takes effect on the next authorization check.
- Business staff/visitor accounts, public VR visitors, Community members, and public showcase agents cannot access owner vault routes or private treasury data.
- Every read, write, export, signing request, approval, denial, and recovery event is attributable to an actor and correlation ID. Never log secret values or full recovery material.
- Use encrypted backups with tested restore procedures. Backups must preserve ledger integrity and provenance without exposing plaintext keys. Recovery requires owner-controlled authorization and an auditable rotation of affected credentials.
- Memory retention and financial-record retention are separate policies. Deleting a memory must not silently delete accounting evidence or legally required records; exporting a business ledger must not expose private agent reasoning or credentials.

### First implementation slice and acceptance tests

1. Add typed vault records and migrations for agent memory metadata, artifact references, wallet registry entries, ledger accounts, journal entries, approvals, and audit events.
2. Add owner/service authentication and per-agent authorization middleware. Deny by default; never trust a client-supplied agent ID as proof of identity.
3. Implement memory CRUD with provenance, expiry, size limits, and scoped sharing before connecting any signing capability.
4. Implement a double-entry ledger with idempotent event ingestion and reconciliation tests; initially use simulated/testnet transactions only.
5. Add a signer adapter interface with a disabled-by-default implementation. Enable a real provider only after its API, custody model, legal requirements, and owner authorization are verified.
6. Test cross-agent access denial, revoked grants, secret redaction, key non-disclosure, replay protection, duplicate webhook/chain event handling, spend-limit enforcement, kill switch, backup restore, and ledger balance invariants.

Status: architecture specification added; vault APIs, key custody, agent wallets, live signing, and treasury transfers are not yet implemented or deployed. No real funds should be placed under autonomous control until the complete authorization, recovery, reconciliation, and audit path passes review.



## Cross-platform compatibility, controllers, distribution and offline sharing (2026-12-03)

GhostCorp should be browser-first, progressive-enhancement-first, and deployable on owner-controlled Linux infrastructure. Do not promise native console apps or console-browser compatibility until real device testing and platform policies permit it.

### Supported experience targets

- **Desktop:** current Chrome, Edge, Firefox and Safari on Windows, macOS and Linux, subject to tested WebGL/WebGPU/WebXR capability.
- **Mobile/tablet:** current Android and iOS browsers with touch-first navigation, responsive layout, accessible controls and reduced graphics profiles.
- **Meta Quest:** Meta Quest Browser WebXR experience, with physical headset/controller compatibility verified on device.
- **Linux servers:** self-hostable backend, world state, worker and static asset distribution. Linux hosts are the persistent service layer, not an assumed interactive desktop browser.
- **Console access:** Xbox and PlayStation browser access is a compatibility target where the console browser exposes supported web APIs and its platform terms permit the experience. Avoid claiming full WebXR, WebGPU, microphone, controller vibration, background service worker or install support until tested on each console model/OS. Provide a normal 2D web fallback where supported. Never attempt to bypass console browser or store restrictions.

### Input abstraction

- Define one input-action map: Move, Look, Sprint, Jump, Interact, Back, Menu, Voice/Push-to-talk, and optional Flight.
- Browser Gamepad API adapters map standard gamepad button/axis layouts into semantic actions. Detect device at runtime; do not assume every controller has identical mappings.
- Support keyboard/mouse, touch, Xbox-style controllers, PlayStation-style controllers, and Quest motion controllers. Let users remap sensitivity, dead zones, invert axes, snap/smooth turning and interaction bindings.
- Controller identification is advisory. If the browser exposes no trusted controller name, offer a calibration prompt and neutral mapping.
- Keep accessibility parity: visible focus, large touch targets, keyboard navigation, remappable actions, reduced motion, captions and screen-reader labels.
- Input handling is client-side only; authorization is always validated by the server.

### Browser performance profiles

- Select a tested capability profile: desktop high, desktop balanced, mobile/tablet balanced, console fallback, Quest performance, and low-power/offline.
- Dynamically adjust pixel ratio, shadow quality, post-processing, view distance, particle count, texture resolution and model detail under measured frame-time budgets.
- Feature-detect WebGL/WebGPU/WebXR and gracefully fall back instead of crashing when unavailable.
- Provide a non-3D accessible 2D operations view that exposes the same public routes and authorized owner workflows.
- Do not promise a “GTA-quality” visual result on every low-power device; report actual frame-time and memory test results by device class.

### Public distribution and download model

- Keep a public HTTPS landing/download page with versioned release notes, signed checksums, file sizes, supported devices, minimum requirements, license and security advisories.
- Publish immutable versioned artifacts and a stable latest link, with software bill of materials (SBOM), provenance, and checksum verification. Prefer reproducible release builds.
- Use mirrors or CDN/object storage only with access controls and integrity checks; document authoritative release source and mirror freshness.
- Linux self-hosting guide must cover static site serving, TLS, containerized backend, persistent volumes, secrets, backup/restore, health checks, updates and rollback. Provide a Docker image only after reproducible image build and vulnerability review.
- Optional offline install packages can be copied by USB, local Wi-Fi/LAN, QR-assisted local transfer, or another device that already possesses the package. Include signed checksum verification so recipients can authenticate the file.
- Browser PWA caching can preserve assets after a successful first visit/install; it cannot make an unknown file discoverable or downloadable to a device that has never received it while completely disconnected.
- For first-time offline distribution, the file must already exist on an offline medium/device or be transferred over a reachable local network by a peer that has it. No architecture can retrieve new bytes from the global internet with no network path.

### Console and store boundaries

- A web link may be opened in a supported console browser; that does not make GhostCorp a native Xbox or PlayStation application.
- Native console distribution requires the relevant developer program, platform approval, packaging, certification, signing and storefront terms. Do not scrape, bypass, sideload around, or automate restricted console systems.
- Native console controller layouts, account integrations, cloud saves, microphones and commerce are separate integrations requiring their own approval and testing.

### Acceptance testing matrix

For each supported device/browser version, record:
1. Landing page load, asset integrity, navigation and 2D fallback.
2. Input device detection and movement/interact mapping, including reconnect/unplug.
3. Rendering/frame-time, memory and thermal stability for a 30-minute session.
4. Microphone permission/wake-word availability, if supported, with a visible mute/stop control.
5. PWA/install/update/offline cache behavior where supported.
6. Versioned package download, signature/checksum verification and rollback.
7. Owner authorization and private-data isolation across every client profile.

Status: existing VR source includes keyboard/mouse and Quest controller paths, PWA manifest, service worker caching, and local update controls. General desktop/mobile/console controller coverage, Linux self-host distribution, signed downloadable installers and first-time offline sharing remain partial/planned until implemented and tested.
