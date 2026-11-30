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
