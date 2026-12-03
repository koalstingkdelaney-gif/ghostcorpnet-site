# Jarvis Continuous Runtime, Voice Presence, Data Products, and Agent Commerce

**Status:** Product and engineering specification. This document is not evidence that Jarvis is currently running continuously, that wake-word recognition is deployed, that any PC has been connected, that datasets have been licensed, or that tokens have been issued or sold.

## Product intent

Jarvis is the primary GhostCorp intelligence orchestrator. The VR world is his persistent headquarters and spatial interface, not his process host. He must continue to work when the owner leaves VR, closes a browser, or powers off the Quest. The same authenticated Jarvis identity and conversation/task state must be available from the website, PC, phone, and Quest.

Do not build Jarvis as a single avatar script, a browser tab, or a model prompt. Build a governed runtime with persistent state, replaceable model adapters, capabilities, tools, and auditable task execution.

## 1. Always-on runtime

### Runtime services

1. **Jarvis Orchestrator:** long-lived service that accepts owner requests, plans work, selects approved models/tools, delegates bounded tasks, and tracks outcomes.
2. **Durable Task Queue:** persisted jobs with idempotency keys, priority, retry limits, leases, deadlines, cancellation, and checkpoints. A process restart must not erase in-progress work.
3. **Scheduler:** recurring and delayed jobs, heartbeat checks, retry/backoff, and maintenance windows. Every scheduled job has an owner, purpose, capability set, resource budget, and disable switch.
4. **Agent Registry:** registered agent identity, role, version, health, last heartbeat, assigned work, capability grants, spend ceiling, and revocation state.
5. **Model Router:** local/open models first where a trusted host has capacity; approved free quotas as optional burst capacity; explicit rate/quota accounting; no paid fallback without separate owner approval. Model adapters are replaceable.
6. **Memory Service:** structured durable records plus vector retrieval. Each record has source/provenance, owner/tenant, access scope, sensitivity, confidence, timestamps, retention/deletion policy, and integrity metadata. Separate private owner memory, project knowledge, per-agent memory, and customer data.
7. **Tool Gateway:** all external actions go through a server-side capability broker. Tools are allowlisted, scoped, rate-limited, logged, revocable, and tested against prompt injection and untrusted tool output.
8. **Observability:** health, heartbeat age, queue depth, failed jobs, model availability, latency, storage capacity, spend/quota, and audit events. Show "online" only when a fresh signed heartbeat exists.
9. **Recovery:** supervised process restart, durable checkpoints, encrypted backups, restore drills, dead-letter queue, and degraded offline mode. A recovery loop must not repeat irreversible actions.

### 24/7 and infrastructure truth

- A continuously available service needs an authorized host that stays on, durable storage, monitored networking, and a restart supervisor.
- GitHub Actions is CI, not a production daemon. GitHub Pages, a Quest browser tab, and a PC browser are not always-on execution hosts.
- Do not claim 24/7 until the runtime has an uptime/heartbeat history, process restart evidence, durable queue tests, and a successful restore drill.
- Keep the free-first deployment path, but disclose sleeping instances, quota limits, cold starts, storage expiry, and egress limits. If no genuinely always-on free host is available, run in a clearly labeled best-effort mode until an authorized host is configured.
- The VR scene renders presence and activity received from the runtime. It does not keep the runtime alive.

## 2. "Hey Jarvis" in the VR world

### Owner experience

1. Owner enters the headquarters and walks or teleports to Jarvis.
2. Owner grants microphone permission to the VR browser/device.
3. A local wake-word detector listens for the configured phrase (default proposal: "Hey Jarvis"). It should not stream raw room audio continuously to a third party.
4. On activation, capture a short utterance, show a visible listening indicator, transcribe it, and send it over the authenticated owner session.
5. Jarvis responds with spatial audio and a synchronized avatar state: listening, thinking, speaking, unavailable, or awaiting approval.
6. The same conversation and task checkpoint appear on PC and phone after sign-in.
7. Owner can mute, pause wake-word detection, inspect microphone state, and delete voice transcripts/audio under the retention policy.

