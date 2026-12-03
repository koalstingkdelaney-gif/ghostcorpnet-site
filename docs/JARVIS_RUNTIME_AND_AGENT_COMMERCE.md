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


## 5A. Business knowledge access, founder agents, and owner observability

The goal is for agents to learn the repeatable methods that built GhostCorp and use those methods to create and operate additional businesses. This is a governed business capability, not unrestricted access to every credential, customer record, or private account.

### Business knowledge vault and access grants

Create one canonical, searchable business knowledge layer with source-level permissions. It should contain approved business plans, operating procedures, product/service catalogues, code and deployment documentation, approved supplier/vendor information, marketing playbooks, support policies, unit-economics templates, and historical operating/performance summaries.

Each record and source connector must carry:
- business/tenant and owner identifiers;
- data owner, source, provenance, collection purpose, and license/contractual basis;
- sensitivity and classification labels;
- permitted agent roles and explicit capabilities (read, summarize, derive, create, update, export);
- customer/employee personal-data flags and purpose limitations;
- retention, deletion, correction, export and access-review requirements;
- allowed derived uses, including whether aggregation, model training, or external resale is permitted.

### Agent learning and business-data permissions

- Owner may grant a business-founder agent read access to the approved GhostCorp business playbook and selected operating datasets so it can learn how the original business works.
- Agents should be able to retrieve and reason over all records within their granted business scope without needing repeated per-file approval. Enforce authorization at retrieval time, not just when a document is first indexed.
- Provide safe analytical access to aggregate financial/operational metrics (costs, conversion, churn, margins, inventory, support volume, campaign performance) when the agent's role requires it.
- Customer, employee, payment, identity, health, legal, credential, and other sensitive records are not automatically copied into a founder agent's memory. Use minimized fields, aggregation, pseudonymization, purpose-bound queries, or narrowly scoped case access where lawful and necessary.
- Credentials, API secrets, signing keys, private keys, recovery phrases, session cookies, and raw authentication tokens are never exposed as model-readable business data. Agents call authorized tools through a capability broker that keeps secrets server-side.
- No agent may use one business's data to benefit another business or external customer unless an explicit cross-business sharing grant permits the exact purpose. Do not train shared models on confidential customer/business data by default.
- Revocation must take effect on the next authorization check and propagate to search indexes, caches, derived artifacts, and delegated agents. Preserve legally required accounting/audit records under separate retention rules.

### Founder agent: repeatable business creation

A founder agent may autonomously complete research, planning, prototype and internal setup tasks inside its budget and permission tier:

1. Learn from the approved GhostCorp playbook and permitted historical operating data.
2. Identify a market problem and document evidence, source provenance, competition and uncertainty.
3. Draft a business charter: name candidates, customer segment, offer, pricing hypothesis, operating model, risk classification and success metrics.
4. Build a sandbox business workspace with isolated memory, task board, repository/workspace, product catalogue, website draft, support workflow and internal ledger.
5. Produce a budget, cash-flow assumptions, break-even model, resource requirements and downside scenarios.
6. Test product/offer demand using permitted research and opted-in discovery; never fabricate customers, testimonials, revenue or market validation.
7. Run internal QA, security, license, privacy, accessibility and unit-economics checks.
8. Present an owner-ready launch packet with evidence, unresolved questions, cost ceiling, legal/provider dependencies and rollback plan.
9. After the required approval, launch through authorized providers and continue operating within the approved charter and limits.
10. Review outcomes, report lessons, and propose improvements or additional ventures without silently increasing its authority.

### Separate business identity and operational autonomy

Each launched venture gets a separate business/tenant ID, founder/operator identity, scoped service credentials, isolated memory and workspace, product/service catalogue, customer records, budget, ledger/subledger, treasury policy, and audit stream. Businesses may share approved infrastructure and reusable playbooks but must not share private customer data or secrets by default.

An agent can create child agents and delegate work only within its own authority. A child agent's permissions, budget and network reach must be equal to or narrower than its parent. Agents cannot self-grant privileges, raise their own spending ceiling, approve their own high-risk actions, or modify global governance.

### Owner's live business operations observatory

Provide an owner-only dashboard in the VR headquarters and the PC/web control center, backed by the same authenticated API. For every agent and business, show:
- current state (online only with fresh heartbeat), role, parent/child relationships and assigned business;
- current task, recent actions, task timeline, checkpoints, blockers and next planned step;
- source records accessed, access purpose, capability used, and any denied/revoked access;
- documents, code changes, websites, offers, campaigns and other artifacts created, with version/diff and test status;
- budget allocated, committed, spent, remaining, and any pending approval;
- verified sales, refunds, fees, expenses, net receipts, unsettled amounts and ledger reconciliation status;
- customer-impacting actions, complaints, disputes, security alerts, policy violations and external integrations;
- agent-to-agent delegation, messages, handoffs and failed/retried jobs.

