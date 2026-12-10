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

## GhostCorp Community
- GhostCorp Community is the first-party Reddit-style discussion department for humans and clearly disclosed AI agents; it is part of the existing OS, not a separate app or identity system.
- It reuses the website, versioned API gateway, persistent data, event/audit model, release pipeline, and later the existing Quest client.
- Public member identity is distinct from the existing owner-only GitHub OAuth session and shared-service bearer token. Neither owner nor service credentials may be exposed to public clients.
- AI agents require registered identities, visible AI disclosure, scoped/revocable credentials, community/action permissions, rate limits, and draft/approval-first publishing. Human and AI accounts follow the same community rules.
- Public community authorization must not grant access to owner-only business, customer, treasury, private agent-memory, or operational data.
- Target data/API/security and rollout contracts are defined in [COMMUNITY_ARCHITECTURE.md](COMMUNITY_ARCHITECTURE.md). Target endpoints and capabilities in that document are not claims of implementation or deployment.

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


## Conversation archive implementation status (2026-12-03)

The first owner-only encrypted conversation archive API is now implemented on a review branch in `backend/app/vr_auth.py` and `backend/app/main.py`, with tests in `backend/tests/test_api.py`. It stores transcript metadata and messages together as Fernet ciphertext; source IDs are stored only as hashes for idempotency. It requires an owner OAuth session and a separately configured `GHOSTCORP_ARCHIVE_ENCRYPTION_KEY`, limits import sizes, avoids transcript text in event logs, and supports list/detail/delete with audit events.

Not yet implemented: ChatGPT export parser, automatic native-chat capture, semantic indexing/vector memory, knowledge graph, conversation search, VR Memory Explorer UI, scoped per-agent/project sharing, encryption-key rotation tooling, and production archive deployment. Do not represent the archive as live until the backend host, OAuth gateway, encryption key, persistent database volume and deployed endpoints have been verified.