### Technical requirements

- Prefer on-device wake-word detection and push-to-talk fallback.
- Speech recognition and speech synthesis are replaceable providers, with local/offline choices where device capacity permits.
- Use WebXR input/audio capabilities supported by the current browser; provide desktop keyboard/mouse and mobile touch fallback.
- Never imply Jarvis heard a phrase when the microphone permission is denied or the detector is not running.
- The avatar is a presentation of the runtime. It must not fabricate consciousness, feelings, independent legal personhood, or activity.
- Do not store raw audio by default. If audio retention is ever enabled, make it explicit, limited, secured, and user-controllable.



## 2A. Embedded Linux AI Foundry and free-first local inference

The virtual world must be backed by real, isolated Linux compute environments that host open models and agent workloads. The world is not merely a visual shell: its server rooms, model labs, agent workspaces, and compute dashboards must reflect real services, jobs, resource use, and health events.

### Runtime architecture

- **Linux worker images:** versioned, reproducible OCI containers for model serving, agent execution, indexing, evaluation, and development. Use least-privilege non-root users, read-only base filesystems where possible, per-job writable volumes, network egress allowlists, CPU/memory/PID quotas, and seccomp/AppArmor or equivalent isolation where available.
- **Ollama adapter:** primary easy-to-operate local model runtime for supported models, exposed only on a private service network. Use its local API from the server-side model router. Do not expose the Ollama port directly to the public internet or the browser.
- **llama.cpp adapter:** alternate lightweight CPU/GPU inference server for GGUF and quantized models, including constrained environments and compatible API integration.
- **Other local runtimes:** add adapters only after capability, security, license, hardware, and operational evaluation. Keep the model router provider-neutral so no one runtime becomes a hard dependency.
- **Agent workers:** lightweight, separately sandboxed processes or containers. Agents request inference from a shared model-serving pool rather than launching a full model copy per agent.
- **Control plane:** a scheduler places work on authorized workers based on available RAM/VRAM, CPU, storage, model residency, context length, concurrency, and task priority. It starts/stops workers, queues jobs, applies backpressure, and prevents resource exhaustion.
- **Private networking:** model servers and worker APIs are private by default. VR/PC/mobile clients communicate with the authenticated GhostCorp API, never directly with internal Linux shells or raw model ports.

### Free-first model acquisition and selection

1. Discover candidate open-weight models and tools from reputable public catalogues and project repositories.
2. Record model name/version, source URL, publisher, exact license, commercial-use and redistribution terms, gated status, hardware requirements, context length, supported modalities, tool/function calling behavior, known limitations, and cryptographic digest.
3. Reject or hold models with unclear, incompatible, gated, non-commercial, or unapproved terms. A model being downloadable for free does not automatically grant commercial use, redistribution, or unrestricted fine-tuning.
4. Run static package/model metadata checks and scan downloaded artifacts in quarantine before loading them. Treat model cards, prompts, tool outputs, and model-generated code as untrusted input.
5. Benchmark candidates on a fixed GhostCorp task suite for quality, latency, memory use, tool reliability, safety, and cost. Promote only approved versions to the model registry.
6. Prefer local open models on authorized compute first. Then use explicitly available free quotas only when terms allow. Paid APIs are disabled by default and require a separate owner-approved budget and fallback policy.
7. If no compute is available, queue/defer work or return a clear unavailable state. Never quietly route to a paid cloud model.

### Model creation and improvement

"Build it for free" should mean using existing open model weights and code first, then creating small specialist models only where there is a measurable reason:
- Build retrieval, search, memory, routing, evaluation, and tool orchestration from open-source code before attempting expensive foundation-model training.
- Use approved local datasets for embeddings, reranking, classifiers, and small task-specific fine-tunes or LoRA adapters when compute and licenses permit.
- Keep base weights, adapters, datasets, prompts, and evaluation results versioned and traceable.
- Run experiments in bounded jobs with quotas, checkpoints, and reproducible seeds. Do not let agents recursively launch training jobs or download models without policy approval.
- Training a competitive general-purpose foundation model from scratch is not a realistic free-first starting point. It requires enormous compute, data, engineering, and evaluation resources. The first practical goal is a capable orchestrator using existing models, retrieval, tools, and specialist fine-tunes.

