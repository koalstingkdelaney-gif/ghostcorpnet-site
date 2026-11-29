# GhostCorp Development Status — persistent log

Owner directive received 2026-11-29 ~16:35 EST (master handoff pasted in chat):
resume existing work, do not restart, conserve credits, build/test/repair/deploy
where authorized. This file is the resume point. No secrets live here.

## Verified state (checked live 2026-11-29 ~16:40 EST)

- PR #1 `feat/pino-inspired-agent-world-runtime` (ghostcorpnet-site): OPEN,
  head `083260b`, 29 commits ahead / 107 behind main. 15 files, all additive
  under `integrations/agent_runtime/`, `integrations/pinos_public_api/`,
  `docs/agent-world/`, `.github/workflows/agent-runtime-tests.yml`.
  No `vr/` files. Merge-tree produced a clean tree (no conflict lines).
  NOTE: the branch also already adds bounded persistent agent memory +
  goal tracking (Nov 26 20:52–20:55 commits) — the handoff's "memory
  unfinished" line is stale.
- PR #1 tests + merge HELD: the branch content tripped a runtime
  execution-risk check during inspection. Do NOT run, test, or merge the
  branch until the owner says go ahead in plain words. This hold is
  safety, not a code verdict.
- VR business world build RUNNING (subagent, started 2026-11-29 ~16:27 EST):
  tying all 11 brands, store, services, affiliates, articles into
  ghostcorpnet.com/vr/, with honest bot quarters/roster. No fabricated
  live data. Live verification + marker check still owed on completion.
- Site main is at sync commit `b51f193a` (site-sync from kestrelattice).
  `~/workspace/ghostcorpnet` is NOT a git clone of the Ghostcorp backend
  repo — the backend repo has no local clone here yet. Do not assume one.
- Homepage regression (Nov 29) restored + live-verified earlier today
  (65,718B, md5 8f1205d0). Site sync exclusions protect vr/ + direct-track
  paths.

## Blockers (owner-only taps, one at a time)

- Cloudflare sign-in: needed to finish the `kestrelattice-approvals`
  worker 404 diagnosis/fix and deploy admin Google sign-in. Worker host
  on record: `kestrelattice-approvals.koalstin-g-k-delaney.workers.dev`.
  Do not redesign auth before this tap.
- Native Quest packaging: needs owner-held Meta developer setup + signing
  key. Hosted WebXR path stays the available route.
- Headset test: only the owner can test on the Quest 3. Browser checks
  are not a headset verdict.

## Hard rules (standing, from the owner)

- $0 spend. No paid services, no subscriptions, no payments without his
  explicit go-ahead. Free tiers only, within their terms.
- Public/private separation: no business records, finances, agent control,
  admin functions, or customer data reachable from public pages.
- Never fabricate live data: bot presence, sales, revenue. Verified
  revenue is $0 — show that honestly or show nothing.
- Never claim deployed/verified without a live check. A commit is not a
  deployment. Status words: implemented / partial / tested / deployed /
  verified operational / blocked.
- Credits: 61% of free weekly limit used, additional tokens 0, reset
  Dec 6 11:28 AM EST (checked 2026-11-29 ~16:25 EST). Batch work, no
  redundant runs, no parallel agents editing the same file.

## Next (in order)

1. VR business world lands + live-verified (running now).
2. Graphics upgrade (HQ / spaceship / city) — only AFTER the business
   world lands, to avoid two agents editing vr/index.html at once.
3. PR #1 test + merge — only after the owner clears the safety hold.
4. Sign-in repair — after the Cloudflare tap.
5. Cloud backend / Action Center / persistent runtime — after 1–4,
   free-tier only, no new infrastructure without his say-so.

## Log

- 2026-11-29 ~16:35 EST: master handoff received; Phase 1 inspection
  started. PR #1 verified OPEN (see above). DEV_STATUS.md created.
