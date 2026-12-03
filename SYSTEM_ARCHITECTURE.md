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



## Jarvis 24/7 presence, voice, desktop access, and federated data economy (2026-12-03)

This section extends the existing operating-system contract. It is an architectural target, not a claim that continuous operation, speech recognition, data-marketplace activity, or autonomous finance is already deployed.

### Jarvis is a persistent service, not a headset process

- Jarvis runs as a supervised server-side orchestrator with durable task leases, checkpoints, heartbeats, health checks, watchdog recovery, bounded retries, and restart-safe queues.
- The VR and desktop/PC clients are separate authenticated clients of the same identity, memory, task and world services. Closing a browser tab or removing the headset must not stop Jarvis.
- Availability targets must be published and measured. Do not claim literal zero downtime; use multi-zone or provider-supported failover only when provisioned and tested.
- A versioned presence service distinguishes `online`, `degraded`, `offline`, `sleeping`, and `busy`. A heartbeat proves a process responded, not that it is intelligent or autonomously completing work.
- Owner sessions and all client sessions are revocable. Private owner world, private memory, approvals, finance, customer records and secrets remain protected by server-side authorization.

### Wake phrase, natural voice, and a persistent in-world avatar

- The VR client may use an explicit microphone permission and a local wake-word detector for “Hey Jarvis”. Wake-word processing should remain local where supported; the microphone indicator must always be visible, and listening must be pausable.
- After wake, stream speech to the selected speech-to-text/inference route under the user's configured privacy policy. Show a listening/thinking/speaking state. Do not record ambient audio continuously or upload it before activation.
- Jarvis speaks through low-latency text-to-speech and can be interrupted by voice or a visible control. Transcripts and generated speech are subject to configurable retention and deletion policies.
- Jarvis has one persistent avatar identity and a server-authoritative transform/state in the world. The avatar can walk between rooms, use navigation meshes, avoid obstacles, look toward the owner, gesture, and interact with approved objects.
- Animation and movement are presentation of service state, not proof of sentience. Make the distinction clear in product language.
- If voice or model services are unavailable, retain keyboard/text interaction and clearly show degraded operation. Do not hide a paid provider fallback in the voice path.

### Desktop and PC access

- Desktop/browser and Quest are clients of the same account, world, task, event, and memory APIs. A conversation should resume from another authorized device.
- A PC companion, where introduced, must require explicit installation/connection and a user-visible permission grant for each capability: selected folders, selected applications, browser automation, clipboard, screen capture, microphone, camera, and local commands.
- Start with a read-only browser companion and file picker, then allow narrowly scoped actions. No silent remote control, blanket filesystem access, arbitrary shell, or background capture.
- Use pairing codes, short-lived device keys, device revocation, signed requests, TLS, audit events, and per-device capability limits. Device credentials must not be placed in the public website or shared VR bundle.
- PC control must have a clear pause/kill switch and visible action log. High-impact external actions require owner approval.

### AI routing and operational intelligence

- Use a modular model router, not a single model hard-coded as Jarvis. Route tasks by benchmarked capability, latency, context, tool support, privacy and compute availability.
- Prefer local/device or authorized self-hosted inference where feasible, then explicitly approved free quotas. No surprise paid fallback, quota circumvention, fake accounts, or provider-term evasion.
- Keep deterministic orchestration, tools and memory functional when all model providers are unavailable. Model outputs must be validated, permission-checked, and recorded as evidence-bearing artifacts.
- Track evaluations for tool correctness, task success, factuality, latency, cost, safety, retrieval accuracy, and recovery. Do not call it AGI or claim superiority without reproducible results.
- Multi-agent workspaces are isolated by identity and tenant. Each bot receives only the tools and data required for its declared role.

### Federated data vault and metadata products

GhostCorp may research, acquire, enrich, store, and sell data only when the source, rights and intended use are documented. The vault stores provenance and governed records, not indiscriminately harvested personal dossiers.