### Scale without pretending compute is infinite

- Spawn as many **logical agents** as the scheduler can safely support, but share model-serving processes and cap concurrent inference according to measured hardware.
- Scale worker replicas horizontally only onto infrastructure GhostCorp owns or has explicit permission to use. No opportunistic use of strangers' servers, devices, accounts, or networks.
- Define hard limits for CPU, RAM, VRAM, disk, network egress, concurrent jobs, model downloads, and total provider spend.
- Use queue priorities: owner-interactive VR voice first, security and critical operations next, background research/training last.
- Apply per-agent quotas, fair scheduling, cancellation, idle shutdown, and resource-aware admission control. A million agent records do not mean a million simultaneous model instances.
- Show live capacity, active workers, queued jobs, model residency, inference latency, failures, and estimated resource use in the VR server room. Only show real telemetry.

### Supplying models with knowledge

Models should receive relevant information through a governed knowledge pipeline, not by blindly stuffing every file and dataset into every prompt:
- Connect approved repositories, project documentation, public datasets, internal business records, and owner-provided files through explicit source connectors.
- Ingest with source identity, license/permission, timestamp, checksum, tenant/owner scope, sensitivity label, retention, and deletion lineage.
- Parse, deduplicate, chunk, embed, index, and attach provenance to each retrieved passage.
- Enforce access checks at retrieval time. An agent cannot retrieve owner-private, customer, financial, or another agent's private memory without an explicit capability.
- Keep raw source data separate from embeddings and derived summaries so corrections, revocations, and deletion requests can propagate.
- Use retrieval-augmented generation (RAG) for current knowledge; fine-tune only for stable task behavior, not as a substitute for permission-aware retrieval.
- Evaluate retrieval relevance, freshness, citation accuracy, prompt-injection resistance, and cross-tenant leakage before promoting an index.
- Give each agent only the data it needs for its assigned task. "All available information" means all authorized and relevant information, not unrestricted access to everything.

### Linux terminal access and safety

- Jarvis may create and operate ephemeral Linux workspaces through a server-side job runner with signed job identity, immutable image reference, resource limits, timeout, and audit log.
- Shell access is a privileged capability. Agents do not receive unrestricted root, host mounts, Docker socket access, cloud credentials, or general outbound internet by default.
- Use approved command templates or a tightly scoped command broker for common tasks. Require owner approval for host-level changes, credential access, destructive operations, production deploys, or network access outside allowlists.
- Quarantine uploaded code, archives, model artifacts, and generated scripts. Scan and test them in disposable sandboxes before promotion.
- Record terminal commands, exit codes, resource use, artifact hashes, and resulting commits. Never record secrets in logs.
- Provide an owner-visible kill switch that cancels jobs, revokes worker credentials, and isolates compromised workers.

### Acceptance tests for the AI Foundry

- Start an approved Ollama or llama.cpp worker on an authorized Linux host and verify a local inference request without any paid API.
- Verify that the model server is unreachable from the public internet and that the browser cannot access it directly.
- Start multiple lightweight agent workers sharing one model-serving pool; verify scheduler limits and backpressure under load.
- Exhaust a worker quota and confirm jobs are deferred or rejected safely rather than exhausting the host.
- Restart the host/service and verify queued work resumes idempotently from durable state.
- Attempt cross-agent and owner-data retrieval and verify default-deny isolation.
- Download a model with incompatible or unknown terms and verify quarantine/blocked status.
- Confirm that disabling paid providers results in a clear local-capacity/unavailable state, never a silent paid fallback.
- Confirm VR compute dashboards match actual worker, queue, and model telemetry.


## 3. Owner control from PC, phone, and web

