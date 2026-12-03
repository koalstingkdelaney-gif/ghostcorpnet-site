# GhostCorp VR workspace

The existing website's immersive experience lives at /vr/ and is designed for the Meta Quest 3 Browser as a WebXR site.

## What works in the website code

- A large 3D GhostCorp headquarters scene with department portals and a neural-network visualization.
- Immersive WebXR entry with controller rays, smooth left-stick movement, right-stick snap turns and desktop fallback.
- Direct controller-trigger navigation: point at a department portal and press Trigger; point at the floor and press Trigger to teleport.
- An in-world operations console with launchers for local AI chat, the owner Action Center, developer workbench, local project board, GitHub and the public website.
- A Brand District with a kiosk for each of the 11 GhostCorp brands plus the Gumroad store and agency services — every kiosk opens its real, verified page.
- A Fleet Deck with quarters and a roster wall for all 16 fleet bots, shown honestly on standby while the live feed is offline.
- An operations console with STORE, SERVICES and AFFILIATES launchers alongside the existing tools.
- A local-first project board for tasks, status, priority, and export/import backup.
- A separate WebGPU local chat page using a small quantized model, loaded only after the owner presses Initialize.

## Business world (2026-11-29)

The headquarters is now a business world: every part of the business is reachable from inside VR.

- **Brand District** (west wing): one kiosk per brand — ActLattice, CivicWarden, ClassWarden, FinLattice, FrontierLattice, HealthLattice, HireWarden, IncidentLattice, LawWarden, SourceLattice, SupportWarden — each opening its real page under `https://ghostcorpnet.com/brands/<name>/`, plus a store kiosk (flagship $29 Studio Edition playbook at `https://ghostcorpnet.gumroad.com/l/hdigmr`) and a services kiosk (`/services/ai-agency.html`: AI Website $499 + $99/mo, AI Front Desk $299 + $149/mo, Property Video Walkthroughs $199 or 4-pack $599). All linked URLs were verified HTTP 200 before wiring.
- **Fleet Deck** (east wing): quarters for all 16 fleet bots — Sentience, Jarvis, ChatGPT, Ultron, Puck, Lexicon, Forge, Vesper, Reel, Cut, Stage, Sieve, Angle, Compass, the Google Geek crew, the Dork Scouts — with a roster wall naming each bot's true role and assignment.
- **Operations console**: new top row of STORE (Gumroad store), SERVICES (agency page) and AFFILIATES (`/affiliates`, 30% partner program) launchers. The existing RESEARCH card already opens `/articles/`.

## Live-data and private-operation boundaries (2026-11-30)

- The VR page polls the Worker `/live-data` endpoint first, then falls back to `/vr/live-data.json`. The checked-in fallback snapshot currently reports 24,629 leads, 203 of 298 ideas built, and 1,190 sent outreach events, generated at 2026-11-30 17:46 UTC. These are publisher-supplied operational counters, not independently reconciled financial results.
- The snapshot reports gross verified revenue of $0 across two orders, verified on 2026-11-29. No revenue claim or owner payout is inferred from that field.
- Fleet activity shown in the world is derived from the snapshot's recent events and totals. It is not proof that 16 autonomous agents are continuously executing tasks; heartbeat-backed runtime presence remains a separate requirement.
- The public `POST /vr-task` endpoint records bounded task submissions in the Worker KV inbox. It does not itself execute the task or guarantee a bot response; the private fleet bridge must drain and process it.
- The private Command Center remains locked until the private backend, owner sign-in, and authorized session bridge are deployed and verified. No secrets, internal ledgers, or customer records are exposed in the public VR page.
- Payhip is deliberately not linked because the previous repository check recorded provider trial-wall responses; recheck before enabling it.
- The VR page is a WebXR/PWA experience, not a signed native Quest APK. Actual Quest 3 controller, thermal, frame-rate, and long-session testing still needs a physical headset session.

## Use on Quest 3

