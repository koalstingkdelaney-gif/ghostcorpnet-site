# Social Media Accounts, Content Rights, and Monetization

## Goal

Build GhostCorp Media as a durable, multi-platform creator business. Jarvis should maintain an inventory of legitimate GhostCorp-owned or authorized creator accounts, identify every monetization product available to each account, track eligibility with dated evidence, and route approved content through a rights-aware publishing workflow.

This is a provider-neutral operating specification. It is not a claim that GhostCorp currently owns active social accounts, has been accepted into any creator program, or can publish or receive payouts.

## Ownership and AI operator model

- A social account must have a truthful owner: GhostCorp or the actual creator/business that authorized GhostCorp to operate it.
- An AI agent is recorded as an operator, never represented as a human account holder or fabricated legal person.
- Use platform-supported organization, brand, creator, or business account types and official OAuth/API flows where available.
- Create only accounts the provider permits. Do not mass-create accounts to evade limits, enforcement, age requirements, identity checks, or monetization rules.
- The registry lifecycle states are planned, prepared, pending_owner_action, active, restricted, and closed. A local record is not proof that an account exists; active must only be set after provider confirmation.
- Human/legal-entity verification, tax forms, contracts, payout destinations, and other provider-controlled gates remain with the authorized owner.

## Initial platform coverage

Treat this as an adapter roadmap, not a promise that every program is available to every account or region.

| Platform | Monetization products to monitor |
|---|---|
| YouTube | Partner Program ads, Shorts revenue sharing, Premium revenue, memberships, Super Chat, Super Stickers, Super Thanks, Shopping and eligible affiliate features |
| TikTok | Creator Rewards, LIVE Gifts, Video Gifts, subscriptions, Series, TikTok Shop/affiliate, and brand partnership tools |
| Instagram | Gifts, Subscriptions, Creator Marketplace/branded content, commerce and affiliate opportunities where available |
| Facebook | Content Monetization, Stars, Subscriptions, branded content and commerce |
| Twitch | Subscriptions, Bits, ads, sponsorships and affiliate/partner programs |
| Snapchat | Creator monetization and eligible Stories/Spotlight programs |
| X | Creator revenue sharing, subscriptions, sponsorships and affiliate opportunities |
| LinkedIn | Brand partnerships, services, newsletters and lead generation; record direct platform payouts only when an official program is confirmed |

Also track revenue not controlled by a social platform: affiliate networks, sponsorship contracts, licensing, merchandise, digital products, paid communities, ticketed events, consulting, editing services and direct customer sales.

## Monetization opportunity registry

Every program record must be scoped to a specific platform account and include:

- stable program ID and display name;
- revenue type (ads, rewards, fan funding, subscription, commerce, affiliate, sponsorship, licensing, services, or direct sales);
- status: unknown, not_available, not_eligible, eligible, applied, pending, approved, rejected, or suspended;
- official source URL and last-checked timestamp for any non-unknown eligibility claim;
- requirements, blockers, next action, and a short evidence note;
- application, approval, policy-review and payout states kept separately.

Do not hardcode follower or view thresholds as permanent truth. Requirements vary by product, country, account type, age, content category and policy version. Re-check official provider documentation and the account's own professional/creator dashboard before recommending an application. An external article is a discovery hint, not proof of eligibility.

## Content sourcing and rights gate

Permitted intake routes include original GhostCorp productions, creator-submitted material with documented permission, properly licensed footage, verified public-domain material, and platform-native sharing/embedding where the platform permits it.

For each asset, record:

- original source URL and rights holder;
- rights basis: owned, licensed, creator_permission, public_domain, or platform_native;
- evidence reference, permitted destinations, expiry/revocation terms, and reviewer;
- the original GhostCorp contribution (for example, substantive reporting, critique, analysis, narration, educational explanation or a new storyline);
- separate copyright clearance and platform monetization review outcomes.

**Fail closed:** no asset is publishable unless rights are explicitly cleared for the destination platform and the permission has not expired. A source being public or downloadable does not make it reusable. Permission to repost does not guarantee that a platform will monetize the result.

YouTube's reused-content and inauthentic-content rules apply separately from copyright permission. Meta's monetization guidance also emphasizes original value and meaningful enhancement of licensed footage. GhostCorp should therefore prioritize original reporting, commentary, analysis, interviews, creator collaborations and original entertainment rather than minimally edited reposts.

## Clip-job workflow now represented in the registry

The local registry now records a fail-closed clip lifecycle for authorized source media:

