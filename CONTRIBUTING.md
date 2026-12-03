# Contributing to GhostCorp

Thank you for helping improve GhostCorp. Contributions should make the existing platform more reliable, useful, secure and verifiable.

## Before opening a change

1. Read [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md) and the relevant component README.
2. Check existing issues and pull requests before creating duplicate work.
3. Preserve the canonical website and VR application. Do not create a replacement project for an existing capability.
4. State the problem, expected behavior, security implications and acceptance tests.
5. Keep changes focused and reviewable.

## Required evidence

- Backend changes: add or update pytest coverage for success, validation, authorization and failure cases.
- VR changes: run `node scripts/check-vr-pages.mjs`; test keyboard/mouse fallback and document Quest-specific validation still required.
- API changes: update OpenAPI/Pydantic contracts and backend documentation.
- Data/security changes: include isolation, access-denial, redaction, replay/idempotency and recovery tests as applicable.
- Visual changes: include before/after screenshots or a short capture where possible, plus performance notes.
- Deployment claims: include the deployed URL, version/commit, health check and rollback procedure. A passing CI job is not deployment evidence.

## Pull request checklist

- [ ] Builds and relevant tests pass.
- [ ] No secrets, private keys, customer data or personal information are committed.
- [ ] No private owner data is exposed to public pages or visitor accounts.
- [ ] New dependencies and assets have compatible licenses.
- [ ] Accessibility and reduced-motion behavior are considered.
- [ ] Documentation and status labels are updated.
- [ ] Limitations and unverified behavior are stated honestly.

## Commit guidance

Use descriptive commit messages such as `feat: add owner world snapshots`, `fix: reject stale scene revisions`, `test: cover cross-tenant access denial`, or `docs: clarify Quest deployment gates`.

Do not commit generated credentials, local databases, build caches, private exports or unreviewed binaries.
