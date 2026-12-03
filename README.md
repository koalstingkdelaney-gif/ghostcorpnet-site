# GhostCorp

**GhostCorp is a governed agent operating environment with a persistent 3D world, shared backend, and owner-controlled business systems.**

The canonical implementation lives in this repository. The website, WebXR headquarters, local AI lab, owner Action Center, and FastAPI shared core are parts of one product, not separate demo projects.

- Live website: https://ghostcorpnet.com/
- WebXR headquarters: https://ghostcorpnet.com/vr/
- Local AI lab: https://ghostcorpnet.com/vr/chat.html
- Owner Action Center: https://ghostcorpnet.com/vr/action-center.html
- Architecture contract: [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md)
- VR implementation notes: [vr/README.md](vr/README.md)
- Backend guide: [backend/README.md](backend/README.md)

## Product architecture

| Layer | Responsibility | Current evidence |
|---|---|---|
| Website | Product catalog, public business pages, entry to the world | Public pages are deployed |
| WebXR client | Three.js world, Quest input, portals, project board and local workbench | Source and VR smoke tests in this repository |
| Shared API | Authenticated tasks, world entities, agent state and append-only events | FastAPI implementation and backend tests |
| Jarvis orchestration | Task scheduling, agent coordination, policy enforcement and recovery | Architecture specified; production runtime integration remains in progress |
| Intelligence core | Large anatomical 3D brain with a neural-network overlay and real-feed-driven activity | Anatomical geometry merged to main; deployment and Quest rendering still require verification |
| Owner control plane | Private operations, approvals, audit and treasury controls | UI exists; live private backend routing and owner session must be deployed and verified |
| Agent memory and treasury vault | Scoped memory, credential references, wallet registry and double-entry ledgers | Architecture proposal under review; no live wallet custody is claimed |

## Run the shared backend locally

Requirements: Python 3.12+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
export GHOSTCORP_API_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
export GHOSTCORP_DB_PATH="./data/ghostcorp.db"
cd backend
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

- Health: http://127.0.0.1:8000/health
- OpenAPI: http://127.0.0.1:8000/api/docs

All `/api/v1` routes require a configured bearer token. The browser and Quest client must never receive this service token. Production requires a trusted same-origin owner session/gateway, HTTPS, server-side secrets, and durable storage.

## Tests and verification

Backend tests:

```bash
cd backend
pip install -r requirements.txt
PYTHONPATH=. pytest -q
```

VR static smoke checks:

```bash
node scripts/check-vr-pages.mjs
```

GitHub Actions runs the backend and VR checks on their configured path filters. A passing CI job verifies the checked-in code against those tests; it does **not** prove the production host is updated, the private backend is online, agents are executing, or a physical Quest headset is performing correctly.

## Security model

- Public visitors cannot enter owner business systems.
- Private APIs deny by default and verify authorization server-side.
- Browser code and VR assets contain no backend service token, OAuth secret, recovery phrase or private key.
- Agents receive narrowly scoped, revocable capabilities.
- Spending, payouts, account ownership changes, legal commitments and destructive actions require explicit owner-approved policy.
- Public metrics are not treated as verified agent heartbeats or reconciled financial results.
- Real-world provider identity checks and terms are respected; no account impersonation or verification bypass.

See [SECURITY.md](SECURITY.md) for vulnerability reporting.

## Commercial and repository asset strategy

The repositories are intended to become a durable, inspectable software asset. Value is built through:

1. A coherent product with one canonical codebase and documented architecture.
2. Reproducible setup and deployment instructions.
3. Automated tests, release artifacts and versioned changes.
4. Clear licenses, contribution rules, security policy and software provenance.
5. Working public demonstrations tied to the actual implementation.
6. Measured product performance, reliability, customer adoption, revenue and retention.
7. A clean separation between implemented, partially implemented, planned and deployed capabilities.

A repository's stars, commits, file count or AI-generated feature volume do not establish a monetary valuation. No dollar value is claimed here. Commercial value must be supported by code quality, defensible IP and licenses, verified operation, users, customer contracts, revenue, costs and maintainability.

## Development principles

- Extend the existing architecture; do not create duplicate websites or replacement VR apps.
- Make small, reviewable changes with tests and evidence.
- Preserve owner-only security boundaries.
- Prefer free/open-source components and local inference where technically suitable; do not silently fall back to paid services.
- Keep the Quest performance budget explicit and validate on real hardware before making performance claims.
- Record deployment evidence separately from source-code and CI evidence.

## License

The source in this repository is licensed under the MIT License. See [LICENSE](LICENSE). Third-party assets, fonts, models, dependencies and datasets retain their own licenses; the repository license does not override them.