1. A job must target an existing registered account whose provider-confirmed status is `active`.
2. The source media must be supplied through a `media://` or `artifact://` reference. The registry does not scrape or download a public social-media URL.
3. The asset must have cleared, unexpired rights for the exact destination platform.
4. The rights record must document GhostCorp's original contribution; otherwise the job remains blocked for originality review.
5. The job remains `awaiting_owner_approval` until an owner approval reference and editorial review reference are recorded.
6. Rights and account status are rechecked before an export or publication record can advance.
7. A `published` state requires a provider post ID, public URL, and provider receipt reference from a trusted adapter.

This is a workflow and audit layer, not a video editor or publisher. It does not download, clip, upload, or post content. The SQLite layer validates state transitions and reference formats only; it cannot authenticate the owner, prove an editorial review occurred, or independently verify a provider receipt. The authenticated host must enforce owner/adapter permissions and verify provider responses before calling the approval/publication methods. A creator's public video is not automatically reusable, and rights clearance does not guarantee platform monetization eligibility. Platform reused-content/originality review remains a separate decision.

## Publishing and monetization workflow

1. Discover a trend or creator opportunity using public, permitted sources.
2. Save the source and provenance; do not bypass login walls, DRM, access controls or platform restrictions.
3. Obtain and verify rights for each intended destination.
4. Create a new editorial brief with a clear GhostCorp contribution and attribution requirements.
5. Produce the clip, captions, disclosures and platform-specific variants.
6. Run automated checks for rights status, music/voice/image permissions, privacy, defamation risk, sponsorship disclosure, platform format and policy restrictions.
7. Require the configured approval for external publication, paid promotion, outreach, or other high-impact actions.
8. Publish through official APIs or approved platform workflows; record provider post IDs and responses.
9. Reconcile qualified views, watch time, retention, clicks, conversions, refunds, fees and confirmed payouts.
10. Compare channel-level contribution margin and reinvest only within the approved budget.

## Account and credential security

The first implementation in integrations/agent_runtime/social_media.py is a local SQLite inventory and policy-support layer. It stores account owner/operator separation, account lifecycle, program eligibility observations, content-rights decisions and audit events.

- Credential fields accept vault references only (vault:// or secrets://), never raw tokens, passwords or API keys.
- Production adapters must use least-privilege OAuth scopes, token expiry/rotation and provider-approved redirect URIs.
- Do not log tokens, payout details, tax identifiers or identity documents.
- Keep public channel operations isolated from private GhostCorp business systems and owner financial data.
- The local registry is not an identity provider, account-registration client, OAuth implementation, payout processor or production database service.

## Current implementation status

### Implemented in this branch

- SQLite social account inventory with platform/handle uniqueness.
- Separate truthful owner entity and AI operator identity fields.
- Explicit account lifecycle states.
- Vault-reference-only credential metadata.
- Per-account monetization program records with sourced, timestamped eligibility states.
- Content-rights records with platform scopes, evidence references and expiry checks.
- Fail-closed can_publish check for missing, pending, rejected, expired or out-of-scope rights.
- Audit events and unit tests for the registry.

### Not implemented or verified

- No third-party social account has been created or connected by this module.
- No OAuth/API adapters, media downloading, clipping, publishing, channel analytics, monetization applications or platform payouts are live.
- No platform eligibility or revenue is assumed.
- No production deployment or hosted registry migration has been verified.

## Acceptance criteria for the next integration phase

- [ ] Authenticated owner can connect an account through a provider-supported OAuth flow.
- [ ] Account ownership and agent operator permissions are distinct and auditable.
- [ ] Account creation is disabled unless provider terms and account type explicitly permit the workflow.
- [ ] Program catalogue refreshes from official provider sources and records source/version/check time.
- [ ] Rights evidence is stored outside public Git and is revocable/expiring.
- [ ] Every publish action is checked against rights, platform policy, agent capability and approval requirements.
- [ ] Provider post IDs, moderation outcomes and monetization status are reconciled without guessing.
- [ ] Earnings are recorded only from provider-confirmed statements/webhooks and reconciled to the existing ledger.
- [ ] Existing $0 pre-revenue paid-API limit, owner approvals, audit trail and kill switch remain enforced.
- [ ] End-to-end tests run in provider sandbox/test modes before any production publishing or payout action.

## Official policy references

- YouTube channel monetization policies: https://support.google.com/youtube/answer/1311392
- YouTube Partner Program eligibility: https://support.google.com/youtube/answer/72851
- Meta monetization eligibility and policies: https://business.facebook.com/business/learn/lessons/understand-monetization-eligibility-status
- Meta for Creators: https://creators.facebook.com/
- Instagram for Creators: https://creators.instagram.com/
- TikTok Creator Center: https://www.tiktok.com/creator-center
- Snapchat Creator Hub: https://creators.snap.com/
