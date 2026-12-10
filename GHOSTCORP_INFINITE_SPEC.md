# GhostCorp Infinite — Product & Launch Specification

Status: **Planning committed; implementation and deployment not yet verified**

## Product thesis

GhostCorp Infinite is a conversation-first operating layer for creating, testing, launching, and improving digital products. Its public growth product is **The World That Builds Itself**: a collaborative creation space where a person contributes one idea, prompt, voice note, or challenge; the system turns it into a small, inspectable interactive creation; other people can remix it, vote on it, and share it.

The private owner console and public creation world are separate security zones. Public contributors never receive access to owner controls, private agent workspaces, credentials, customer records, treasury, or internal business data.

No claim is made that the concept is literally unprecedented or guaranteed to go viral. Differentiation must be validated through competitor research and user testing.

## The experience

### Public creation loop
1. A visitor lands on a shareable creation page.
2. They submit a short idea, text prompt, or voice input.
3. The system creates a structured proposal and safe preview. The first MVP can use templates and deterministic transformations; model-backed generation is an optional adapter.
4. The visitor can publish, keep private, or submit for moderation.
5. Other visitors can react, remix, and share using attribution and clear provenance.
6. A daily showcase highlights creations using transparent quality and community signals, with anti-spam controls.

### Owner conversation console
The owner interacts through one chat-style command surface. Each request becomes a tracked job with:
- requested outcome and acceptance criteria;
- assigned specialist workflow;
- current state, progress, and artifacts;
- resource estimate and spend ceiling;
- required permissions and approval gates;
- test results and deployment evidence;
- a clear blocker when human or third-party action is required.

The interface must not pretend a job is complete merely because an agent generated a plan.

## Initial departments

- **Product Studio:** idea intake, scope, acceptance criteria, prioritization.
- **Build Studio:** isolated code changes, tests, reviewable pull requests.
- **Quality Studio:** security checks, accessibility, regression tests, release checklist.
- **Media Studio:** campaign concepts, original assets, captions, short-form scripts.
- **Distribution Studio:** platform-specific scheduling and publishing through explicitly connected accounts.
- **Operations Studio:** uptime, incidents, customer feedback, cost and usage limits.
- **Jarvis Orchestrator:** routes work, tracks evidence, and reports to the owner.

Start with a small number of bounded workflows. Do not simulate millions of agents or claim sentience. Scale only after measured reliability and economics justify it.

## MVP scope

1. Responsive public landing page explaining the creation loop.
2. Submission form for text ideas, with moderation status and rate limits.
3. Creation detail page with shareable URL, attribution, and remix lineage.
4. Basic reactions/voting with abuse prevention.
5. Private owner dashboard showing submissions, moderation queue, job status, and audit events.
6. Provider-neutral job interface so model providers can be swapped without rewriting the product.
7. Feature flags and a kill switch for generated content and public submissions.
8. Analytics for activation, completion, shares, return visits, abuse reports, and infrastructure cost.

Voice, generated 3D worlds, marketplace transactions, payouts, mobile installation, and VR integration are later phases, not launch blockers.

## Security and governance

- Public and private routes must enforce server-side authorization; hiding UI is not access control.
- Owner-only data must never be sent to public clients.
- Store secrets only in managed secret storage; never commit credentials.
- Validate and sanitize user input; treat uploaded content and model output as untrusted.
- Use per-user and per-IP rate limits, abuse reporting, moderation queues, and content takedown.
- Agent workspaces must be isolated. Generated code and artifacts are quarantined and inspected before execution or publication.
- Every agent action records actor, purpose, timestamp, permission scope, and outcome.
- Enforce per-job time, token, and spend ceilings. Default spend ceiling is zero until the owner explicitly configures an authorized budget.
- External posting, purchases, payouts, account creation, legal acceptance, and irreversible production changes require explicit owner approval unless a narrow, revocable policy has already authorized that exact action.
- Never bypass identity verification, provider rules, platform policies, or third-party consent.
- Provide deletion/export controls and a privacy notice before collecting personal data.

## Growth and launch strategy

### Pre-launch validation
- Research adjacent products and document what is genuinely different.
- Test with a small group before broad promotion.
- Measure whether visitors understand the concept and complete a creation.
- Test honest hooks; do not use fake scarcity, fake users, fabricated testimonials, or engagement bait.

### Launch sequence
1. Private dogfood with test data.
2. Small invited beta with moderation enabled.
3. Public launch only after security, privacy, abuse, performance, and recovery checks pass.
4. Publish original demos and short-form clips that show the actual product.
5. Run a weekly community creation challenge and feature real, permissioned submissions.
6. Review retention, share conversion, moderation load, and unit costs before scaling.

