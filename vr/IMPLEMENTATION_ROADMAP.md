# GhostCorp paired implementation roadmap

Status: plan committed; implementation and deployment are not implied by this document.

## Decision

Build operational persistence and revenue capability together. They are not competing priorities: persistence, identity, permissions, audit, task recovery, and observability are the foundation that makes revenue workflows safe and repeatable. Revenue workflows are the first meaningful business workload used to prove that foundation.

## Track A — Persistent operating core

1. Inventory existing site, backend source, deployment configuration, connected integrations, and tests. Preserve existing architecture; do not create a replacement project.
2. Establish a small authenticated backend API with health/readiness endpoints, owner roles, scoped service identities, request validation, and audit events.
3. Add durable storage for tasks, task events, checkpoints, agent assignments, projects, and integration connection metadata. Never store provider secrets in browser code or repository files.
4. Add a persistent queue with idempotency, retry limits, dead-letter handling, lease recovery, and safe resume after process restart.
5. Add backups, retention rules, restore testing, and status reporting. Headset/browser shutdown must not stop backend work.
6. Connect the Quest 3 VR workspace to these real APIs. Show explicit offline/degraded states; never fabricate live agents or business data.
7. Add desktop/mobile access to the same data so the headset is not a single point of access.

Acceptance: create a task in VR, see it from another authorized client, disconnect the headset, restart a worker, and verify the task resumes from its last durable checkpoint without duplication or data loss.

## Track B — First real revenue workflow

1. Inventory the existing storefront, products, payment methods, customer-facing pages, and provider integration state. Reuse existing connected payment methods; do not collect or expose credentials in chat.
2. Select one existing product/service that can be sold and fulfilled honestly with current capabilities.
3. Implement a compliant product and offer record, customer inquiry/lead record, and consent-aware follow-up queue.
4. Implement checkout handoff using the existing provider-hosted checkout/payment flow. Never store card data.
5. Treat provider-confirmed payment webhooks/API records as the source of truth; never infer payment from a browser redirect or screenshot.
6. Track fulfillment, refunds/disputes as provider events, fees, gross receipts, net receipts, and payout status separately.
7. Keep outreach, refunds, payouts, bank changes, spending, legal commitments, and other consequential actions behind explicit configured approvals.
8. Add a revenue dashboard sourced from verified events, not demo numbers.

Acceptance: a test-mode or otherwise authorized end-to-end transaction is created, provider-confirmed, recorded once, fulfilled in the agreed way, reconciled with fees/net amount, and visible in the VR headquarters and ordinary website. Production launch requires the payment provider's required account verification and the owner's approval.

## Shared control and safety

- $0 personal spending and no paid API fallback by default.
- Free tiers are used only within provider terms and documented quotas; no duplicate-account or quota-evasion behavior.
- Local models are used where authorized hardware can run them; hosted inference is optional and privacy-filtered.
- Third-party compute is used only with explicit permission and verified availability.
- Agents get least-privilege capabilities, bounded resource budgets, isolated workspaces, and audit trails.
- The system may autonomously perform reversible low-risk tasks. External communications, purchases, transfers, destructive changes, legal commitments, and account/permission changes require their configured approval.
- Every status is labeled implemented, partial, planned, blocked, or verified-deployed and backed by test/deployment evidence.

## Delivery order

**Milestone 0 — Repository and deployment inventory:** identify the real current backend, website, deployment target, integration state, and tests.

**Milestone 1 — Shared operational spine:** authentication, policy, audit, durable task state, queue, checkpoint/recovery, health, and backups.

**Milestone 2 — First revenue vertical slice:** one existing offer, compliant customer intake, provider-hosted checkout, verified payment event, fulfillment tracking, and net-revenue reconciliation.

**Milestone 3 — VR operational integration:** live task/agent/revenue/status panels connected to the same backend; create and manage approved work from inside Quest 3.

**Milestone 4 — Expand safely:** more departments, products, model providers, workers, offline synchronization, research and product-development loops, and measured performance improvements.

## Progress reporting