1. Open https://ghostcorpnet.com/vr/ in Meta Quest Browser.
2. Wait for the 3D world to report ready.
3. Press ENTER QUEST VR.
4. Point either controller at the floating operations console and press Trigger to launch a tool.
5. Point at a department portal and press Trigger to move there. Point at the floor and press Trigger to teleport.
6. Use the left thumbstick to move and the right thumbstick for snap turns.

## Update from the existing website

- Open **DEV WORKBENCH** inside the VR headquarters.
- Choose **OPEN GITHUB EDITOR** to edit the exact `vr/index.html` source in the authenticated GitHub web editor.
- Commit the change to the existing repository. The existing GitHub Pages deployment workflow publishes website changes.
- Reopen or reload `https://ghostcorpnet.com/vr/` to receive the latest version. The service worker refreshes the cached VR shell and static assets after deployment.
- The workbench's local Save Draft and Preview remain local-only; they do not publish code. No GitHub access token is stored in browser code.

## Install and offline readiness

- `manifest.webmanifest` and `sw.js` make the existing VR route PWA-ready, with an install/update control and cached local pages.
- After the first successful online load, the service worker can serve the local VR shell offline. Private APIs and model downloads still need connectivity.
- Meta's official distribution options are hosted WebXR and a separately packaged Quest PWA. A signed Quest package requires Meta developer setup, signing, and testing; a website cannot silently install an APK onto the headset.
- See [INSTALL_AND_UPDATE.md](INSTALL_AND_UPDATE.md) for the exact update flow and remaining packaging gates.

## Important limits

