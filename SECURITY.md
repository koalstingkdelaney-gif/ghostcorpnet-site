# Security Policy

GhostCorpNet includes a public website, WebXR client, shared backend, and repository-managed integrations. Security reports are welcome for all of these components.

## Reporting a vulnerability

Do not publish credentials, private customer information, recovery phrases, private keys, session cookies, database exports, or exploit payloads in a public issue.

Use GitHub's private vulnerability reporting feature when it is enabled for this repository, or use the private contact route published at https://ghostcorpnet.com/support.html.

Include the affected route/file/commit, realistic impact and prerequisites, safe reproduction steps using only systems you own or are explicitly authorized to test, and suggested mitigation if known.

Do not test against visitors, third-party infrastructure, payment systems, or accounts without explicit authorization.

## Secret handling

- Never commit API keys, OAuth secrets, signing keys, seed phrases, session cookies, database files, or production data.
- Revoke and rotate any secret exposed in a commit, even if the commit is later removed.
- Store deployment credentials only in server-side secret managers.
- Public wallet addresses are not private keys and do not provide transaction anonymity.

## Agent and VR safety boundaries

- Public visitors must not reach owner operations, vault, treasury, agent workspaces, or customer data.
- Hidden client-side controls are not authorization. Enforce permissions on the server for every protected request.
- Agent tools must be least-privilege, revocable, rate-limited, audited, and default-deny.
- Public aggregate metrics must never be represented as private live agent presence or reconciled revenue.
- Do not use another person's compute, device, account, or network without explicit permission.
- External provider identity checks, contractual terms, and consent requirements must not be bypassed.

## Coordinated disclosure

We aim to acknowledge actionable reports and coordinate a fix and disclosure timeline with the reporter. Do not disclose vulnerabilities publicly before a coordinated fix unless required by law.
