# GhostCorpNet connected-universe implementation roadmap

Status: approved product direction; roadmap only. Implementation and deployment are tracked separately and are not implied by this document.

## Confirmed product decisions

- **Visual direction: Hybrid.** Combine cinematic, high-detail science-fiction environments with clean, readable operational interfaces. Use architectural depth, believable scale, layered lighting, animated ambient details, high-quality materials, and restrained holographic UI. Avoid crude block-art, empty decorative buildings, and interfaces that obscure the world.
- **Development scope: All connected.** Build one coherent universe containing the city, private headquarters, AI/digital infrastructure, games, marketplace, exploration frontier, and simulation realm. Deliver it incrementally as connected districts and portals; do not attempt to render or stream the entire universe at once.
- **First release: GhostCorp City — Genesis.** Extend the existing VR experience and shared backend in this repository. Preserve the existing site, business flows, authentication, and APIs.
- **Primary immersive target: Meta Quest 3 Browser using WebXR**, with desktop/mobile fallback. A native Quest application or Meta distribution/certification is a separate future deliverable and must not be claimed until built and verified.

## World structure

1. **GhostCorp City** — central arrival plaza, civic navigation, transport hub, commercial districts, and gateways to the other worlds.
2. **GhostCorp HQ** — private owner-only corporate environment for Jarvis, operations, engineering, treasury, security, research, and approvals.
3. **The Grid** — AI/network infrastructure visualization, agent workspaces, service status, and approved developer tools.
4. **The Arcade** — independent games, multiplayer experiences, events, competitions, and portals.
5. **The Marketplace** — creator storefronts, products, services, virtual items, and commerce integrations.
6. **The Frontier** — exploration zones, planets, stations, vehicles, and user-created environments.
7. **The Dream Realm** — isolated agent simulations, experimentation, training scenarios, and preview worlds.

All worlds share a consistent identity, navigation model, world directory, and approved persistent identity/inventory contracts. Private HQ and business systems remain server-side owner-only resources. Public spaces must not enumerate or access private entities, agents, customer data, finance records, or controls.

## GhostCorp City — Genesis vertical slice

Build and verify one polished connected district before expanding its footprint:

- Central arrival plaza with clear wayfinding and a world directory.
- GhostCorp Tower as the visible landmark and gateway to the private HQ.
- Functional portals to the Technology District, Marketplace, Arcade, Frontier, and Dream Realm.
- A transport station with a first working movement/teleport interaction; vehicles follow after the core world loop is stable.
- Interactive buildings that open real, verified destinations or backend-backed functions rather than decorative facades.
- A city overview/map and accessible desktop/mobile navigation.
- A clear private-HQ boundary and owner sign-in handoff; no client-side secret or hidden URL may grant access.

Acceptance: a Quest 3 user can load the existing /vr/ experience, enter immersive mode where supported, navigate the Genesis district, interact with its portals/buildings, return to the plaza, and see honest offline/degraded states when APIs are unavailable. The same world entry remains usable with desktop/mobile fallback.

## Hybrid visual and interaction standard

- Use a coherent art bible: deep-space/corporate palette, high-contrast readable labels, consistent signage, materials, scale, and lighting.
- Use layered geometry, silhouette landmarks, animated environmental details, emissive accents, reflections selectively, and ambient sound only where performance and accessibility permit.
- Prioritize frame stability on Quest 3: dynamic pixel ratio, level of detail, frustum culling, instancing, compressed textures, baked/static lighting where appropriate, and progressive asset loading.
- Provide comfort options: snap/smooth turning, adjustable movement speed, teleport fallback, seated mode, and reduced motion.
- Make interaction targets large enough for controller rays and touch; support keyboard/mouse and mobile fallback.
- Stream districts and assets on demand. Do not keep all planets, buildings, NPCs, or high-resolution assets resident simultaneously.
- Do not claim photorealism, target frame rate, Quest certification, or hardware compatibility until measured on actual target devices.

## Shared operating architecture

- Keep the existing FastAPI backend and its versioned world/scene APIs as the shared authority for persistent world state.
- Use server-authoritative identity, authorization, world revisions, and event history. Browser/Quest clients never receive service bearer tokens.
- Connect the existing owner-session gateway only after the production OAuth configuration and same-origin routing are verified.
- Treat the current SQLite store as a single-instance foundation; persistent hosting and managed storage are prerequisites for durable production operation and horizontal scaling.
- Connect the existing governed agent runtime through scoped service identities, isolated workspaces, typed events, policy checks, audit records, bounded retries, and approval gates.
- Public game/social services and private business systems use separate authorization scopes and data surfaces.
- Agents may simulate and propose actions; they cannot grant themselves permissions, raise their own budgets, bypass provider onboarding, or perform consequential external actions without the configured authorization.
- Keep new paid API spend at $0 before revenue. Free tiers must follow provider terms and actual quotas. No unlimited compute or free always-on hosting is assumed.

