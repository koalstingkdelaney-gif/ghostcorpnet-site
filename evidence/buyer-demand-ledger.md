# Buyer-Demand Evidence Ledger

**Product category:** Governed Agent Mesh Platform (multi-agent orchestration, human approval gates, identity & authorization controls, spend limits, audit trails)
**Buyer segments:** Venture studios, AI-native founders, accelerators, enterprise innovation teams
**Compiled:** September 29, 2026 · 25 verified public sources (2 items explicitly marked not-verified and excluded from claims)

> Full research narrative: [docs/research_buyer_demand.md](../docs/research_buyer_demand.md)

## 1. Capital allocation & valuation (demand proxy)

| Signal | Evidence | Source |
|--------|----------|--------|
| LangChain / LangSmith | $125M Series B at $1.25B valuation (after $25M Sequoia Series A), driven by enterprise LangSmith adoption | [JobRight profile](https://jobright.ai/jobs/info/68d20a38a54edb3bf3e18eb9), Oct 2025 |
| Arize AI | $70M Series C (total $131M+), AI observability & agent monitoring | [AI Pulse vendor profile](https://aipulse.nayaone.com/landscape/ai-risk-governance?subcat=grc-extension), Feb 2025 |
| AgentOps | $2.6M pre-seed (645 Ventures, Afore Capital) for agent session replay & cost tracking | [PR Newswire](https://www.prnewswire.com/news-releases/agency-ai-raises-2-6m-in-pre-seed-funding-to-revolutionize-ai-agent-development-302233294.html), Aug 2024 |
| Langfuse | $4M seed (Lightspeed, La Famiglia; YC W23) for open-source LLM observability | [Panshi profile](https://panshi.io/tools/compare/langfuse-vs-mlflow-tracing-genai.html), 2024 |
| Respan | $5M (Gradient, YC) for proactive agent observability | [Dealroom](https://app.dealroom.co/news/feed/respan-raises-5m-to-bring-proactive-observability-to-ai-agents), 2025 |
| CrewAI | $15M+ early-stage funding; launched CrewAI Enterprise for multi-agent VPC management | [Harmonic Hot 25](https://harmonic.ai/hot-25-startups/q1-2025), Dec 2024 |

## 2. Public pricing: proven willingness to pay

| Tool | Price points | Source |
|------|--------------|--------|
| LangSmith | Developer $0; Plus **$39/seat/mo**; Enterprise custom | [langchain.com/pricing](https://www.langchain.com/pricing) |
| CrewAI AMP | Free ~50 executions/mo; Pro **$25–$99/mo**; Enterprise custom | [crewai.com/pricing](https://www.crewai.com/pricing) |
| AgentOps | Free 5–10k traces; Starter **$49/mo**; Pro **$199/mo**; Enterprise from **$2,000/mo** | [agentops.ai](https://www.agentops.ai) |
| LangWatch | Free 200k events/mo; Growth **€29/seat/mo** + usage | [langwatch.ai/pricing](https://www.langwatch.ai/pricing) |
| Langfuse | Free 50k units; Core $29/mo; Pro $199/mo; Enterprise **$2,499/mo** | [budgetforge.dev](https://www.budgetforge.dev/tools/langfuse-pricing-2026) |
| Arize Phoenix | OSS $0; Cloud Starter **$199/mo**; Enterprise custom | [arize.com/pricing](https://www.arize.com/pricing) |
| Helicone | Hobby 10k req/mo; Pro $29–$79/mo; Team **$799/mo** | [helicone.ai/pricing](https://www.helicone.ai/pricing) |
| Braintrust | Starter $0; Pro **$249/mo** platform fee | [braintrust.dev/pricing](https://www.braintrust.dev/pricing) |

## 3. Analyst forecasts

| Signal | Evidence | Source |
|--------|----------|--------|
| Enterprise adoption | **40%** of enterprise apps embed task-specific AI agents by end-2026 (<5% in 2025) | [Gartner forecast coverage](https://www.linkedin.com/pulse/40-2026-gartners-ai-agent-forecast-what-means-bhr9c) |
| Agent software spend | **$86.4B (2025) → $206.5B (2026)** | [Gartner estimate](https://medium.com/@olikhatib/the-next-era-of-saas-the-enterprise-execution-fabric-97d3c8b7f123) |
| Direct enterprise agent spend | **$14B (2025) → $38B (2026)** | [IDC forecast](https://clawbot.ai/wiki/market/idc-ai-agent-expenditure-forecast.html) |
| Adoption now | **62%** of enterprises experimenting with agents; **23%** scaling in production | [BudEcosystem whitepaper](https://www.budecosystem.com/transforming-to-an-ai-native-enterprise.html) |

## 4. Venture studios as a funded buyer segment

| Signal | Evidence | Source |
|--------|----------|--------|
| Market size | 1,000+ active studios globally, doubled since 2018; fund targets $6.4M–$10M | [LinkedIn studio surge](https://www.linkedin.com/posts/jordandivecha_the-same-model-is-suddenly-winning-across-activity-7416977073480601600-o2sl) |
| Tooling budgets | Median studio budget $1.36M–$2.49M/yr; 40–60% of year-1 engineering burn into shared platform stacks | [Inniches research](https://inniches.com/startup-studios-research) |
| Multi-agent procurement | Studios procuring multi-agent execution stacks (e.g. €18,000/mo) | [AI of the Coast](https://aiofthecoast.dcxps.com/p/how-our-venture-studio-model-and) |

## 5. Practitioner pain (unmet need, in their words)

| Pain | Evidence | Source |
|------|----------|--------|
| Runaway agent costs | Infinite-loop agent burned **$700+ in 72 hours**; no budget controls or watchdog | [r/IndieDev](https://www.reddit.com/r/IndieDev/comments/1qv922m/trusting_my_ai_agent_cost_me_over_usd_700/) |
| Missing audit trails | "Why do agent frameworks let agents rack up costs without audit trails or spend limits?" | [r/AI_Agents](https://www.reddit.com/r/AI_Agents/comments/1rm6hj0/i_kept_asking_why_agent_frameworks_let_agents/) |
| Fear of ungoverned production | Orchestration manageable; governance/kill switches are what block production | [r/AgentsOfAI](https://www.reddit.com/r/AgentsOfAI/comments/1wdg3tu/practical_strategies_for_governing_multi_agent_ai/) |
| Identity & permissions crisis | "Who gave your AI agent authority?" — need PreToolUse/PostToolUse approval gates | [r/AI_Agents](https://www.reddit.com/r/AI_Agents/comments/1ujjd9t/who_gave_your_ai_agent_authority/); [HN 47064122](https://news.ycombinator.com/item?id=47064122) |
| Need for a safety mesh | Prompt engineering inadequate; systems need centralized safety mesh control plane | [HN 46683661](https://news.ycombinator.com/item?id=46683661) |
| Debugging swarms | Tracing/debugging multi-agent swarms "a nightmare" without dedicated tooling | [r/aiagents](https://www.reddit.com/r/aiagents/comments/1vzfwkc/debugging_multiagent_swarms_is_a_nightmare_i/) |

## Excluded as not verified

- Arahi funding/pricing details — no confirmable public press release.
- OpenAI Swarm enterprise pricing — Swarm is an open-source educational release with no commercial pricing.

## 6. Fresh demand refresh — December 23, 2026

**Evidence class:** secondary research and survey findings. These are demand/problem signals, not GhostCorp sales, conversion data, or proof that competitor asking prices represent completed sales.

| Signal | Published finding | Commercial implication | Source |
|---|---|---|---|
| AI cost accountability | Gartner (Dec 2, 2026) says leaders need cost-per-outcome visibility; autonomous agents complicate attribution across model calls, tools and workflows. | Lead with a concrete cost-attribution and stop-control worksheet, not generic governance language. | https://www.gartner.com/en/articles/ai-finops-tools |
| Agent authorization | BCG (Sep 22, 2026) reports 35% of surveyed organizations already have agentic AI in production and 44% plan deployments; it recommends purpose- and conduct-bound authorization. | Make the permission matrix and approval-boundary template the first preview artifact. | https://www.bcg.com/publications/2026/authorization-gap-ai-agent-governance |
| Control and incident gap | EY (Dec 3, 2026) reports 99% of surveyed organizations had at least one agent issue or near miss requiring intervention/remediation; only 6% reported monitoring, detection and recovery across most or all agents. | Emphasize audit evidence, stop/revoke procedures and recovery checks. Do not imply the product prevents all incidents. | https://www.ey.com/en_gl/newsroom/2026/12/ey-survey-organizations-with-connected-ai-agent-controls-more-likely-to-report-greater-savings-and-to-reinvest-in-growth |
| Production-scale gap | McKinsey (Oct 28, 2026) reports 80% of surveyed procurement leaders plan to increase AI/technology investment, while only 2% report AI embedded at scale and 55% remain in pilot mode. | Focus copy on the transition from pilot to controlled production; avoid broad enterprise transformation claims. | https://www.mckinsey.com/capabilities/operations/our-insights/agentic-ai-in-strategic-sourcing-hype-or-hero |

### Updated commercial hypothesis (not a verified fact)

The strongest narrow buyer is an AI-native founder, small platform team, or consultancy moving an agent workflow from pilot to production and needing a practical permission, spend-limit, audit and incident-response starter kit. The lowest-friction path remains the existing free MIT playbook preview leading to the existing $29 Studio Edition. Survey percentages and competitor list prices are not evidence of GhostCorp purchases.

### Offer test to run

1. Keep the existing $29 Studio Edition and Gumroad checkout unchanged during this test.
2. Put the first preview emphasis on four concrete artifacts: agent authority matrix, per-agent spend envelope, approval/denial audit row, and kill/recovery checklist.
3. Ask one measurable question in a qualified discovery conversation: “Which control is currently missing from your agent workflow: authority, spend cap, audit trail, or recovery?”
4. Track qualified conversations, checkout clicks, paid orders and refunds separately. Do not infer demand from page views, likes, survey percentages or competitor pricing.
5. Do not launch the website health/conversion audit offer until Platform proves the DNS-rebinding/egress gate.

### Scope and validation

- Existing customer-facing source remains `index.html`; no pricing, checkout, product claims, or live page was changed in this refresh.
- This is an append-only evidence update on a review branch. No external outreach or publication occurred.
- Next validation: Growth reviews the updated evidence and current site copy; Unified confirms this remains the selected first-revenue offer; Platform continues the independent security gate and worker-runtime work.


## 7. Buyer-validation protocol — December 24, 2026

**New external signal:** G2's 2026 AI Agents Insight Report says 86% of surveyed B2B software buyers purchased AI-agent software or services in the prior year, while 31% report spending at least six hours weekly overseeing agents and 45% say oversight/rework consumes more than a quarter of expected productivity gains. G2 also reports that 48% of buyers require security review before production. These are survey findings, not a GhostCorp conversion forecast or a claim that this exact product is already in demand. Source: https://www.g2.com/research/g2-2026-ai-agents-insight-report and https://www.prnewswire.com/news-releases/new-g2-research-ai-agents-have-moved-from-pilot-to-production-but-oversight-comes-at-a-cost-302908654.html

### Customer-facing promise and boundaries

The current public product page describes a self-serve 20-page PDF at $29, delivered through Gumroad, with six fill-in policy templates, plan-bound/audit-row JSON schemas, an eight-vendor matrix, and a 14-day rollout. The free MIT edition remains the no-signup entry point. This is a digital product, not custom implementation, certification, legal advice, security testing, or a guarantee that an agent system is safe. The public page states all sales final/no refunds; keep that statement consistent across checkout and support. Source: https://ghostcorpnet.com/products/the-playbook-studio-edition/ and https://ghostcorpnet.com/

### Small-sample discovery scorecard

Use this as a measurement contract for the next five qualified discovery conversations; do not label an uncontacted prospect as a conversation.

| Field | Recording rule |
|---|---|
| Qualification | Prospect has an agent workflow in pilot/production, owns or influences platform/engineering decisions, and can describe a concrete control gap. |
| Problem category | Record one primary choice: authority/permissions, spend attribution/cap, audit evidence, incident stop/recovery, or other (quote the problem without sensitive data). |
| Current workaround | Record the existing process/tool and the recurring time, risk, or rework it creates; mark unknown when not stated. |
| Product fit | Match only to an existing page/template/schema; do not imply consulting or a capability the PDF does not contain. |
| Price signal | Record exact stated reaction to the published $29 one-time price; distinguish willingness-to-pay from actual checkout. |
| Outcome | Qualified conversation, free sample download, product-page visit, checkout click, paid order, refund/dispute, or no outcome. Keep each event separate. |
| Provenance | Source URL, retrieval date, contact basis/channel, message/thread ID if contacted, suppression check, and next permitted action. |

### Decision rule and unit economics

1. Run five qualified conversations before changing the segment or headline. If fewer than five are available, report the sample size and do not draw a conclusion.
2. Count a repeated problem only when at least three of five qualified conversations independently identify the same primary control gap. This is a directional small-sample signal, not statistical proof.
3. Track free sample downloads, product-page sessions, checkout starts, paid orders, refunds/disputes, and net settled proceeds as separate events. Do not substitute downloads, clicks, or survey percentages for purchases.
4. Unit contribution per order = provider-settled amount minus marketplace/payment fees, refunds/chargebacks, and variable delivery/support cost. Populate only from provider records and measured time/cost; fee schedule assumptions must be labeled estimates until reconciled.
5. Do not change the existing $29 price or checkout in this experiment. Competitor prices are context only, not sales evidence.

### Operational gate

The website health/conversion audit remains unavailable for customer launch until Platform independently verifies connection-time DNS/IP pinning or equivalent enforced egress, regression tests, and the fail-closed behavior. Do not ask prospects to submit arbitrary URLs meanwhile.
