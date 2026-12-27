# GhostCorp Owner Operations app update pipeline

**Status:** implemented on branch `feat/owner-action-center-auto-updates`; draft PR #67; not deployed until merged to `main`.

## Source of truth

The existing owner dashboard remains `vr/action-center.html`. Its installable app manifest is `vr/owner-app.webmanifest`; it shares the PWA service worker in `vr/sw.js`. Treat the `vr/` directory as the authoritative source folder for the hosted VR and Owner Operations web apps.

Do not edit generated `_site/` output. GitHub Pages creates that directory during deployment.

## Update lifecycle

1. A reviewed change is committed to the `ghostcorpnet-site/vr/` source folder.
2. A merge to `main` starts `.github/workflows/deploy-pages.yml`.
3. The build writes a public `vr/owner-app-version.json` containing only the Git commit SHA, branch, deployment time, and source-folder identifier.
4. The build injects that commit SHA into the deployed `vr/sw.js` cache version. This causes installed browsers to install a fresh service worker and app-shell cache for each deployment.
5. The Owner Action Center checks the version marker every 60 seconds and checks the service worker on focus and every five minutes.
6. If no form contains unsaved edits, the app reloads onto the new deployment automatically. If a form is dirty, it waits and offers a reload control rather than discarding the user's work.
7. On the next launch, an installed app checks the service worker and receives the current app shell.

## Data and security boundaries

- The version marker is public deployment metadata, not a secret or a deployment credential.
- Service-worker logic bypasses API and auth paths and never caches the owner app version marker.
- Authenticated business data continues to come from the private API. It is not packaged into the static app or offline cache.
- OAuth/session cookies and CSRF tokens are not stored in the app version marker.
- Static site deployment updates frontend code only. It does not deploy the FastAPI backend or make private APIs live.

## Verification

The PR VR workflow runs `scripts/check-vr-pages.mjs` and `scripts/check-owner-app-updates.mjs`. The owner-app update checks and existing VR page smoke checks passed in GitHub Actions for PR #67. A local shell simulation also verified the Pages build's version JSON and service-worker cache-version injection.

The separate repository-integrity workflow failed because its existing manifest check could not find `.ghostcorp/repository.json` in the checkout. That check is unrelated to the owner-app files changed here and must be repaired independently.

## Future changes

To add a dashboard feature, update `vr/action-center.html` and any directly related files in `vr/`, add or update smoke tests, and open a PR. After the PR is reviewed and merged, the Pages workflow deploys the new version; installed Owner Operations apps detect and apply it. Do not inject arbitrary remote JavaScript or accept code updates from a public endpoint.
