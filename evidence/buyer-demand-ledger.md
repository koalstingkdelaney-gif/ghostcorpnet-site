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
| AgentOps | $2.6M pre-seed (645 Ventures, Afore Capital) for agent session replay & cost tracking | [PR Newswire](https://www.prnewswire.com/news-releases/agency-ai-raises-2-6m-in-pre-seed-to-revolutionize-ai-agent-development-302233294.html), Aug 2024 |
| Langfuse | $4M seed (Lightspeed, La Famiglia; YC W23) for open-source LLM observability | [Panshi profile](https://panshi.io/tools/compare/langfuse-vs-mlflow-tracing-genai.html), 2024 |
| Respan | $5M (Gradient, YC) for proactive agent observability | [Dealroom](https://app.dealroom.co/news/feed/respan-raises-5m-to-bring-proactive-agent-observability-to-enterprises), 2025 |
| CrewAI | $15M+ early-stage funding; launched CrewAI Enterprise for multi-agent VPC management | [Harmonic Hot 25](https://harmonic.ai/hot-25-startups/q1-2025), Dec 2024 |

## 2. Public pricing: proven willingness to pay

| Tool | Price points | Source |
|------|----------|--------|
| LangSmith | Developer $0; Plus $39/seat/mo; Enterprise custom | https://www.langchain.com/pricing |
| CrewAI AMP | Free ~50 executions/mo; Pro $25–$99/mo; Enterprise custom | https://www.crewai.com/pricing |
| AgentOps | Free 5–10k traces; Starter $49/mo; Pro $199/mo; Enterprise from $2,000/mo | https://www.agentops.ai |
| LangWatch | Free 200k events/mo; Growth €29/seat/mo + usage | https://langwatch.ai/pricing |
| Langfuse | Free 50k units; Core $29/mo; Pro $199/mo; Enterprise $2,499/mo | https://langfuse.com/pricing |
| Arize Phoenix | OSS $0; Cloud Starter $199/mo; Enterprise custom | https://arize.com/pricing |
| Helicone | Hobby 10k req/mo; Pro $29–$79/mo; Team $799/mo | https://helicone.ai/pricing |
| Braintrust | Starter $0; Pro $249/mo platform fee | https://www.braintrust.dev/pricing |

## 3. Analyst forecasts

| Signal | Evidence | Source |
|--------|----------|--------|
| Enterprise adoption | 40% of enterprise apps embed task-specific AI agents by end-2026 (<5% in 2025) | Gartner forecast coverage, Sep 2026 |
| Agent software spend | $86.4B (2025) → $206.5B (2026) | Gartner estimate, 2026 |
| Direct enterprise agent spend | $14B (2025) → $38B (2026) | IDC forecast coverage, 2026 |
| Adoption now | 62% of enterprises experimenting with agents; 23% scaling in production | BudEcosystem whitepaper, 2026 |

## 4. Venture studios as a funded buyer segment

| Signal | Evidence | Source |
|--------|----------|--------|
| Market size | 1,000+ active studios globally, doubled since 2018; fund targets $6.4M–$10M | LinkedIn studio research, 2026 |
| Tooling budgets | Median studio budget $1.36M–$2.49M/yr; 40–60% of year-1 engineering burn into shared platform stacks | Inniches research, 2026 |
| Multi-agent procurement | Studios procuring multi-agent execution stacks (e.g. €18,000/mo) | AI of the Coast, 2026 |

## 5. Practitioner pain (unmet need, in their words)

| Pain | Evidence | Source |
|------|----------|--------|
| Runaway agent costs | Infinite-loop agent burned $700+ in 72 hours; no budget controls or watchdog | r/IndieDev, 2026 |
| Missing audit trails | Practitioners ask why agent frameworks permit costs without audit trails or spend limits | r/AI_Agents, 2026 |
| Ungoverned production | Practitioners identify governance and kill switches as production blockers | r/AgentsOfAI, 2026 |
| Identity & permissions | Practitioners identify missing agent authority and tool-level approval gates | r/AI_Agents; Hacker News, 2026 |
| Debugging swarms | Practitioners report difficulty tracing and debugging multi-agent swarms | r/aiagents, 2026 |

## 6. Fresh demand refresh — December 23, 2026

**Evidence class:** secondary research and survey findings. These are demand/problem signals, not GhostCorp sales, conversion data, or proof that any competitor's asking price represents completed sales.

| Signal | Published finding | Commercial implication | Source |
|---|---|---|---|
| AI cost accountability | Gartner (Dec 2, 2026) says leaders need cost-per-outcome visibility; autonomous agents complicate attribution across model calls, tools and workflows. The article reports 77% lack automated controls to stop cost spikes. | Lead with a concrete cost-attribution and stop-control worksheet, not generic governance language. | https://www.gartner.com/en/articles/ai-finops-tools |
| Agent authorization | BCG (Sep 22, 2026) reports 35% of surveyed organizations already have agentic AI in production and 44% plan deployments; it recommends purpose- and conduct-bound authorization. | Make the permission matrix and approval-boundary template the first preview artifact. | https://www.bcg.com/publications/2026/authorization-gap-ai-agent-governance |
| Control and incident gap | EY (Dec 3, 2026) reports 99% of surveyed organizations had at least one agent issue or near miss requiring intervention/remediation; only 6% reported monitoring, detection and recovery across most or all agents. | Emphasize audit evidence, stop/revoke procedures and recovery checks. Do not imply the product prevents all incidents. | https://www.ey.com/en_gl/newsroom/2026/12/ey-survey-organizations-with-connected-ai-agent-controls-more-likely-to-report-greater-savings-and-to-reinvest-in-growth |
| Production-scale gap | McKinsey (Oct 28, 2026) reports 80% of surveyed procurement leaders plan to increase AI/technology investment, while only 2% report AI embedded at scale and 55% remain in pilot mode. | Focus copy on the transition from pilot to controlled production; avoid broad enterprise transformation claims. | https://www.mckinsey.com/capabilities/operations/our-insights/agentic-ai-in-strategic-sourcing-hype-or-hero |

### Updated commercial hypothesis (not a verified fact)

The strongest narrow buyer is an AI-native founder, small platform team, or consultancy moving an agent workflow from pilot to production and needing a practical permission, spend-limit, audit and incident-response starter kit. The fastest low-friction path remains the existing free MIT playbook preview leading to the existing $29 Studio Edition. Survey percentages and competitor list prices are not evidence of GhostCorp purchases.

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
