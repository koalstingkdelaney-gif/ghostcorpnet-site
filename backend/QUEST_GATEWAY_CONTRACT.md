# Quest world connection gateway contract

The Quest browser must never receive the backend bearer token. The static Pages
site cannot securely proxy private API requests by itself. Deploy the FastAPI
backend behind an authenticated same-origin HTTPS route before enabling private
world sync.

## Owner identity and session

- GitHub OAuth is restricted to the exact `GHOSTCORP_OWNER_GITHUB_LOGIN`.
- The OAuth callback also requires `GHOSTCORP_OWNER_EMAIL` to appear in the
  GitHub email response with `verified: true`.
- OAuth state is signed, short-lived, and bound to the browser's HttpOnly state
  cookie. Request only `read:user user:email`.
- Owner sessions are eight hours, HttpOnly, Secure, SameSite=Lax, and backed by
  revocable server-side session records.
- `POST /auth/logout` requires the exact configured Origin and the CSRF token
  returned by `GET /auth/me`; it revokes the server-side session.
- Missing OAuth configuration, database errors, invalid sessions, and revoked
  sessions fail closed.

## Required browser-facing routes

All private routes enforce owner authorization server-side on every request.

- `GET /auth/status`
  - Returns whether owner OAuth is fully configured. It does not reveal secrets.
- `GET /auth/github/start`
  - Starts the owner-only GitHub OAuth flow.
- `GET /auth/github/callback`
  - Verifies state, exact owner login, and verified owner email before issuing
    the session cookie.
- `GET /auth/me`
  - Returns authenticated status and a CSRF token for the active owner session.
- `POST /auth/logout`
  - Requires same-origin and CSRF validation, revokes the session, and clears
    cookies.
- `GET /api/vr/session`
  - Returns `{ "authenticated": true, "role": "owner" }` only for an active
    owner session.
- `GET /api/vr/world/snapshot`
  - Returns schema version 1, a bounded list of world/scene entities, count,
    and event cursor. It excludes customer, finance, task and other non-world
    records.
- `GET /api/vr/events?after=<sequence>&limit=<1..200>`
  - Returns bounded incremental events after the supplied sequence.

Reject unauthenticated requests with 401. Do not enable permissive CORS, public
read access to private world state, token forwarding, or client-supplied
authorization headers. Keep private data out of the offline browser cache and
browser storage.

## Client behavior

`vr/world-connection.js` checks OAuth configuration and owner session before
requesting any private world data. It validates the snapshot schema and entity
types before dispatching `ghostcorp:world-snapshot`, then polls bounded events
and dispatches `ghostcorp:world-event`. It retries after reconnect and exposes
sign-in/sign-out controls. Snapshots and event payloads remain in memory only;
they are never written to localStorage, sessionStorage, or the service-worker
cache.

The current renderer hydrates bounded world/scene objects from snapshots.
Event-driven scene mutations and conflict-safe write operations are separate
future work. No live gateway is implied by a code commit.

## Acceptance tests before calling Quest connected

1. Anonymous and revoked sessions receive 401 and reveal no world data.
2. OAuth rejects the wrong GitHub login and an unverified/mismatched owner email.
3. Logout rejects missing CSRF tokens and wrong Origins, then revokes the session.
4. Owner sessions receive only world/scene entities, never customer or finance rows.
5. The Quest client validates schema, reconnects after Wi-Fi loss, and resumes
   from its event cursor without persisting private snapshots.
6. No backend token appears in HTML, JavaScript, source maps, or network responses.
7. Restart the backend and prove world state and revocation records survive on
   persistent storage.
8. Verify the complete flow on the deployed HTTPS origin and physical Quest 3.
