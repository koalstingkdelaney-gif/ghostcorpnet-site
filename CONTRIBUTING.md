# Contributing to GhostCorpNet

Contributions should improve one integrated product, not create competing implementations of an existing feature.

## Before opening a change

1. Read [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md) and the relevant component README or roadmap.
2. Inspect current `main` and open pull requests to avoid duplicating or overwriting newer work.
3. Choose a narrowly scoped change with an observable user benefit.
4. Confirm dependency, asset, and content licenses. Preserve attribution and provenance.
5. Never add secrets, private data, user credentials, customer exports, or generated production databases.

## Engineering requirements

- Preserve existing architecture unless a documented security or deployment boundary justifies a new service.
- Prefer typed API contracts, validation, idempotency, explicit failure states, and server-side authorization.
- Do not label simulated or cached metrics as live agent activity, verified money, or provider-confirmed outcomes.
- Keep paid API spend disabled unless an explicit policy authorizes it.
- Test that public visitors cannot access owner-only records or operations.
- Keep changes reviewable. Avoid giant generated dumps, unrelated refactors, and unnecessary dependencies.

## Tests

Run the relevant suite and record the exact command and result.

Backend:

```bash
cd backend
pip install -r requirements.txt
PYTHONPATH=. pytest -q
```

VR changes must pass the GitHub Actions VR smoke checks. A static check does not prove production deployment or physical Quest 3 behavior.

## Pull request checklist

- [ ] Explains the user problem and the change.
- [ ] Includes tests for expected and failure/permission cases.
- [ ] Updates docs and status labels.
- [ ] Reviews secrets, permissions, privacy, and third-party access.
- [ ] Includes source/license attribution for new assets.
- [ ] Does not claim deployment, live agent execution, or revenue without evidence.
- [ ] Includes a rollback or disable path for risky changes.
