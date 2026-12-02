# Quest world connection gateway contract

GhostCorp has two separate browser data paths. Keep them separate:

1. The public business-feed renderer in `vr/index.html` reads aggregate, intentionally public metrics and recent activity from the Worker `/live-data` endpoint, with `/vr/live-data.json` as a static fallback. These records are publisher-supplied public activity, not proof of autonomous agent heartbeats, private agent state, customer records, or reconciled revenue.
2. The private owner-world bridge in `vr/world-connection.js` reads only owner-authorized world/scene records and events from the same-origin FastAPI gateway. It must never fall back to the public feed or expose private data to guest visitors.

## Browser-facing routes

The owner gateway is implemented in `backend/app/vr_auth.py` and mounted by `backend/app/main.py`. It is not considered deployed until the hosting layer routes these paths over HTTPS to that backend and the required OAuth/session secrets and persistent database are configured.

- GET `/auth/status`
  - Public configuration check. Returns `{ "configured": true|false, "provider": "github" }`.
  - Does not reveal secrets or owner data.
- GET `/auth/me`
  - Returns only whether the current same-origin session is the configured owner.
- GET `/auth/github/start` and GET `/auth/github/callback`
  - GitHub OAuth flow. The backend validates OAuth state and the returned GitHub login against the configured owner login.
- POST `/auth/logout`
  - Clears the HttpOnly owner session cookie.
- GET `/api/vr/session`
  - Requires the owner session and returns `{ "authenticated": true, "role": "owner" }`.
- GET `/api/vr/world/snapshot`
  - Requires the owner session. Returns schema version 1, world/scene entities, count, and event cursor:
    `{ "schema_version": 1, "entities": [...], "count": 0, "event_cursor": 0 }`.
  - The backend intentionally excludes customer, finance, task payload, and unrelated agent records from this snapshot.
- GET `/api/vr/events?after=<sequence>`
  - Requires the owner session. Returns owner-visible event records after the supplied sequence.

Every private route must enforce owner authorization server-side. The Quest browser never receives the backend bearer token. Use only same-origin HttpOnly, Secure, SameSite cookies. Do not enable permissive CORS or accept client-supplied authorization headers. Add CSRF protection before introducing any state-changing browser route.

## Client behavior

- The public feed is rendered by the existing inline page integration. It remains independent of owner sign-in.
- `vr/world-connection.js` checks `/auth/status`, `/auth/me`, and `/api/vr/session`; it displays a sign-in link only when the gateway is configured and the owner is not signed in.
- After owner authorization, it validates the versioned `entities` snapshot schema and the `items` event schema, dispatches `ghostcorp:world-snapshot` and `ghostcorp:world-event`, and resumes event polling from the in-memory event cursor.
- Poll interval is five seconds. Network loss, invalid responses, expired sessions, or missing gateway routes clear the private scene and display a locked/offline state.
- Private data is never written to localStorage, sessionStorage, IndexedDB, or the service-worker cache. The service worker must continue bypassing `/api/` and `/auth/`.
- The scene renderer consumes the initial world/scene snapshot. Incremental events are dispatched for subsequent renderer integration; do not claim event-driven scene mutation until that consumer is implemented.

## Acceptance tests before calling Quest private sync connected

1. Anonymous requests receive 401/403 from every private endpoint and reveal no world data.
2. Owner session receives only world/scene records and the owner event stream.
3. The Quest client shows sign-in only when OAuth is configured and clears private scene data on logout, expiry, invalid schema, or gateway loss.
4. The Quest client reconnects after Wi-Fi loss and resumes from its in-memory event cursor.
5. A newer server revision wins; stale writes are rejected with 409.
6. No backend token or private snapshot appears in HTML, JavaScript, source maps, local browser storage, or service-worker caches.
7. Restart the backend and prove world state survives using persistent storage.

## Deployment status

The gateway source and automated backend authorization tests exist in this repository. Same-origin production routing, OAuth secret configuration, persistent hosting, and live Quest sign-in have not been verified. A source-code implementation is not a deployed private backend.