- Data source registry: source URL/provider, collection date, method, applicable terms/license, collection purpose, allowed fields, lawful-use assessment, jurisdiction, retention/refresh rules, and deletion route.
- Dataset intake: validate schema, field types, source provenance, freshness, duplicates, injection/malware risks, sensitive-data flags, and license restrictions before import.
- Data classes: public non-personal, licensed commercial, customer-provided, personal data, sensitive/special-category personal data, confidential business data, and restricted secrets. Default deny on unknown classification.
- Exclude credentials, authentication tokens, financial account identifiers, precise location histories, protected/sensitive personal data and data obtained from leaks or unauthorized brokers. Do not infer sensitive traits or assemble shadow profiles.
- For personal data, identify the actual legal basis, notice/transparency obligations, purpose limitation, data minimization, accuracy, retention, security, access/deletion/correction rights, and restrictions on sale/sharing. Verify source rights and whether broker terms permit resale; public availability is not resale permission.
- Metadata marketplace listings must state the dataset origin, fields, coverage, date range, freshness, methodology, limitations, license, allowed uses, exclusions, and buyer obligations. Prefer aggregated, anonymized or synthetic statistics where practical; evaluate re-identification risk before release.
- Keep customer data and owner data tenant-isolated. Buyers never receive the underlying raw vault by default. Use query-limited exports, row/field controls, audit logs, export approvals and revocation where legally/technically possible.
- Provide source takedown and rights-request workflows. Ingested data whose permissions are withdrawn must be quarantined and excluded from new exports pending review.
- Monetize products, analytics and licensed datasets with transparent contracts and provenance. No selling stolen, breached, scraped-against-terms, or unlawfully brokered personal data.

### Bot-owned business identities, internal credits, and real-world settlement

- Each bot or business can have a distinct internal accounting identity, cost center, approved catalog, and subledger. This is not a claim that a bot is a legal person or owns assets independently.
- Internal credits/tokens can be issued only under explicit issuance rules: fixed supply or formula, backing/utility, issuance authority, redemption terms, transfer controls, expiry (if any), anti-abuse limits, accounting entries and audit.
- Keep internal non-transferable usage credits distinct from transferable virtual assets and from fiat or regulated payment instruments. Do not promise appreciation, investment returns, or that a token is valuable merely because it exists.
- Each business can draft products and offers, run approved marketing, serve customers, track provider-confirmed orders, handle refunds/support and record revenue only after verification.
- External checkout uses a supported payment provider and its required merchant verification, customer disclosures, receipts, taxes, refunds and disputes. Bots cannot bypass KYC/AML, sanctions screening, consumer rules or provider terms.
- A buyer does not need a crypto wallet to pay for a normal product. Fiat checkout remains a valid default; crypto conversion and withdrawal are optional provider-supported settlement routes with owner authorization.
- Every bot wallet is a segregated, policy-controlled business wallet. Private keys/seed phrases remain in hardened custody (MPC/HSM or provider custody where available); never write them to bot memory, Git, browser storage, or chat.
- Before any external transfers, require a reviewed legal/business structure, provider eligibility, KYB/KYC as applicable, sanctions/AML controls, tax treatment, reconciled double-entry ledger, limits, approvals and emergency freeze.
- Autonomous reinvestment can operate only within pre-approved budgets and merchant/provider permissions. Owner approval remains required for new bank accounts, custody changes, off-platform transfers, payouts, legal agreements and material spending.
- Revenue is reported separately as gross sales, refunds, fees, net proceeds, taxes/liabilities, and settled payouts. A token issuance or marketplace listing is not revenue until actual consideration is received and recognized appropriately.

### Acceptance milestones

1. **Persistent Jarvis service:** restart-safe task worker, durable heartbeats, watchdog, audit log, and client disconnect/reconnect test.
2. **Voice loop:** user-triggered local wake-word experiment, visible microphone state, speech-to-text, cancellable response, TTS, and Quest latency test.
3. **Shared desktop/VR session:** authorized PC + Quest clients observe the same world revision, messages, and durable task state; revoke one device and prove access stops.
4. **Data vault:** provenance-aware intake, classification, retention, rights-request and export-denial tests using synthetic/non-personal sample records only.
5. **Internal economy simulator:** test-only bots issue and spend non-transferable credits against a transparent ledger; invariants prevent negative balances, duplicate posting and unauthorized issuance.
6. **First real commerce workflow:** one existing approved product, provider-hosted test checkout, signed webhook, idempotent receipt, refund test and ledger reconciliation.
7. **Production hardening:** independent security review, backup restore exercise, load tests, owner access audit, legal review for data products and currency features, then staged deployment.

No milestone is accepted solely because a design document, UI screen, mocked voice, or generated transaction exists.
