# GhostCorp Revenue-First Execution Plan

Status: proposed operating plan based on the current public storefront and repository code review.
Last reviewed: 2026-12-18.

## Executive finding

GhostCorp is not starting from zero. The current public storefront already lists:
- Self-serve digital products with Gumroad checkout and instant delivery.
- A free playbook sample and free Agent Bounds Checklist.
- Paid governance products and bundles.
- AI Break-Test offers from $49 through $999, plus a stated $249/month continuous offer.
- Local-business AI agency packages advertised at fixed prices.

The immediate constraint is therefore not simply "make more products." It is proving which existing offers convert, making fulfillment dependable, and establishing a repeatable customer-acquisition channel. Do not expand the catalog indiscriminately until sales and conversion data show what customers want.

## Revenue truth rules

1. A product page, Gumroad link, checkout click, or draft is not revenue.
2. Count revenue only from provider-verified paid events. Reconcile refunds, chargebacks, currency, and provider settlement before treating funds as available.
3. Do not claim recurring revenue from a one-time listing. Confirm subscription configuration in the provider dashboard.
4. Do not promise 24/7 operation, guaranteed security, certification, or delivery times that have not been operationally validated.
5. Never test a chatbot or agent without the customer's ownership or explicit written authorization.
6. No paid ads, paid APIs, hosting upgrades, or partner payouts before an owner-approved budget and cash-flow check.
7. Preserve the current Gumroad checkout and delivery path until an alternative is verified end-to-end.

## Initial offer ladder

These are existing offers to validate, not newly invented listings.

| Buyer stage | Existing offer | Publicly listed price | Purpose |
|---|---|---:|---|
| Awareness | Free Agent Bounds Checklist / free playbook sample | $0 | Useful entry point |
| Self-serve | The Playbook — Studio Edition | $29 | Governance starter purchase |
| Self-serve bundle | Complete ghostcorpnet Library | $79 | Higher-value digital bundle |
| Service entry | AI Break-Test Starter | $49 | First paid done-for-you test |
| Service expansion | AI Break-Test Full | $149 | More depth plus re-test |
| Higher-value | AI Break-Test Fleet | $399 | Multi-agent organization |
| Enterprise | AI Break-Test Enterprise | $999 | Larger authorized engagement |
| Recurring candidate | AI Break-Test Continuous | $249/month advertised | Only count as recurring after provider subscription status is verified |
| Local business | AI Agency packages | $199–$499 advertised | Productized implementation; validate scope and delivery capacity |

Public listings can change. Confirm live checkout price, product availability, provider terms, delivery files, and subscription status before running campaigns.

## First revenue sprint

### P0 — prove the current purchase path
- Open every featured checkout link and verify the correct product, amount, currency, delivery file, license, and refund/support policy.
- Verify the free download links work.
- Make a synthetic purchase/test-mode checklist where the provider supports it; never create a real charge to test without explicit approval.
- Verify Gumroad Ping configuration and reconcile a provider-verified sale event against the backend ledger.
- Record the actual number of verified sales and refunds. If unavailable, report "unknown", not zero.

### P0 — focus on one buyer and one service
Initial recommended buyer: a small company or agency already operating a customer-facing AI chatbot.
Initial service: AI Break-Test Starter with a clear upgrade to Full or Fleet when justified.
- Publish a sample report using fictional data and label it clearly.
- Collect authorization and test scope before any assessment begins.
- Set a capacity-aware delivery window and manual review gate.
- Create an outreach list from legitimate public business contact sources; owner reviews every message before sending.
- Start with a small, measured batch. Track qualified replies and paid conversions, not raw messages.

### P1 — improve conversion using evidence
- Add a three-offer path: free diagnostic, best-fit self-serve offer, paid implementation.
- Preserve the complete catalog, but avoid presenting hundreds of similar choices as the primary purchase journey.
- Track product view, free download, detail view, outbound checkout click, qualified service inquiry, and provider-verified purchase separately.
- Compare offer performance only after enough traffic exists; avoid false certainty from small samples.

### P1 — create durable acquisition channels
- Build partner/referral relationships with AI implementation agencies, independent consultants, and relevant creators.
- Disclose commissions, attribute referrals, and reverse pending commissions for refunds/disputes.
- Publish practical case studies only with customer permission and verifiable evidence.
- Build a free, local-first agent-governance diagnostic. Inputs remain in the browser by default; do not collect secrets or customer prompts.
- Explore paid implementation and team licensing only after customer demand is observed.

## Integration architecture

- Website: catalog, offer education, diagnostic, service intake, and owner-reviewed acquisition.
- Backend: consent-aware lead intake, scoped prospect records, service workflow, job budgets, audit events, and verified sale ledger.
- Gumroad: checkout and digital delivery remain the merchant-of-record path unless a reviewed migration is approved.
- Analytics: existing GA4 property, with owner self-exclusion preserved. Analytics click events never substitute for payment confirmation.
- Jarvis: can research, qualify, draft, summarize, and recommend. It cannot send outreach, commit spend, test third-party systems, or issue payouts without the relevant authorization.
- Spectre/VR: business control plane remains private. Public-world discovery can route visitors to public offers but cannot expose customer or treasury data.
- Finance: reconcile provider-verified sales, refunds, fees, currency, settlement, and available cash before reinvestment or owner distributions.

## New revenue experiments to evaluate

These are hypotheses, not claims of demand:
1. Local-first AI governance diagnostic with optional paid remediation.
2. White-label agent policy and audit pack for small AI agencies.
3. Paid monthly drift and regression testing for authorized customer bots.
4. Team licenses for governance kits, with clearly defined seat limits.
5. Fixed-scope website lead-capture and AI front-desk pilots for local businesses.
6. Partner referrals from MSPs, web agencies, AI consultants, and cybersecurity firms.
7. A self-hosted lightweight audit evidence collector with paid setup/support.
8. Industry-specific governance packs only where a buyer interview or paid pilot validates the niche.

## Weekly operating scorecard

Report:
- Verified paid orders and gross amount by currency.
- Refunds, disputes, provider fees, and net settled funds when available.
- Sales by SKU and offer.
- Storefront sessions, product detail views, and outbound checkout clicks.
- Qualified inquiries, proposals, accepted proposals, and delivered services.
- Lead source, reply rate, and paid conversion.
- Fulfillment time, rework, support burden, and customer satisfaction.
- Provider and deployment blockers.

Every metric must include its source and time window. Mark unavailable data as unavailable.

## Immediate implementation backlog

- Website issue #45: end-to-end visitor-to-paid funnel instrumentation.
- Website issue #46: measurable AI Break-Test acquisition and paid pilot.
- Website issue #47: curated three-offer storefront path.
- Website issue #48: bounded local-business AI front-desk pilot.
- Website issue #49: partner/referral channel with attribution and fraud controls.
- Website issue #50: local-first free governance diagnostic.
- Backend issue #11: Revenue Intelligence workflow and governed sales-agent process.
- Backend issue #16: agent-owned product shop and isolated treasury MVP.
- Backend issue #42: payment event idempotency and reconciliation ledger.

## Definition of success

The first meaningful milestone is not a new catalog count or another autonomous-agent diagram. It is:
1. A verified customer purchase.
2. A correctly delivered product or service.
3. Reconciled provider payment evidence.
4. A documented customer outcome.
5. A repeatable, consent-respecting way to find the next qualified buyer.

Until those are evidenced, GhostCorp should describe the revenue system as in progress.