- The VR page is a browser-based WebXR workspace, not a native Quest APK.
- The frontend has no live private backend connection until the FastAPI service is deployed with durable storage and the domain routes /auth/* and /api/* to it.
- Agent presence and private business data are never fabricated. The page reports backend unavailability rather than claiming simulated agents are live.
- The Action Center will remain unavailable for private operations until that server-side deployment and owner OAuth configuration are complete.
- The local Project Board stores data in this browser's local storage only. Export a backup to move it to another device.
- Local AI chat uses the device's WebGPU runtime. Actual model compatibility, memory and thermal performance must still be verified on the headset.
- The developer workbench saves a local draft; publishing production code still requires authenticated GitHub access.
- No paid services, paid API fallback, or automatic billing are enabled by this frontend.

## Public metaverse accounts and in-world internet (2026-11-30)

This is the next product architecture, not a claim that these capabilities are already deployed.

### Accounts and world routing

- Every visitor can create their own account with a unique identity, profile, avatar, and personal-world record. A visitor's world and business data are scoped to that account or tenant; one visitor must never be able to read or change another visitor's records by changing an ID in a request.
- Visitors can enter a limited public/guest session before registering. Guest worlds are temporary; saving a world, publishing a business, or syncing progress across devices requires an account.
- After sign-in, the public hub routes each visitor to their own personal space and lets them enter shared public districts, games, events, and creator spaces.
- The GhostCorp owner world is a separate protected destination. Only a verified owner session can enter it, and every private API must independently enforce owner authorization. Hiding a portal in JavaScript is not access control.
- Public account registration never grants owner privileges or access to GhostCorp's private agents, business records, treasury, customer data, secrets, or administration.
- Account creation must include secure password hashing or a trusted identity provider, email verification and recovery, session revocation, rate limits, abuse controls, and audit events. Never store plaintext passwords or ship secrets in browser code.

### Internet access from inside VR

- Add an in-world browser room/panel with an address bar, search, back/forward, tabs, bookmarks, and a readable 2D browsing surface that can be used in desktop mode and in the Quest browser-based world.
- Users can browse public websites from inside the world. Websites that allow embedding may appear inside an in-world panel; sites that block framing, require stronger authentication, or need unsupported browser features must open in a separate browser tab/window instead.
- The in-world browser is a user-facing browsing surface, not a server-side proxy that fetches arbitrary URLs. Do not expose backend network access, filesystem access, internal service addresses, cloud metadata endpoints, or private GhostCorp APIs to visitor-controlled URLs.
- External sites keep their own login, payment, privacy, and terms flows. GhostCorp does not collect or relay external passwords or payment details.
- Add safe-link handling, HTTPS preference, phishing warnings where available, popup/download restrictions, and per-account usage limits. Never execute arbitrary visitor-supplied scripts in the GhostCorp application origin.

### Delivery status and gates

- Existing: a WebXR/PWA world at /vr/ and links that can open the public website.
- Partial: owner authentication routes and private API gates exist in the backend code, but production OAuth, secrets, routing, and session bridge are not configured and verified.
- Planned: public registration, account recovery, per-user persistent worlds, tenant isolation, shared multiplayer spaces, creator/business templates, and the in-world browser interface.
- Not verified: production account creation, multiplayer presence, persistent cross-device worlds, embedded browsing across third-party sites, and physical Quest 3 testing.
- Acceptance tests must prove that anonymous visitors cannot reach owner APIs; two ordinary accounts cannot read or mutate each other's worlds; public accounts cannot access owner data; revoked sessions stop working; and unsafe URLs cannot reach internal services.

## Affordable public-world economy (2026-11-30)

The public world should be welcoming at $0. Purchases are optional extras, not a toll booth.

- **Free core:** browsing public worlds, basic avatar, starter personal space, social areas, and core gameplay remain free. Give every new account a useful starter pack of non-transferable world credits.
- **Earnable credits:** let players earn credits through quests, creator challenges, community events, approved marketplace sales, and gameplay milestones. Publish reward rules and daily/weekly limits; do not promise earnings or let bots fabricate rewards.
- **Optional purchases:** sell cosmetic clothing, accessories, emotes, decorations, avatar effects, private-world themes, convenience items, and clearly labeled game expansions. Keep competitive gameplay fair: no pay-to-win stats, paid random loot, or purchases required to progress.
- **Illustrative low-cost price bands (validate with customers before launch):** small cosmetics about $0.49–$2.99; themed bundles about $2.99–$6.99; larger optional world/creator packs about $4.99–$9.99. Offer free alternatives and show the exact total before checkout. These are proposed test prices, not live listings.
- **Credits:** offer small, clearly priced credit packs only after the payment provider and refund flow are verified. Show the USD equivalent, balance, and item cost before purchase. No hidden fees, forced subscriptions, surprise auto-renewal, or expiring purchased credits. Keep purchased credits distinct from promotional credits if their terms differ.
- **Creator marketplace:** let users publish eligible original items and worlds, set transparent prices, and earn a disclosed share after refunds, fraud checks, and provider fees. Use moderation, IP reporting, age-appropriate controls, and clear seller terms.
- **Checkout:** reuse the website's existing payment provider integration only after confirming the actual provider, merchant account, supported checkout/session API, webhook signature verification, refund handling, and fulfillment events. VR-only products must be stored in the VR catalog and must not be added to public website product listings. The VR client never receives payment secrets and never grants an item merely because the browser says payment succeeded.
- **Entitlements:** the server verifies the signed provider webhook, records an idempotent order, credits the wallet or grants the exact item, and writes an audit event. Users can restore purchases across devices. Add rate limits, fraud controls, parental/age safeguards where required, and a support/refund path.
- **Cost discipline:** no paid AI calls are needed to browse the catalog, equip items, or spend credits. Keep the economy independent of AI/API usage. Avoid charging users for routine account storage or basic world access.
- **Launch gate:** first ship a small VR-only catalog with cosmetic test items and a sandbox checkout. Do not accept live money until the existing provider integration is confirmed and end-to-end test purchases, duplicate webhooks, refunds, and entitlement restoration pass.

This economy is a product specification, not a claim that products, credit balances, checkout, or payouts are live.

## Owner Headquarters World Monitor: continuous live feeds (2026-11-30)

The owner's private VR headquarters contains a **World Monitor wall** with one dedicated tile for every registered account. This is a continuously updating live dashboard, not a click-to-load gallery.

### Continuous viewing behavior

- Each account gets its own persistent tile showing that account's world feed whenever the account is online and its owner-view sharing setting is enabled.
- Tiles connect automatically when the visitor enters their world and reconnect safely after brief network interruptions. The owner does not need to click a tile to start or refresh viewing.
- All permitted feeds are visible simultaneously in the wall. The owner can optionally enlarge a tile, but enlargement is not required to see the live feed.
- Offline accounts show a clear offline/last-seen state rather than a frozen frame presented as live.
- Show connection health and last-frame time so stale streams are never mistaken for current activity.
- Visitors can pause or disable owner viewing at any time. The sharing indicator remains visible to them while their world is being streamed. The setting and audience are clearly explained during account setup and available in account privacy controls.
- Use adaptive stream quality, frame-rate limits, and bandwidth-aware layouts so a large number of feeds does not overwhelm the headset, visitor devices, or hosting budget. Prioritize visible tiles and degrade resolution/frame rate gracefully; do not silently drop consent or privacy controls.

### Permission and trust boundary

- The World Monitor and all its feeds are visible only to the verified GhostCorp owner session inside the private HQ. Enforce authorization server-side for every feed and metadata request.
- Continuous viewing is enabled only for accounts that explicitly opt in to continuous owner-view sharing. Do not silently activate screen capture or bypass device/browser permission prompts.
- The feed is limited to the visitor's GhostCorp world view. It does not capture their desktop, other applications, keystrokes, private messages, camera, or microphone.
- No covert recording. Live feeds are transient by default; recording requires a separate explicit consent flow, visible indicators, retention limits, and deletion controls.
- Use short-lived signed stream grants, account-scoped authorization, immediate revocation, rate limits, and audit logs. A visitor can pause sharing or revoke the owner-view grant, and the feed must stop promptly.
- The owner may see limited operational metadata for all accounts (such as online/offline and world status), but private world imagery is shown only while the account's continuous owner-view permission is active.
- Ordinary visitors cannot access the monitor, other accounts' feeds, private HQ routes, or owner APIs.

### Build order and acceptance tests

1. Build the private HQ World Monitor wall with one tile per account.
2. Implement automatic feed connection and reconnection for opted-in accounts, with explicit offline and stale-feed states.
3. Add adaptive quality, per-feed health indicators, and resource caps.
4. Add visitor-facing opt-in, persistent sharing indicator, pause/disable control, and immediate revocation.
5. Test that feeds appear without owner clicks only after valid opt-in; revoked feeds stop; offline feeds are never shown as live; visitors cannot inspect other accounts; and unauthorized users cannot access the wall or streams.

Status: specified, not implemented or deployed. The 24/7 requirement means continuously available while an opted-in account is online and its device/world session is running; it does not mean streaming from a powered-off or disconnected device.


## Community participation, business-use consent, and access tiers

GhostCorpNet uses a clear participation agreement and a granular consent center. **Entering or playing in the public VR world is not consent to use someone's device, data, creations, activity, or computing resources for GhostCorp business operations.** Public play grants only the permissions required to deliver the public experience.

### Participation tiers

- **Visitor (default):** access to designated public worlds, social areas, and free starter activities. No node workload, business-data use, private-device access, or owner screen feed.
- **Member:** registered account, saved avatar/progress, personal world, and eligible community features. Registration does not grant business-use or compute permissions.
- **Business Participant (optional agreement):** may opt into specifically listed, bounded business participation such as approved creator marketplace listings, voluntary testing, or explicitly described contribution programs. Each activity states what is collected or used, purpose, duration, audience, rewards, and withdrawal method.
- **Node Operator (separate opt-in):** installs and runs a signed GhostCorp node on a PC or supported standalone VR device. The installer explains resource use, network traffic, data processed, workload types, operating schedule, safety limits, update/uninstall behavior, and compensation or benefits before activation. No node code runs merely because someone visits or plays.
- **Trusted Creator / Partner (additional review):** receives only the specific publishing, collaboration, or business permissions granted to that account. It does not imply access to private HQ systems or other users' private data.

### Consent center: separate choices, not one blanket checkbox

Present a readable checklist with each item off by default and independently selectable. Explain that declining optional items does not block ordinary public play.

1. Account and essential service data needed to sign in and save progress.
2. Basic gameplay telemetry for reliability and abuse prevention, with retention disclosed.
3. Optional product analytics and feature-improvement research.
4. Use of submitted feedback for product improvement.
5. Voluntary participation in named business testing or research programs.
6. Permission to display a creator's submitted public content in the marketplace.
7. Permission to use a submitted creation in specifically named promotions or marketing.
8. Optional owner viewing of the participant's GhostCorp world, with continuous-feed indicator and immediate pause/revoke control.
9. Optional sharing of screen pixels from the GhostCorp world only; never desktop, other apps, camera, microphone, keystrokes, or private messages.
10. Optional node installation and compute contribution on a PC or supported VR device, with separate workload and resource-limit settings.
11. Optional use of contributed compute for named, approved business workloads, described before each program begins.
12. Optional participation in surveys, events, or reward programs.
13. Optional personalized offers and marketing messages.
14. Optional public profile visibility and discoverability.
15. Optional creator marketplace participation and the relevant seller terms.

For every consent item, record the policy version, account, exact scope, timestamp, and withdrawal state. Keep an audit trail without collecting unnecessary personal information. Do not bundle unrelated purposes, preselect optional choices, disguise opt-outs, or make withdrawal harder than enrollment. Ask again when a material purpose or scope changes.

### Exchange: meaningful benefits for voluntary participation

- Offer clearly stated benefits such as expanded world-building tools, additional public-world areas, creator tools, member events, marketplace fee discounts, and lower prices on eligible cosmetics or upgrades.
- Tie each benefit to the exact optional program that funds or justifies it. Do not require node installation or business-data sharing for ordinary membership.
- Publish the discount amount, eligible items, duration, limits, and expiry before enrollment. No vague promise of “cheaper prices.”
- Node operators may receive additional credits, discounts, or other disclosed rewards based on verified contribution, subject to abuse controls and program terms. Do not promise cash or guaranteed earnings unless a funded, legally reviewed payout program exists.
- Benefits already earned should not be arbitrarily confiscated when a participant withdraws; explain which future program benefits stop and when.
- No pay-to-win advantage, forced subscription, hidden auto-renewal, or requirement to buy credits to use earned rewards.

### Node safety and isolation

- Nodes run only after an explicit install and activation flow, with a visible running indicator, pause/stop control, resource caps, signed updates, and a clean uninstall path.
- The operator chooses allowed workload categories and limits for CPU, GPU, memory, bandwidth, storage, and active hours. Default to conservative limits and idle-only operation where supported.
- Never use a participant's machine as an undisclosed proxy, exit node, traffic relay, cryptocurrency miner, credential store, or access path into their local network.
- Isolate workloads; prohibit access to personal files, browser sessions, credentials, cameras, microphones, and unrelated device data.
- Provide a public workload registry describing what node tasks do. Use opt-in per workload category; stop workloads immediately when permission is withdrawn.
- The VR client itself must not silently install or run a node. On Quest, support only capabilities allowed by the platform and device APIs; do not promise PC-style background compute where the headset cannot provide it.

### Access boundaries

- Expanded membership benefits apply to public-world features only. No tier grants access to private owner HQ, financial ledgers, customer/prospect records, admin controls, private agents, secrets, or other participants' private worlds.
- Owner World Monitor tiles and live feeds are available only under the separate, explicit owner-view consent above. Playing, account registration, business participation, or node operation does not imply screen-view consent.
- The participant can review and revoke each optional permission from account settings. Revocation blocks future use and stops active streams/workloads promptly; data already lawfully processed is handled under the published retention and deletion policy.

Status: product and consent requirements documented; consent UI, node installer/runtime, rewards engine, and enforcement are not yet implemented or deployed.


## World Monitor visibility rule: owner-only screens

The World Monitor is a private owner tool. **Only the verified GhostCorp owner can see the visitor screen tiles and live world feeds.** Visitors must never see the monitor wall, its tiles, another participant's feed, or a list of who is being watched. One participant must not be able to view another participant's screen through public-world UI, profiles, social features, creator tools, APIs, or network endpoints.

- The monitor wall exists only inside the owner's private VR headquarters and is not rendered, linked, or discoverable in public worlds.
- Each visitor sees only their own sharing controls and a clear indicator when their world feed is being shared with the owner.
- Owner-only visibility does not remove the visitor's right to control sharing: continuous owner-view remains a separately explained opt-in, with pause and revoke controls.
- Enforce this boundary on the server and stream authorization layer, not merely by hiding interface elements. Test cross-account access attempts, guessed stream IDs, replayed grants, and public API access.
- Other visitors may see public content intentionally published by a creator, but that is distinct from private screen feeds and private world sessions.

Status: visibility requirement documented; enforcement remains pending implementation and security testing.

## Public AI-agent showcase and zombie survival world (2026-11-30)

### Public AI-agent showcase
- Add a public-facing observation area where visitors can watch approved GhostCorp AI agents perform visible work: building, crafting, testing, trading simulations, maintaining public-world services, and completing public quests.
- Show each agent's role, current approved task, status, and recent public activity. Label simulated demonstrations as simulations; never fake real business execution or claim an agent is working when it is not.
- Keep private business operations, owner controls, customer/prospect records, financial data, credentials, internal prompts, private messages, and restricted agent memory out of public view. Publish only deliberately approved activity summaries and sanitized demonstrations.
- Visitors may interact with designated demo agents through a permission-limited interface. They cannot issue commands to production agents, change business settings, access private tools, or spend company funds.

### Original zombie-apocalypse free-roam zone
- Build a separate, large explorable survival-horror map with an original setting, factions, infected enemy designs, story, sound, environments, and characters. Use broad genre inspiration only; do not copy The Last of Us characters, names, likenesses, maps, dialogue, music, or protected assets.
- Support solo and multiplayer free roam, exploration, scavenging, crafting, safe zones, missions, dynamic encounters, extraction/return points, and cooperative play. Keep this zone separate from the private business headquarters.
- Use detailed 3D characters with full-body rigs, facial animation, locomotion, combat animation, clothing layers, equipment attachment points, and readable silhouettes. Design a third-person camera and controls as a first-class mode, with optional first-person/VR presentation where comfortable and supported.
- Interpret the requested '4D characters' as characters with additional immersive behavior: reactive animation, contextual voice/dialogue where enabled, persistent state, environmental reactions, and spatial audio/haptics where the device supports them. Do not claim literal fourth-dimensional graphics or hardware effects.
- Build for Quest 3 performance with level-of-detail meshes, occlusion culling, baked lighting where appropriate, scalable effects, pooled enemies, bounded AI simulation, and quality presets. Desktop/mobile browsers may use a reduced presentation; do not assume every platform can run the same fidelity.

### Capture, turn-in, and in-game economy
- Players can capture or contain original infected NPCs through skill-based gameplay, using clearly signposted tools and risk. Captures are game events, not real-world actions.
- A player may turn in a valid capture at designated in-world outposts for earned game tokens/coins. Cooperative players may assist with capture; rewards and attribution must be clear, server-validated, and protected against duplicate claims, bots, and exploits.
- Earned tokens and purchased currency must be distinct ledger entries. Show balances, transaction history, exact prices, and whether currency is earned or purchased. Never award paid currency based only on client-side claims.
- Let players use tokens/coins for game-only character unlocks, buffs, outfits/clothing, cosmetic skins, weapons, weapon modifications, healing items, crafting materials, and other clearly described upgrades.
- Keep a viable free progression path. Avoid pay-to-win dominance, paid random loot, misleading scarcity, hidden fees, and forced purchases. Clearly disclose item effects, duration, limits, and whether items are cosmetic or gameplay-affecting.
- If real-money purchases are enabled, use the existing verified server-side checkout and webhook flow only after confirming the actual provider integration. No payment provider, live checkout, or sale is considered active until end-to-end tests cover signature verification, duplicate webhooks, refunds, entitlement restoration, and charge failures.
- Items, buffs, weapons, health, and modifications exist only inside the game. They do not affect real-world devices, accounts, or systems.

### Safety, privacy, and separation
- Public visitors can see only the approved public AI-agent showcase. They cannot see the private owner World Monitor, visitor screen tiles, private agent workspaces, or business control room.
- Zombie-world player interactions, voice, profiles, and user-generated content require moderation, reporting, blocking, age-appropriate defaults, and abuse controls.
- No visitor device becomes a compute node just by playing the game. Node participation remains a separate installation and consent flow.
- Keep game economy services separate from business treasury and customer payment ledgers. Never let game tokens become withdrawable cash or transferable cryptocurrency unless a separately reviewed legal, fraud, tax, and payment design explicitly authorizes that feature.

### Delivery sequence and acceptance checks
1. Ship the public agent showcase with sanitized, truthful status data and permission-limited demo interactions.
2. Prototype one small survival map, one original infected type, one capture loop, one turn-in outpost, and one earnable token.
3. Add third-person character controller, animation rig, multiplayer synchronization, and anti-duplication server validation.
4. Expand map regions, enemy behaviors, crafting, equipment, clothing, buffs, weapons, modifications, and health systems.
5. Add optional purchases only after the existing payment integration is identified and fully tested; retain free progression.
6. Run Quest 3 profiling and multiplayer, privacy, moderation, economy-integrity, and abuse tests before calling the experience production-ready.

Status: requirements documented; these features are not yet implemented or deployed. The next implementation pass must inspect the existing game code and payment integration before choosing the smallest safe code change.
## Survival-world AI crews, visible collection, recruitment, and progression

### Visible AI collection crews
- The survival world includes autonomous in-game AI worker crews that visibly patrol, track, capture/contain infected NPCs, transport captures to outposts, and return with verified rewards. The owner can observe these activities in the game world and in a dedicated, truthful activity feed.
- Each crew member has a visible identity, role, current objective, location/zone, health or condition, inventory capacity, and task state. Show actual simulated/game events; never display fabricated collection totals or claim a worker is active when its simulation is paused.
- Players can assign safe in-game tasks, accompany crews, rescue them, or inspect completed runs. Public players cannot use these game workers to access private GhostCorp business systems.
- AI workers are game entities operating only inside the survival simulation. Any separate business-infrastructure agents remain in the governed backend with independent identities, permissions, audit logs, and owner-only controls.

### Recruiting teammates and crew management
- Players can discover and recruit eligible AI companions through missions, rescue events, outposts, reputation, or earned in-game currency.
- Build a squad system with configurable roles such as scout, tracker, medic, defender, engineer, and capture specialist. Each role has distinct useful abilities and limitations.
- Support squad size limits, companion commands, follow/hold/guard/assist behaviors, equipment slots, team synergy, morale/trust, injuries or cooldowns, and safe return/recovery loops.
- Allow multiplayer players to form teams and invite other players. Clearly distinguish human teammates from AI companions.
- Recruitment and team changes are server-validated, saved to player progression, and protected from duplicate rewards and inventory exploits.

### Leveling and progression
- AI companions and player characters earn experience from completed missions, captures, rescues, exploration, crafting, and team support. Award XP only from validated events.
- Use level unlocks, skill trees, role specializations, equipment tiers, cosmetic customization, and meaningful trade-offs. Keep progression understandable and avoid endless stat inflation.
- Companions can learn approved tactics from gameplay outcomes within bounded behavior profiles; they do not self-modify production code, permissions, or business infrastructure.
- Persist player, squad, companion, inventory, mission, and progression state in the backend so progress survives headset/browser shutdown and device changes.

### Thousands of game AI entities without thousands of heavy models on the headset
- Ship a curated, versioned library of original infected archetypes, companion profiles, animation sets, navigation behaviors, and encounter templates as game content.
- Support large populations through shared lightweight behavior models, deterministic state machines/utility AI, pooled entities, spawn/despawn streaming, and server-side simulation for distant/off-screen populations.
- Use heavier AI inference selectively for nearby or story-critical characters, with strict compute budgets and fallback behaviors. Do not attempt to load thousands of full language models into Quest 3 memory.
- Keep the world populated through scalable simulation and persistent population state. A displayed count must distinguish installed archetypes, simulated population, currently active entities, and currently rendered entities.

### Quality bar and acceptance tests
- Target a polished commercial survival-horror experience: large connected regions, strong environmental storytelling, responsive third-person controls, believable enemy navigation, high-quality animation/audio, readable combat feedback, accessible settings, and reliable multiplayer.
- Use original art/audio and properly licensed assets. Benchmark against genre expectations without copying another game's protected characters, maps, story, UI, or assets.
- Profile Quest 3 frame time, memory, thermal behavior, draw calls, network traffic, and battery use. Use level-of-detail, occlusion culling, baked lighting, animation LOD, pooled effects, and scalable crowd density.
- Acceptance tests: AI crews complete a capture run visibly; capture totals reconcile with outpost inventory; recruited companions persist across sessions; XP and levels cannot be duplicated; squad commands work in solo and multiplayer; offline/stale worker states are explicit; public game AI cannot call private business tools; performance remains within agreed Quest 3 budgets.

Status: requirements documented; AI crew simulation, recruitment, leveling, population streaming, and commercial-quality game implementation remain unbuilt/unverified.

## Desktop and standard gamepad controls

The VR headquarters supports the following browser input paths:

- **Keyboard:** WASD / arrow keys move, Shift sprints, Space jumps, Q/E snap-turn, Escape closes open panels.
- **Mouse:** click the world to interact; click the 3D canvas to request pointer lock, then move the mouse to look around. Browser pointer-lock permission is user initiated.
- **Standard Xbox / PlayStation gamepads:** connect a controller and press a button to expose it to the browser. Left stick moves, right stick looks, A / Cross jumps, B / Circle interacts with the center reticle, and Start / Options opens the map. Y / Triangle sprints.
- **Meta Quest:** Quest WebXR controllers retain their existing tracked-pointer interaction and stick locomotion.

The desktop gamepad adapter uses the browser Gamepad API standard mapping only. Controller layouts reported as non-standard are not guessed or remapped automatically. Controller detection, vibration, microphone support and browser availability vary by device. Xbox and PlayStation console-browser compatibility is not certified by desktop controller support; test each actual console and browser version before listing it as supported.

Status: standard desktop gamepad input has been added to the shared VR locomotion path and static smoke assertions. Physical Xbox/PlayStation controller testing, console-browser validation and per-device calibration remain required.

## Anatomical brain: Conversation Archive

The anatomical intelligence core now opens the Conversation Archive panel inside the existing VR headquarters. The same panel is also available from the desktop HUD via **MEMORY ARCHIVE**.

- Sign in through the configured owner OAuth gateway to list or open private conversations.
- Import an official ChatGPT data export by selecting its `conversations.json` file. The browser parser extracts text messages and preserves conversation IDs, titles, timestamps and speaker roles where present.
- Imports are sent to the owner-only `/api/vr/conversations` API and encrypted server-side. The UI does not save transcripts to localStorage.
- Search currently filters the imported conversation titles in the loaded page; full-text semantic search and cross-chat knowledge retrieval are not implemented yet.
- Non-text attachments and multimodal payloads are not imported by this first parser. Messages over 12,000 characters and conversations over 500 text messages are rejected rather than silently truncated.
- The archive API requires `GHOSTCORP_ARCHIVE_ENCRYPTION_KEY` and a deployed owner-session backend. If either is missing, the panel reports the unavailable state rather than faking archive contents.

Status: VR panel and ChatGPT `conversations.json` text importer are implemented in source with static smoke assertions. End-to-end production import requires deployed backend routing, configured OAuth, the archive encryption key, persistent storage and a real owner export test.