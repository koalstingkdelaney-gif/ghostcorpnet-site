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


## New integrated milestone — cross-platform browsers, controller input and offline distribution (2026-12-03)

### Targets
- Desktop browsers on Windows, macOS and Linux.
- Phone and tablet browsers on Android and iOS.
- Meta Quest Browser with WebXR.
- Xbox and PlayStation console browsers where supported, with a reliable 2D fallback. Native console applications are not assumed or claimed.
- Linux server deployment for static assets, FastAPI, persistent database/queue, workers, health checks and backup/restore.

### Implementation
1. Extract movement and interaction into one semantic input layer.
2. Add Gamepad API mapping and calibration for Xbox-style and PlayStation-style controllers, preserving keyboard/mouse, touch and Quest inputs.
3. Add user remapping, dead zones, sensitivity, accessibility and reduced-motion settings.
4. Build device capability profiles with tested graphics budgets and dynamic fallbacks for WebXR/WebGPU limitations.
5. Make the 2D web control surface usable without 3D acceleration and without any controller.
6. Add a public release page with version, device requirements, release notes, checksums/signatures, file size, license, SBOM and provenance.
7. Document self-hosting on Linux, including static hosting, TLS, container image, durable volume, server secrets, health checks, updates, backup/restore and rollback.
8. Add optional downloadable offline bundles and local-LAN/USB sharing. A device that has never received the file cannot download it while disconnected from all networks; first-time offline handoff requires a peer or physical medium already holding the file.
9. Test real console browsers and platform restrictions before describing them as supported. Native console apps require official developer access and certification.

### Acceptance
- One input-action test suite runs against keyboard/mouse, touch, representative Xbox and PlayStation gamepads, and Quest controllers.
- Device/browser matrix records successful launch, controls, fallback, performance, offline cache and update behavior with exact tested versions.
- A fresh Linux host can follow the self-host guide and pass health/restore tests.
- A first-time offline recipient can verify and open a package transferred from a local peer or USB device.
- Public release artifacts include verifiable checksums and provenance; rollback to the previous release is demonstrated.

Status: current code already includes the Quest controls, desktop pointer-look, PWA manifest and a service worker. The generalized controller mapping, console verification, Linux operator guide, signed installers and offline transfer package remain planned.
