# Funding research — synthesis

**Who reads this:** the maintainer, deciding whether to look for funding for the Scene suite, how, and in what order. **It owns:** the merged answer of six forks, and the decisions left open. **It does not own:** the evidence. Each point cites the fork section that holds it and its sources. Not legal or tax advice.

## How this was researched

All on **2026-12-18**, branch `chore_funding_research`, under [`_brief.md`](_brief.md) and [`_review_brief.md`](_review_brief.md). Every fork failed its one review and was then revised; each answers it in `## Review response`. No revised fork was reviewed again, and this synthesis was not reviewed. `05 → §4` means fork 05, section 4. Rankings are Inference.

| Fork | Review (Must Fix) |
|---|---|
| [`01`](01-agent-and-devtool-stories.md) Agent and developer-tool stories | [FAIL](reviews/01-agent-and-devtool-stories.md) (5) |
| [`02`](02-infrastructure-and-regional-stories.md) Infrastructure and regional stories | [FAIL](reviews/02-infrastructure-and-regional-stories.md) (3) |
| [`03`](03-investor-requirements.md) What investors require | [FAIL](reviews/03-investor-requirements.md) (3) |
| [`04`](04-non-dilutive-funding.md) Grants and other non-equity money | [FAIL](reviews/04-non-dilutive-funding.md) (4) |
| [`05`](05-readiness-and-plan.md) Readiness and plan | [FAIL](reviews/05-readiness-and-plan.md) (6) |
| [`06`](06-complement-demand.md) What to add: demand near the suite | [FAIL](reviews/06-complement-demand.md) (6) |

**Limits.** Web search ran out twice in fork 06, so client case studies for setup work were not searched. The company cases are mostly ones that raised, so they show what winners looked like, not the chances. Sales notes are kept outside this repository.

## 1. The answer

1. **The suite is not fundable today, and funding may not be worth pursuing.** A solo founder in Romania with no company may apply to several funders. Nothing public would win one yet (`03 → §9`).
2. **What is missing is one outside user or buyer.** With no promotion so far, demand is untested, not refuted (`05 → §2.3`).
3. **Sell paid setup work first.** It is the cheapest test and the only route that can pay within months. The need is fairly well shown; that anyone pays is not (`06 → §5`).
4. **Outside money cannot be planned on.** Grants are slow or undated, and accelerators are unlikely (`05 → §5.3`).
5. **Team features, automation nodes and library launches wait** until someone outside asks or pays (`05 → §4`).

## 2. How the others got their money

First rounds rarely had revenue. Something stood in for it (`01 → §4.3`; `02 → §6`):

| What carried the first money | Examples |
|---|---|
| **Public adoption** | n8n, Pydantic, OpenHands, LlamaIndex, E2B |
| **Someone who knew the founder** | Lovable, Langfuse's seed, CrewAI, JumpCloud |
| **An accelerator application** | dotCloud (later Docker), Moss, Langfuse, Graphify |
| **The team's record** | TensorZero, SuperPlane, Honeycomb |
| **Paying customers** | Tolgee |

- **Solo founders** shared high adoption, not an earlier company. Herdr and Graphify had none on record, and tens of thousands of stars within months. slicer.dev is a small exception.
- **Closest to this suite's position:** Tolgee (Brno). Investors ignored it for almost three years, until about 70 customers and €6,000 a month. The account is its investor's.
- **Having no company yet** was common and not the obstacle.

## 3. Do they all sell cloud compute?

No, though most host something (`01 → §4.2`; `02 → §5`).

| How they earn | Companies |
|---|---|
| **No compute margin** | Tolgee, SuperPlane (compute at cost), JumpCloud, Muck Rack, Mozilla, RebelDot, Sidekiq, Bruno |
| **Self-hosted and cloud plans, split unpublished** | n8n, OpenHands, Plane, CrewAI |
| **Partly compute** | Docker, Grafana Labs, Semaphore |
| **Hosted data or analysis** | Honeycomb, LangSmith, Langfuse, Logfire |
| **Compute or model use is the product** | E2B, Daytona, Qdrant, ElevenLabs, Lovable |

Muck Rack and RebelDot are not in the neighbourhood. Mozilla matters only as a funder, JumpCloud only for seat pricing. Semaphore was read as the CI/CD company.

## 4. The products, and what to lead with

| Candidate | For investors | For grants |
|---|---|---|
| **Studio with team features** | Best fit, but it needs live data, a team view and paying teams | Out: a product meant for sale |
| **GraphScene** | Weak without automation nodes and one narrow job | First to ask about today |
| **RagScene** | Second, low confidence: only the quickest to test | Likely within NLnet's scope, on conditions |
| **TraceScene** | Not investable as designed (a judgement) | Good topic for Spiral, once a prototype exists |

**One lead or two (F4).** Two: Studio for investors, one library for grants. Neither replaces customers or adoption. No solo founder was found who raised that way (`01 → §4.5`; `05 → §7`).

**What to add (F5, F6).** No product near the suite was found that has paying buyers a newcomer could reach. A review queue already ships in CodeRabbit, Linear and Unblocked. A record of agent-made changes has small sellers and no visible uptake. The full suite probably does not help a first sale, since each part is one more thing to adopt; it may help later ones (`06 → §4`, `§6`).

## 5. Where to apply

| Funder | Decision | Date |
|---|---|---|
| **Spiral**, $100,000 | **Ask first, about GraphScene:** does a planned paid Studio rule it out, and is agent-written code accepted? | No deadline |
| **Sentient** | **Ask,** low priority | Rolling |
| **Claude and Codex for Open Source** | **Apply;** credits only | Rolling |
| **NLnet** | **Skip January.** It bars AI-written code in funded work | 3 January, then probably 3 March 2027 |
| **Catalyst Fund** | **Skip:** nothing here serves research software | 31 December 2026 |
| **Y Combinator; Solo Founders Program** | **Skip unless a client has paid by then** | 15 February 2027; "Feb. 2027" |
| **Credo, then GapMinder** | **After two paying teams** | Rolling |

The maintainer's view that money comes from outside Romania mostly holds. GapMinder is the main exception (`03 → §7`; `04 → §6`). Full list: `05 → §6`.

## 6. What to do first

The order is the same at each level of effort (`05 → §5`):

1. Write the setup offer, show it on a public repository, and begin conversations.
2. Put a real price in front of teams that have the problem. Few replies mean the channel failed, not that the answer is no.
3. Send the two funder questions.
4. Build only what a paying client needs.

This research's own odds and thresholds are kept outside the repository.

## 7. Decisions left to the maintainer

1. **Which level of effort,** and the stop rule that goes with it (`05 → §5`, `§7`).
2. **Whether "the suite stays free" is reopened** for Studio's team features. Any equity route or paid Studio view reverses it; setup work does not.

## Verdict

Others were funded on adoption, a trusted relationship, an accelerator, a strong record or paying customers. The suite has none of these yet. Paying customers are the one that also earns if no investor comes, so test that first, with setup work rather than a new product. Confidence is high on quoted rules and dates, moderate on the order, and low on success.