## Development tracks

### Track A — Genesis world and Quest experience
1. Audit the existing `vr/index.html`, scene construction, assets, interaction handlers, accessibility, and Quest smoke tests.
2. Refine the existing scene into the Genesis arrival plaza and connected district, without replacing the current VR app.
3. Add reusable world/portal/building definitions and a versioned manifest compatible with the existing backend scene model.
4. Add progressive loading, LOD, performance telemetry, comfort controls, and clear connection states.
5. Validate navigation and interaction on Quest 3 hardware as well as desktop/mobile browsers.

### Track B — Persistent universe
1. Connect the existing VR client to the shared world snapshot and event APIs through the owner-session gateway where appropriate.
2. Persist scene/object changes with revision checks and safe reconnect behavior.
3. Add public identity and profile boundaries, then social presence and multiplayer only after authorization and abuse controls exist.
4. Add world directory, inventory, saved locations, and cross-district progression through explicit schemas and migration tests.

### Track C — Jarvis and governed AI
1. Reuse the existing agent registry, task queue, world profiles, workspaces, quarantine, audit, and approval foundations.
2. Connect agent presence and tasks to in-world dashboards without inventing live activity.
3. Add event-driven scheduling, bounded memory consolidation, retries/backoff, and multi-agent coordination.
4. Keep simulated characters clearly distinguished from live workers; do not claim consciousness or sentience.

### Track D — Commerce and revenue
1. Reuse the existing storefront and provider-hosted checkout.
2. Add verified provider events, idempotent ledger records, fulfillment tracking, fee/refund reconciliation, and truthful dashboards.
3. Add marketplace and creator listings after moderation, consent, dispute, and payment controls are tested.
4. Keep purchases, payouts, refunds, crypto conversion, account changes, and public outreach behind provider-supported flows and required approvals.

### Track E — Connected experiences and expansion
1. Add Arcade experiences as separate, loadable worlds.
2. Add Frontier exploration zones, transport, and vehicles after movement/performance foundations.
3. Add Dream Realm simulation sandboxes with strict isolation and promotion gates.
4. Add community-created worlds only with explicit consent, asset inspection, quotas, and moderation.
5. Scale world hosting and AI workers only against measured demand, budgets, and available compute.

## Delivery gates and honest status

Every capability is labeled **IMPLEMENTED**, **PARTIAL**, **PLANNED**, **BLOCKED**, or **VERIFIED-DEPLOYED**. A file or commit alone is not proof that a feature works.

For each increment record:
- changed files and commit;
- automated tests actually run and exact result;
- browser/device tests actually performed;
- deployment target, health check, and result;
- authorization/security checks;
- remaining dependencies and owner-required actions.

A successful CI run is not a deployment. A static-site deployment is not proof that the private backend is live. A browser WebXR experience is not a native Quest APK or Meta-certified application.

## Current repository facts at roadmap approval

- The existing VR workspace is under `vr/`, with `vr/index.html` as its current entry point.
- The site repository contains a FastAPI shared backend under `backend/` with persistent task/world/event foundations and a Quest owner-session gateway.
- The VR workspace already has a WebXR headquarters scene, department navigation, Quest controls, local project board, and separate AI/Action Center pages.
- The existing VR README explicitly says the private backend is not live until hosting, durable storage, OAuth configuration, and same-origin routing are completed.
- The existing VR smoke workflow checks static page/script structure. It does not prove Quest hardware performance or live backend connectivity.
- PR #1 adds a governed agent-world runtime foundation. Its three Python-version test jobs were successful on the inspected head commit, but the PR remains a draft and marked unmergeable; review and merge-conflict resolution remain required.
- No production backend deployment, persistent production volume, live Quest-to-backend session, live AI population, or verified revenue is established by this roadmap.

## Immediate next engineering increments

1. Review and safely resolve the existing governed agent-world PR before merging; retain its draft/unmerged state until code review, CI, and conflict checks are complete.
2. Run and record the current backend test suite and VR smoke checks against the latest main commit.
3. Implement the Genesis scene as a small, reviewable extension of the existing `vr/index.html`, beginning with the arrival plaza, world directory, and connected portals.
4. Add explicit world-manifest fixtures and tests that validate public/private boundaries and backend scene compatibility.
5. Complete the owner-session deployment prerequisites before exposing private HQ controls.
6. Test the scene on actual Quest 3 hardware and tune graphics/performance from measurements.
