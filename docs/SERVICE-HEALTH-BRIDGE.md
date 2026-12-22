# GhostCorp Service Health Bridge

**State:** deployed and reachable as a Cloudflare Worker; website integration is proposed in the current pull request.

## Endpoint

`https://ghostcorp-service-health.ghostcorpnet.workers.dev/health`

The Worker performs bounded, parallel GET requests to the nine existing Render `/healthz` endpoints and returns service name, health state, HTTP status, aggregate count, and check timestamp. It allows browser reads only from `https://ghostcorpnet.com` and `https://www.ghostcorpnet.com`.

## Scope and limits

- Read-only health checks. No task submission, admin access, service restarts, credentials, private business data, or service configuration.
- The endpoint checks health when called. It does not keep Render services awake and does not run a permanent server process.
- Render free instances may sleep when idle; the first request may be delayed while an instance wakes.
- A successful HTTP health response proves the health route responded, not that every feature or downstream dependency works.
- The Worker runs on Cloudflare's workers.dev subdomain because ghostcorpnet.com is not currently an active Cloudflare zone in the connected account. It does not replace the existing GitHub Pages website.
- The shared FastAPI world backend under `backend/` is a separate service and is not included in this nine-service check. Its production deployment still requires durable storage and server-side secrets.

## Website behavior

The Quest VR HUD displays the latest aggregate service count and exposes per-service results in the badge tooltip. The check refreshes every 60 seconds while the VR page is open and stops when the page is left. Failure to reach the health bridge is labeled as unavailable, not as proof that Render is down.