- Provide a single owner console and session model across clients.
- Use server-side OAuth/session authentication, secure HttpOnly cookies, CSRF protection, short-lived sessions, device/session revocation, and step-up authentication for high-impact operations.
- The browser never receives the backend service token, provider secrets, private keys, or unrestricted filesystem/network access.
- "Full access" means full visibility and control over GhostCorp resources the owner is authorized to administer. It does not mean invisible remote control of a PC, arbitrary access to local files, password capture, or bypassing operating-system consent.
- PC automation must use an explicitly installed/connected agent, visible device pairing, scoped permissions, a clear activity indicator, and revocation. Destructive, financial, identity, publication, and third-party permission changes require confirmation.
- Public visitors, community members, and ordinary agents cannot enter owner HQ, vault, treasury, customer records, or admin controls.

## 4. Data acquisition and metadata products

### Allowed source classes

Build a provenance-first data catalogue. Each dataset must record its publisher/source, acquisition method, collection time, permitted purpose, license/terms, geographic scope, fields, sensitivity classification, update cadence, retention, deletion mechanism, and whether onward sharing/resale is allowed.

Prioritize:
- Open government and public-sector datasets with explicit reuse terms.
- Open business registries and company-level facts where reuse is permitted.
- Public domain and openly licensed geospatial, infrastructure, product, and technical metadata.
- Customer-contributed datasets with explicit, informed permission and clear resale terms.
- Commercial data-provider APIs only where the provider's contract permits storage, derived use, and onward resale.

### Disallowed acquisition and resale

- Do not scrape or buy personal profiles from people-search sites, data brokers, breach dumps, leaked databases, private dashboards, or access-controlled sources.
- Do not aggregate or resell sensitive personal data, precise location histories, health/financial/biometric data, private contact details, credentials, or inferred sensitive traits.
- Public availability does not automatically mean unrestricted collection or resale rights.
- Do not evade robots controls, rate limits, paywalls, authentication, deletion requests, or contractual restrictions.
- Do not sell raw personal data merely because an agent can technically collect it.

### Product strategy

Start with company-level and non-personal datasets: business registry changes, public procurement, public company metadata, public product/catalogue metadata, infrastructure inventories, and aggregated market indicators where the source licenses permit it.

Offer products such as:
- Searchable company and market intelligence.
- Change alerts and entity-resolution tools.
- Cleaned, deduplicated, provenance-linked datasets.
- Aggregated analytics and APIs.
- Customer-specific data processing with explicit instructions and retention limits.

Before publishing a dataset, run license/terms review, privacy screening, re-identification risk checks, quality checks, provenance validation, and a human release approval. Publish a dataset card with fields, coverage, update time, limitations, and permitted uses. Provide correction, deletion, and opt-out workflows where applicable.

Revenue is recognized only from settled provider-confirmed payments, net of refunds, disputes, taxes, and fees. Do not label leads, impressions, pipeline, or agent-created offers as revenue.

## 5. Agent-created businesses and currency

Agents may independently research, design, prototype, and operate low-risk internal business workflows within pre-approved budgets and permissions. They may not independently bypass law, provider terms, KYC/AML, tax, consumer-protection, securities, money-transmission, sanctions, or platform requirements.

### Agent business lifecycle

1. Propose a business, product, customer segment, and risk classification.
2. Validate demand using permitted sources and a documented evidence record.
3. Build a sandbox prototype and unit economics.
4. Check brand/domain conflicts, licenses, privacy, security, and applicable regulation.
5. Request the appropriate approval before public launch, contract acceptance, account opening, paid spend, customer-data processing, or payment collection.
6. Publish only accurate terms, pricing, disclosures, refund policy, and support contact.
7. Reconcile actual provider-confirmed sales and costs into a double-entry ledger.
8. Monitor fraud, disputes, taxes, customer complaints, and shutdown triggers.

### Currency and tokens