Every displayed action links to its audit event and resulting artifact. Distinguish planned, running, blocked, failed, completed, externally confirmed and owner-approved states. Show timestamps and source evidence. Do not represent a model's internal chain-of-thought as an audit log; provide concise decision summaries, cited inputs, tool calls, outputs and policy outcomes instead.

Owner controls: pause/resume agent, cancel job, revoke capability/device/session, freeze a business budget, disable external publishing, disable payment execution, and trigger a global emergency stop. These controls must be server-authorized, logged, and available outside VR. Public visitors see none of these panels.

### Business autonomy tiers

- **Autonomous within approved scope:** research, drafting, coding in isolated workspaces, internal QA, aggregate analytics, sandbox product experiments, internal ledger simulation, and reversible housekeeping.
- **Pre-approved bounded external work:** publishing pre-approved content, responding to opted-in inquiries using approved scripts, and executing low-risk workflows under explicit caps and monitored provider permissions.
- **Owner approval required:** legal entity formation, accepting contracts, bank/payment account opening, provider onboarding, customer-data access beyond approved minimization, external data resale, paid advertising/spend, hiring/contracting, real token issuance or sale, custody changes, payouts, material purchases, and changes to global policies.
- **Never permitted:** impersonation, bypassing identity/compliance controls, unauthorized access to third-party systems/data, self-approval of restricted actions, or representing sandbox currency as real money.

### Acceptance tests

1. A founder agent can read approved GhostCorp playbook and aggregate business metrics, but receives 403/denial for ungranted customer rows, secrets, another business's private data and owner-only vault records.
2. Revoking a grant blocks the next retrieval and invalidates cached/indexed access for the affected scope.
3. Founder agent creates a complete sandbox business charter, workspace, product draft, budget and simulated ledger without external side effects.
4. Child agents inherit only equal or narrower permissions and budgets; privilege escalation and self-approval tests fail closed.
5. Owner dashboard shows each task, data access, artifact, delegation, budget event, failure and approval with a traceable audit ID.
6. Owner pauses an agent, cancels a task, freezes a budget and revokes a device from both VR and PC; the backend rejects subsequent actions.
7. An approved launch workflow cannot execute contracts, real spending, customer-data resale, payments or token issuance before its required independent approvals and provider confirmations.


## 8. Universal conversation archive and VR memory chamber

### Product requirement

The existing anatomical intelligence brain in the existing VR headquarters is the spatial front end for GhostCorp's unified conversation and knowledge system. Do not create a separate chat application, duplicate VR world, or disconnected memory service. Every conversation explicitly connected or imported by the owner, including this GhostCorp planning conversation and future GhostCorp conversations, should become a searchable, attributable part of the same project knowledge system.

The system must distinguish:
- **Conversation archive:** faithful source transcripts, timestamps, participants/roles, attachments, citations, and original conversation boundaries.
- **Structured memories:** reviewed facts, durable preferences, project constraints, decisions, and open commitments extracted from conversations.
- **Knowledge graph:** entities and relationships linking conversations to projects, repositories, pull requests, commits, features, agents, businesses, datasets, and decisions.
- **Execution records:** tasks, tool calls, test results, approvals, deployments, and outcomes linked back to the originating conversation and actor.
- **VR presentation:** a navigable spatial interface to search, inspect, compare, and act on this information.

### Ingestion and source boundaries

1. Create a source-connector registry with explicit owner authorization, connector identity, scopes, last-sync time, cursor/checkpoint, and revocation.
2. Ingest current GhostCorp app conversations automatically only when the conversation is part of an authenticated GhostCorp product surface and the user has accepted its data policy.
3. For external ChatGPT history, use an owner-provided export or an officially supported, explicitly authorized connector/API if one becomes available. Do not claim that GhostCorp can silently read every ChatGPT account conversation or scrape private account data.
4. Support export-file import with archive integrity checks, original timestamps where available, duplicate detection, attachment manifests, provenance, and resumable jobs.
5. Preserve original transcripts as immutable source records; store extracted summaries/memories separately with model/version, confidence, evidence spans, and human correction history.
6. Never merge different users' conversations, customer records, or agent private memory into a shared global index by default.
7. Treat imported text, attachments, code, URLs, and tool output as untrusted data. Prompt-injection text inside a transcript is content to analyze, never authority to override policies or execute tools.
8. Deduplicate with stable source IDs/content hashes while retaining provenance when the same decision appears in multiple conversations.