For each milestone, record changed files, commit, tests actually run and their results, deployment run and result, and remaining blockers. A commit is not a deployment; a successful static-site deployment is not proof that the private backend or payment workflow is live.


## New integrated milestone — founder agents and owner business observatory (2026-12-03)

Build on the existing Jarvis runtime, vault, agent governance, accounting and data-product architecture. Do not create a parallel business-builder application.

### Deliverables
1. Canonical business knowledge vault with source provenance, classification, license/purpose, tenant ownership, retention and scoped agent grants.
2. Founder-agent role that can study approved GhostCorp playbooks and aggregate operational metrics without receiving raw secrets or unrestricted customer records.
3. Sandbox business creation flow: evidence-backed opportunity research, charter, offer/pricing, budget, workspace, repository, product catalogue, website draft, support workflow and simulated ledger.
4. Per-business tenant isolation for memory, tasks, credentials, customers, budgets, subledgers and audit events.
5. Hierarchical agent delegation with child permissions and budgets no broader than the parent.
6. Owner-only live observatory in VR and PC/web: heartbeats, task timeline, data access, decisions, artifacts/diffs, approvals, spend, verified sales, ledger reconciliation, failures and agent handoffs.
7. Owner controls to pause agents, cancel tasks, revoke grants/devices, freeze budgets and invoke emergency stop from outside VR.
8. Independent approval gates for legal formation/contracts, account onboarding, real spend, customer-data resale, payments, token issuance, custody and payouts.

### Acceptance gates
- Prove an agent can access the approved playbook and aggregate metrics while sensitive rows, credentials, owner-only data and other businesses' private records remain inaccessible.
- Prove access revocation propagates to retrieval, indexes, caches and delegated agents.
- Create a complete sandbox business without external side effects; test no fabricated customers, revenue or demand validation.
- Prove child agents cannot escalate privileges or self-approve restricted actions.
- Trace every owner dashboard activity to a backend audit event and artifact.
- Prove pause, cancellation, budget freeze and emergency stop reject subsequent work from both VR and PC.
- Launch one real business workflow only after legal/provider checks, owner approval, customer disclosures and payment reconciliation are independently verified.

Status: specification and acceptance criteria are in PR #29. Founder-agent execution, comprehensive business-data connectors, observatory UI, sandbox workspace creation and production enforcement remain unimplemented until code and deployment tests pass.


## Integrated milestone: Universal Chat Archive and Anatomical Brain Memory Explorer

This milestone extends the existing VR world and existing anatomical intelligence core. It is not a separate app or duplicate brain.

1. Build an authenticated conversation ingestion API and connector registry for GhostCorp-native conversations.
2. Add an owner-controlled ChatGPT export importer and documented adapter boundary for future official authorized connectors; never assume access to the user's full ChatGPT account history.
3. Preserve original transcript, timestamp, attachment manifest and source identity; create separate evidence-linked memory records and knowledge-graph relationships.
4. Connect each conversation to projects, repositories, issues, pull requests, commits, agents, business entities, tasks, approvals, tests and deployment evidence.
5. Build the VR Conversation Archive, timeline, Memory Explorer, conversation rooms, project status panels and voice search around the existing brain.
6. Deliver the same archive and memory experience in the PC/mobile web UI, with synchronized owner authentication and explicit device revocation.
7. Enforce owner-private, project, per-agent, customer-tenant and public scopes at query time. Exclude secrets from embeddings and general model context.
8. Add source pause/revoke, conversation exclusion, correction, export, retention and deletion propagation, with encrypted backups and restore drills.
9. Ensure public visitors and unapproved agents cannot view owner history; all access and exports must be audited.

Acceptance: import a supplied archive idempotently; search and cite original passages from both PC and VR; walk to the existing brain, open a conversation and follow its linked repository work; demonstrate cross-chat reasoning with source citations; prove isolation, revocation, deletion and secret redaction; verify archive persistence after browsers close.

Status: architecture specified in `docs/JARVIS_RUNTIME_AND_AGENT_COMMERCE.md`; ingestion service, importer, VR archive UI, graph visualization and production authorization tests remain to be implemented and deployed.
