# GhostCorp VR visual quality and Meta Quest release plan

Status: requirements and delivery plan. This document does not claim the current WebXR build is photorealistic, native, store-approved, or certified.

## Current implementation checkpoint — 2026-11-29

- Implemented: a single precomputed studio-style reflection environment is now assigned to the existing Three.js scene. It improves the material response of metal, glass, and polished surfaces without adding per-frame lighting work.
- Implemented: removed the duplicate legacy private-presence poller from the Quest scene; the owner-authenticated world bridge remains the single synchronization path.
- Implemented: added a provenance-first atrium asset manifest with CC0 model/HDRI candidates and a smoke-test policy that rejects runtime hotlinking and unverified imports.
- Automated verification: the VR smoke workflow passed on commit `96c56310bcfcf9a72043c5c41b99dff88053be76`. The asset-manifest additions are newer and their workflow result must be checked separately.
- Not yet implemented: imported authored GLB hero assets, final HDRI, baked lighting, physical Quest visual/performance capture, and the completed atrium vertical slice.


## Product target

GhostCorp is a persistent, navigable business virtual world, not a static 3D landing page and not a conventional game. The visual target is a premium cinematic science-fiction environment: believable scale, authored architecture, coherent material response, intentional composition, atmospheric depth, natural motion, and readable spatial interfaces.

The existing `/vr/` experience remains the browser-accessible preview and operational companion. Preserve it; do not replace the working site. Build toward a separately packaged native Quest application for a formal Meta Horizon Store submission.

## Visual production standard

### 1. Replace procedural-only hero assets with authored 3D content

- Create a consistent GhostCorp art direction and reference board for the headquarters, spacecraft, city, laboratories, and Dream Realm.
- Use authored, optimized glTF/GLB assets for hero architecture, furniture, machinery, vehicles, signage, doors, and character silhouettes.
- Use modular environment kits for repeatable walls, floors, ceilings, corridors, windows, trim, doors, and department identity.
- Use physically based materials with correctly authored base color, normal, roughness, and metallic maps. Use baked lighting or light probes where appropriate.
- Add real scale cues: doors, desks, stairs, elevators, railings, seats, equipment, and readable human-height references.
- Avoid relying on emissive cyan outlines, primitive geometry, fog, or HUD overlays as substitutes for detailed assets.
- Track source, license, attribution requirements, triangle budgets, texture sizes, and ownership for every imported asset. No unlicensed marketplace or scraped content.

### 2. Cinematic rendering without sacrificing Quest performance

- Establish separate quality profiles for Quest standalone, desktop preview, and any future PC VR build.
- Use foveation and dynamic resolution only where supported and validated; never silently reduce clarity below an agreed threshold.
- Prefer baked global illumination, light probes, reflection probes, selective real-time shadows, occlusion culling, LODs, instancing, and texture atlases.
- Keep transparency, overlapping particles, dynamic lights, post-processing, and expensive shader effects under measured budgets.
- Add performance telemetry for frame time, CPU/GPU time where available, memory, draw calls, triangles, texture memory, loading time, and thermal degradation.
- Test sustained sessions on the actual target headset. A desktop preview or static code check is not a Quest performance test.

### 3. World scale and believable interaction

- Connect the headquarters, spacecraft decks, and city through continuous, legible travel routes, elevators, transit gates, and world transitions.
- Make every important object affordance clear: hover/highlight, focus, interaction feedback, sound/haptics where supported, and a visible result.
- Support controller-first interaction, robust hand tracking where implemented, seated/standing/room-scale comfort, teleport and smooth locomotion options, snap turning, recentering, and pause/focus handling.
- Give doors, lifts, consoles, screens, workstations, and department portals actual actions and clear unavailable/error states.
- Use spatial audio, environmental ambience, machinery animation, moving vehicles, and purposeful NPC/agent activity. Do not claim simulated agents are live business workers.

### 4. Jarvis and private business systems

- Keep the existing owner-authenticated backend as the source of truth for private operations.
- Keep private agent data, customer information, business records, credentials, and financial controls inaccessible to public visitors.
- Public social areas must be isolated from owner-only command, treasury, and business areas.
- VR interactions call scoped backend actions; validate authorization and inputs server-side and record consequential actions in an audit trail.
- Show explicit offline, reconnecting, permission-denied, and backend-unavailable states. Never fabricate live agent presence or successful actions.

## Two delivery tracks

### Track A — Keep the current WebXR experience useful

1. Preserve `/vr/`, existing navigation, Quest Browser support, and the owner-only world bridge.
2. Add a documented asset pipeline and load optimized GLB environment modules progressively.
3. Replace the central atrium first with a fully authored vertical-slice environment; do not attempt to build the whole city at once.
4. Add loading progress, asset fallbacks, low-memory handling, and a Quest-safe quality selector.
5. Keep the Action Center and private world data behind the existing owner session.

### Track B — Native Meta Quest application

1. Create a separate native Quest build target while retaining the website and WebXR experience.
2. Evaluate Unity with the current Meta XR SDK as the primary platform-aligned path; document engine/version decisions before implementation.
3. Implement platform-appropriate input, lifecycle/focus handling, entitlement checks where required, permissions, privacy disclosures, and app signing.
4. Build signed 64-bit Android packages with supported SDK/engine versions and validate on physical Quest hardware.
5. Run the applicable Meta Virtual Reality Checks (VRCs), including refresh-rate/frame-rate requirements, launch responsiveness, tracking, input, pause/focus behavior, privacy/security, assets, and content.
6. Complete the Data Use Checkup and developer organization/account requirements where applicable.
7. Upload through Meta's Developer Dashboard, use a private release channel for controlled testing, then submit for Meta review.
8. Only describe the app as approved/listed after Meta has actually approved it.

A browser-based WebXR page is not, by itself, a Meta Horizon Store-certified native Quest app. Store distribution requires a compliant packaged build and Meta's review and approval. A successful GitHub workflow does not equal Meta certification.

## First vertical slice: Headquarters Atrium

The first quality milestone is one finished, walkable atrium—not dozens of unfinished rooms.

Acceptance criteria:
- Authored hero architecture and detailed modular interior assets; no dominant primitive/block-art appearance.
- Coherent PBR material set with consistent scale and believable glass, metal, stone, and illuminated surfaces.
- Designed day/night or ambient-lighting mood, baked indirect light, controlled reflections, and selective shadows.
- High-quality department portal, central holographic operations table, visible elevator/transit connection, and clear signage.
- Natural locomotion and interaction feedback on Quest 3 controllers; hand tracking only if accurately implemented and tested.
- Progressive loading and graceful fallback on network loss.
- Sustained target refresh rate on physical Quest 3 during a representative session, with no critical thermal/memory failures.
- Owner-only business controls verified inaccessible to unauthenticated visitors.
- Before/after headset captures from the actual running build; never use concept renders as proof of implemented quality.

## Release gates and reporting

Every milestone must report:
- Changed files and commit.
- Asset source and license records.
- Automated test results and workflow links.
- Actual Quest 3 test date, runtime, frame-time evidence, and observed defects.
- Deployment or package artifact status.
- Meta VRC items passed, failed, not yet tested, or not applicable.
- Explicit state: planned, implemented, tested, deployed, submitted, or Meta-approved.

No milestone is complete merely because a concept image, code commit, desktop screenshot, or CI pass exists.