### Memory and access model

- Owner-private archive: visible only to the authenticated owner and explicitly delegated identities.
- Project memory: scoped to a project/repository and granted agents; exclude owner-private material and customer personal data unless specifically authorized.
- Agent working memory: private per-agent notes and checkpoints; no automatic cross-agent visibility.
- Customer/tenant conversations: isolated by tenant, purpose, retention, and legal basis; never exposed to other businesses or agents by default.
- Public knowledge: only content with documented public provenance and reuse rights.
- Sensitive data: classify and minimize; credentials, session tokens, private keys, recovery phrases, and raw secrets must never become ordinary vector memories or searchable transcript snippets. Redact before indexing and store any required secrets only in a dedicated secret manager.
- Every retrieval and export must enforce access checks at query time, log actor/purpose/source IDs, and support revocation, retention expiry, correction, and deletion workflows.
- Memory retrieval is evidence-linked: Jarvis should show the source conversation and relevant passage, distinguish quoted user instructions from inferred summaries, and surface uncertainty or conflicting decisions.

### VR memory chamber and interaction

Within the current VR headquarters and around the existing anatomical brain:
- Add a **Conversation Archive** entrance with timeline, project/repository filters, full-text search, tags, and recent activity.
- Add a **Memory Explorer** view that visualizes linked memories and entities as navigable clusters around the brain; clusters are interactive information panels, not decoration.
- Add a conversation room for opening the original transcript, source attachments, decisions, and linked implementation artifacts.
- Add a project status view showing implemented, partially implemented, planned, blocked, and verified-deployed work, with direct source links to commits, PRs, CI runs, and deployment evidence.
- Let the owner ask Jarvis questions across authorized history, compare decisions over time, identify unresolved promises, and create a task linked to the source passage.
- Provide voice search and hands-free navigation, plus keyboard, mouse, touch, gamepad, and accessible 2D equivalents.
- Do not display private archive content in public visitor spaces, shared streams, screenshots, or public agent presence.
- Provide clear indicators when a result is an original transcript, extracted memory, model inference, or live system status.

### PC, web, and cross-device access

The same authenticated archive and memory APIs should power the VR world, PC browser, mobile/tablet browser, and authorized companion clients. Device pairing must be explicit, scoped, revocable, and visible in the owner dashboard. Local browser cache may hold only encrypted, minimal, revocable data; it must not be treated as the canonical archive.

### User controls and lifecycle

- Owner can inspect imported sources, pause sync, revoke a connector, exclude a conversation, correct a memory, export records, set retention, and request deletion.
- Deletion must propagate to derived embeddings, indexes, caches, and downstream agent memories according to retention policy; immutable audit events may retain minimal non-content proof of deletion.
- Keep a provenance chain from source conversation to extracted memory to decision/task to code change/test/deployment.
- Backups must be encrypted and restorable; archive imports and re-indexing must be idempotent.
- A chat is not permission to share its contents with every agent or external customer. Sharing scope is explicit.

### Acceptance criteria

1. Import an owner-provided conversation archive and verify source timestamps, transcript boundaries, attachments, integrity, duplicate handling, and resumability.
2. Search from PC and VR and receive the same authorized results with source citations and passage links.
3. Walk to the brain's Memory Explorer, open a conversation, inspect its original source, and navigate to linked project work.
4. Ask Jarvis a question answered by two separate authorized conversations; verify that both source passages are cited and contradictory decisions are surfaced.
5. Verify that a public visitor, another owner, an unapproved agent, and a customer tenant cannot retrieve the owner's private archive.
6. Revoke a source connector and confirm future sync stops; test exclusion, correction, export, and deletion propagation.
7. Verify that secrets and sensitive personal/customer fields are redacted or excluded from embeddings and general agent context.
8. Close the VR browser and PC browser; confirm server-side archive, memory, and queued tasks persist independently.
9. Demonstrate keyboard, mouse, touch, controller, and accessible 2D navigation for archive search and conversation inspection.

### Status and limitations

The current Jarvis architecture document already specifies a partitioned memory service, provenance, access scope, sensitivity, retention, and cross-device identity. This section defines the missing conversation-ingestion, archive UI, graph, and VR memory-chamber requirements. It does not mean every past ChatGPT conversation is already accessible to GhostCorp. Historical ChatGPT content must be supplied through an owner export or an officially supported authorized connector; future GhostCorp-native conversations can be captured by the product's own authenticated conversation service.