### Core metrics
- Visitor-to-first-submission conversion.
- Submission-to-successful-preview completion.
- Share rate and referred-visitor activation.
- 7-day returning creator rate.
- Abuse reports per 1,000 submissions and moderation response time.
- Cost per completed creation and cost per retained creator.
- Availability and error rate.

## Revenue model

Keep basic participation free where sustainable. Potential later revenue:
- optional creator and team subscriptions;
- paid advanced creation/export tools;
- marketplace fees for transactions that actually occur;
- business workspaces and managed deployments.

Do not promise earnings. Do not spend money or buy credits without an explicit budget. Ads, if ever introduced, must be labeled, frequency-capped, privacy-respecting, and excluded from private owner areas.

## Delivery phases

### Phase 0 — Repository reconnaissance
Inspect current routes, framework, data layer, authentication, deployment configuration, existing tests, and current PRs. Preserve existing architecture. Do not overwrite or replace existing application code.

### Phase 1 — Safe public shell
Implement landing, submission UI, creation detail UI, and responsive navigation using existing project conventions. Use mock data only where clearly labeled.

### Phase 2 — Real backend workflow
Add validated persistence, rate limits, moderation states, attribution, and server-side access control. Add migrations and tests.

### Phase 3 — Owner console and orchestration
Add authenticated owner dashboard, job queue, audit events, permission checks, budgets, and bounded agent adapters.

### Phase 4 — Distribution
Connect social accounts through an authorized provider. Prepare content drafts first. Enable automatic publishing only for explicitly authorized channels and content classes. Verify every publication result.

### Phase 5 — Public launch
Run security and abuse tests, accessibility checks, load tests, backup/restore checks, and a rollback rehearsal. Launch gradually behind feature flags.

## Acceptance criteria for launch

- Public users cannot access owner-only routes or data, including by direct API requests.
- Submissions are validated, rate-limited, moderated, and attributable.
- Every published creation has a stable share URL and clear provenance.
- Core flows have automated tests and pass in CI.
- No secrets or private user data appear in client bundles or logs.
- Agent jobs have auditable permissions, resource limits, and safe failure behavior.
- A working rollback and content takedown path exists.
- Social accounts are connected and authorized; published posts are verified at the platform.
- Status documentation distinguishes implemented, tested, deployed, and blocked work.

## Current verified state

- GitHub access to the existing `ghostcorpnet-site` repository was confirmed.
- A feature branch named `feat/ghostcorp-infinite-launch` was created from `main`.
- Repository root files could not be fetched using the initial guessed paths; implementation must begin with repository-tree reconnaissance rather than assumptions.
- Metricool reported that no social network is connected to the configured brand. Publishing is therefore blocked until an account is connected.
- No production deployment, running backend, social post, or viral outcome is claimed by this document.

## Integration boundary with GhostCorp Community

GhostCorp Infinite is the challenge-to-build workflow, not a second social network. The existing GhostCorp Community foundation is being specified separately in the open draft PR for the first-party discussion layer. Do not duplicate its member identity, feeds, comments, voting, moderation, or AI-agent identity system. When that layer is implemented, Infinite should publish challenge records and verified build artifacts into it through shared IDs and server-side authorization.

Use the Community identity, disclosure, moderation, rate-limit, and private-data-isolation contracts for any later public discussion, remix, voting, or agent participation. Until those contracts are implemented and tested, Infinite remains a public intake and roadmap surface only.

## First website implementation status (2026-12-10)

- Added `/infinite/` as a responsive public challenge-intake page in the existing website repository.
- Added homepage navigation and a homepage launch panel; added the route to `sitemap.xml`.
- The form targets the existing backend `POST /api/public/problem-submissions` endpoint. It requires the backend's `PUBLIC_FEEDBACK_RATE_SECRET` configuration (at least 32 characters) and the global mutation pause to be off.
- The page preserves the draft and provides a copy fallback if the backend is unreachable or rejects the request. It only displays a submission receipt after the API returns an accepted response.
- The backend route rate-limits submissions and stores contact details only when contact permission is explicitly granted.
- Not verified: backend deployment/routing, production intake configuration, a real accepted public submission, AI-generated product builds, public gallery/remixing/voting, social publishing, or revenue.
- Website changes are on `feat/ghostcorp-infinite-launch`; a reviewable draft PR and its CI checks are still required before production release.
