# Security Policy

GhostCorp handles software that may eventually interact with private business records, AI agents, external services and financial workflows. Security reports are welcome.

## Reporting a vulnerability

Please do not publish exploit details, credentials, customer data or private business information in a public issue.

Use GitHub's private vulnerability reporting for this repository when available. If private reporting is unavailable, contact the repository owner through the support address listed on https://ghostcorpnet.com/support.html and include **Security report** in the subject.

Include:
- A concise description and affected component/version.
- Reproduction steps using a test account or synthetic data.
- Potential impact and required privileges.
- A suggested mitigation, if known.

Do not test against systems you do not own or have explicit permission to assess. Avoid denial-of-service, data destruction, persistence, exfiltration and social engineering.

## Security expectations

- Private APIs must authenticate and authorize every request server-side.
- Owner and visitor identities must be separated by tenant and capability scope.
- Secrets and signing keys must not enter Git, browser storage, model prompts or logs.
- Public feeds must contain only explicitly approved aggregate data.
- Agent tools must be scoped, revocable, rate-limited and auditable.
- Financial actions must use idempotent events, reconciliation and explicit approval policies.
- Backups must be encrypted and restore-tested.

## Status and disclosure

A source-code fix or passing CI job is not proof that a production system is secure. Deployment configuration, identity-provider settings, data stores, third-party integrations and live behavior must be reviewed separately.