- Agents can create simulated currencies and internal reward points in an isolated sandbox for experiments and game economies.
- Sandbox units must be clearly labeled non-redeemable, non-transferable test credits with no promised monetary value.
- A real transferable token, public sale, exchange listing, redemption promise, investment-like marketing, or custody service is a separate regulated launch. It requires legal review, approved issuer/entity, provider authorization, required identity/compliance checks, tax treatment, consumer disclosures, security audit, and explicit owner approval.
- Do not promise that a token will become valuable. Market value is not created by code or by an agent declaring it valuable.
- Never mint, sell, distribute, or promise returns to real customers before all gates are satisfied.
- Keep each business/agent treasury isolated, use double-entry accounting, policy-enforced signing, transaction limits, allowlisted destinations, reconciliation, and owner approval for high-risk transfers.
- The owner must never share seed phrases or private keys with Jarvis or an LLM. Use an external signer or managed custody provider with appropriate controls.

## 6. Governance and autonomy tiers

| Tier | Agent authority | Examples |
|---|---|---|
| 0 — Observe | Read approved public/internal data | Research, status checks, QA |
| 1 — Draft | Prepare work, no external side effects | Code patches, reports, offers |
| 2 — Internal execute | Reversible internal actions within quotas | Queue tasks, update sandbox world, classify approved data |
| 3 — Limited external execute | Pre-approved, low-risk, bounded actions | Publish approved content, send opted-in notifications |
| 4 — Owner approval | Consequential or regulated actions | Spend, payouts, contracts, identity checks, live token issuance, customer data resale, account creation |

Every agent has a default-deny capability set, budget, rate limit, audit trail, expiration, and emergency revocation. Delegated permissions cannot exceed the delegator's authority.

## 7. Implementation sequence

### Phase A — Runtime foundation
- Specify and test persistent queue, leases, checkpoints, scheduler, agent heartbeat, health, and restart supervision.
- Add Jarvis identity, owner-session authorization, and unified conversation/task IDs.
- Build an owner dashboard for service status, task history, model availability, resource budgets, and emergency stop.

### Phase B — Voice and VR embodiment
- Add a visible Jarvis avatar/state machine to the existing VR world.
- Add local wake-word detection, push-to-talk, transcription, TTS, spatial audio, and transcript controls.
- Synchronize presence and conversation with PC/mobile clients.

### Phase C — Memory and tools
- Add partitioned memory, provenance, retention, export/delete, and vector retrieval.
- Add capability broker, approved tool registry, audit events, and sandbox execution.
- Add PC companion only after explicit pairing and scoped permissions.

### Phase D — Data products
- Build source registry, license/terms records, dataset catalogue, provenance, privacy and quality checks, customer permissions, and controlled publishing.
- Launch with non-personal, licensed company/market/technical metadata products only.

### Phase E — Agent business and economy
- Build per-agent business proposals, sandbox stores, test currencies, ledger and treasury simulator.
- Add compliance/approval gates before any real customer sales, token issuance, custody, or payouts.
- Test fraud, replay, duplicate webhooks, refunds, disputes, accounting reconciliation, and shutdown.

## Acceptance criteria

Jarvis is not "alive 24/7" until:
- A production host reports a signed, recent heartbeat across a sustained observation period.
- A queued task survives process restart and resumes exactly once or safely idempotently.
- The VR browser can close and reopen without stopping the runtime or losing the conversation.
- Wake-word and push-to-talk work with explicit microphone permission and clear mute state on a real Quest 3.
- The same owner can sign in from PC, phone, and Quest and see the same authorized task/conversation state.
- An unapproved user cannot access private tools, memory, PC pairing, data vault, or treasury.
- Emergency stop and credential/session revocation work and are tested.
- Backups restore successfully.

Data products are not launch-ready until each source's license and onward resale permission are recorded and privacy/quality gates pass. Real currency is not launch-ready until legal/provider/owner approval gates pass.

## Current known blockers

- The existing FastAPI shared core persists tasks, world entities, agent status, and events but does not yet run a Jarvis agent loop, scheduler, model router, voice service, or durable queue worker.
- Production backend host, durable volume, owner OAuth configuration, and same-origin routing remain unverified.
- The WebXR client needs voice activation, avatar synchronization, and Quest 3 hardware validation.
- No approved dataset catalogue, data resale permissions, real token issuer, or production agent treasury has been verified.
