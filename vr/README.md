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

## GhostCorp City — Genesis (first connected-universe district)

The existing WebXR scene now includes an additive Genesis arrival district beyond the original headquarters campus.

- A circular arrival plaza with layered illuminated rings, a central animated core, four landmark towers, and perimeter lighting.
- Controller-trigger and desktop-click portals to Genesis, The Grid, Marketplace, and The Frontier.
- The existing Game District, Dream Realm, Brand District, Fleet Deck, Innovation Lab, and private Command Center remain part of the same world directory.
- Walking bounds extend to include the new district; the existing snap-turn, teleport, and Quest controller interaction model is retained.
- The Command Center remains owner-locked. Public city portals do not grant private HQ access.

This is a first navigable district inside the existing Three.js world, not a complete persistent multiplayer metaverse. The new district is local scene geometry; live world persistence, multiplayer, vehicle simulation, and backend-backed commerce remain separate work.

## World directory and access contract

- `world-manifest.js` defines the versioned destination directory and its public, preview, and owner-only access classifications.
- VR navigation consults the manifest and fails closed for unknown destinations and owner-only destinations until a verified owner session is available.
- The Command Center remains locked; a public portal or client-side manifest entry never grants access to private systems.
- This is a frontend navigation guard only. Production authorization must be enforced by the backend on every private API and data request; do not treat client JavaScript as a security boundary.
- The VR smoke check exercises public, preview, unknown, and private destination policy cases.

## Honestly still offline

- The live agent feed is offline: every bot is labelled STANDBY on the roster wall and in its dialog, with "live feed offline — roster shown, no activity faked". No live status, activity, sales, or revenue figures are shown anywhere in-world; verified lifetime business revenue is $0, so no number is displayed rather than a fake one.
- Payhip is deliberately NOT linked: both Payhip stores return 403 (trial wall).
- No private data exists in-world: no admin panel, no keys, no inbox, no internal ledgers, no personal information. The Command Center stays locked until the private backend and owner sign-in are deployed.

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