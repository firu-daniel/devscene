# Funding research — Investor requirements

**Who reads this:** the maintainer, deciding whether an equity route is worth preparing for, and for which product; and the author of `05-readiness-and-plan.md`. **It owns:** what accelerators, angels and early funds state as requirements, what their recent deals show, what each candidate would need before a first conversation, and a test of the single pitch in ruling F4. **It does not own:** company funding stories (forks 01, 02), money that takes no equity (fork 04), or the plan and odds (fork 05). Nothing here is legal or tax advice; **Lawyer** marks points that need one.

## How this was researched

**Date and route.** 2026-12-18, web search plus direct page downloads. Programme rules and deadlines were read on the funder's own live page that day, unless marked. Rulings F1–F4 of [`_brief.md`](_brief.md) arrived during the work. After review, dated star counts were read from archived GitHub pages.

**Kinds of statement.** **Documented** (the linked page was opened and says it), **Inference** (this fork's conclusion), **Unverified** (secondary only, self-reported, or seen only in a search excerpt). Traction in funding news is a company claim, so treat it as self-reported even where the page is Documented. What a funder **states**, what its **deals show** and **general advice** are kept apart.

**Not found, or not readable:**
- Carta's data pages refuse automated access (HTTP 403), so its one figure here is from a search excerpt.
- No fund page was found with a policy on largely agent-written code.
- No funder publishes how many founders it took from Romania, or how many solo founders apply.
- No founder was found saying "we tried to raise for an open-source agent tool and were refused". The nearest failure is a shutdown (§3.3).
- No criteria or cheque size on OSS Capital's site.

---

## 1. The answer in brief

| Question | Answer |
|---|---|
| Solo founder accepted? | Yes, in writing, at YC, speedrun, Techstars, Solo Founders Program and Entrepreneurs First. About 11% of one recent YC batch was solo (§2.1) |
| Company needed? | Not to apply, at YC, speedrun, EWOR and EF. To receive money, yes: YC needs a US, Canadian, Cayman or Singapore parent; EWOR takes any country (§2.2) |
| Cost? | 2.5–10% at once, and a further share later through an uncapped instrument (§2.3) |
| Traction? | Several funders state they need none. The deals found mostly had users, or founders with a strong record (§3) |
| A suite? | Not as several products. One product on top of open-source parts is fundable, if it or a part already has users (§5) |
| Today? | **Eligible for several, competitive for none**: no users, and no founder record or referral on file (Inference, §9) |

---

## 2. What funders state as requirements

### 2.1 Solo founders

**Stated (Documented):**
- **YC:** "We regularly accept solo founders", with the advice that one-person startups "are tough" ([FAQ](https://www.ycombinator.com/faq)).
- **a16z speedrun:** solo founders may apply, but "we generally prefer teams with multiple founders" ([FAQ](https://speedrun.a16z.com/faq)).
- **Techstars:** yes, if the founder shows "how others, such as early employees, contractors or advisors, will help drive results" ([FAQ](https://www.techstars.com/faq)).
- **Solo Founders Program (SFP), San Francisco:** solo founders only ([programme](https://solofounders.com/program)).
- **Entrepreneurs First (EF):** takes individuals, in order to pair them with a co-founder ([FAQ](https://www.joinef.com/faqs/)).

**Shown:**
- YC Winter 2026: 22 solo founders among 199 companies, 11%, by a third party's count ([Extruct](https://www.extruct.ai/research/ycw26/), secondary).
- YC said in September 2026 that nearly one in five companies it works with is solo, with no batch or denominator ([RuntimeWire](https://runtimewire.com/article/yc-solo-founders-startups-bits-atoms-2026), secondary; Unverified).

**Inference.** Being solo is a handicap, not a bar. These shares describe who was accepted, not the chance of being accepted.

### 2.2 Company form and place

| Funder | What it invests in | When it is needed | Visa for the in-person part |
|---|---|---|---|
| YC | US, Canada, Cayman or Singapore corporations; others must "flip" under a new parent ([deal](https://www.ycombinator.com/deal)) | After acceptance ([FAQ](https://www.ycombinator.com/faq)) | "We'll help you get visas" once accepted |
| speedrun | Helps set one up ([FAQ](https://speedrun.a16z.com/faq)) | After an offer | Advises planning for one; connects founders to immigration counsel once accepted |
| Techstars | US corporations "or foreign equivalents"; a "non-approved country" means a reorganisation ([terms](https://www.techstars.com/newsroom/investment-terms)). Romania's status is not stated | Before the money | Teams must be able to be legally present ([FAQ](https://www.techstars.com/faq)) |
| EF London | Half its money needs a Delaware C-corp and the move to San Francisco ([FAQ](https://www.joinef.com/faqs/london/)) | After the first 12 weeks | One may be needed for London. EF does not provide it, but can support an application |
| SFP | Not stated ([programme](https://solofounders.com/program)) | Not stated | Cannot sponsor; works with founders on visa types, and says not to let this stop an application |
| EWOR | Any country; Delaware, UK, German or Swiss forms are called easier for later rounds ([FAQ](https://www.ewor.com/faq)) | Within 18 months, or 30 days after it exercises its option | Virtual-first |
| TechAngels | Startups from Romania and the region, and Romanian founders incorporated abroad ([FAQ](https://www.techangels.ro/founders/faq/)) | Not stated | Not applicable |

Which US or UK visa would fit a Romanian citizen was not researched. **Lawyer.**

**What Romanian residence changes.**
- **Instrument.** In Romania SAFEs are "not often encountered" and their accounting "might prove unfeasible"; convertible loans and equity are widely used ([DLA Piper Dinu note](https://www.europeanesil.eu/wp-content/uploads/2026/08/Simple-Agreement-for-Future-Equity-Key-Legal-Considerations-for-Romania.pdf), law as of 2026-08-17). **Lawyer.**
- **EU Inc.** The proposed EU-wide company form does not exist yet. The Council took its position on 2026-10-23, Parliament had none, and the end-2026 target will be missed ([Morgan Lewis, December 2026](https://www.morganlewis.com/pubs/2026/12/eu-inc-europes-new-corporate-form-takes-shape)).
- **Order.** Do not set up a foreign company before an offer. The wrong one costs a reorganisation (Inference). Tax on a flip, and on a foreign company run from Romania, was not researched. **Lawyer.**

### 2.3 Amounts, instruments and dilution

Amounts are Documented on the linked pages; the percentages for EWOR are this fork's arithmetic.

| Programme | Cash | Fixed share | The rest |
|---|---|---|---|
| [YC](https://www.ycombinator.com/deal) | $500,000 | 7% for $125,000 | $375,000 uncapped MFN SAFE: 2.5% more if the next cap is $15M |
| [speedrun](https://speedrun.a16z.com/faq) | up to $1M | 10% for $500,000 | up to $500,000 in a next round of $2M+ within 18 months |
| [Techstars](https://www.techstars.com/newsroom/investment-terms) | $220,000 | 5% for $20,000 | $200,000 uncapped MFN SAFE |
| [EF London](https://www.joinef.com/faqs/london/) | up to $250,000, plus a £6,000 grant | 8% for $125,000 | $125,000 uncapped MFN SAFE, optional |
| [EWOR Ideation](https://www.ewor.com/faq) | up to €300,000, **not guaranteed** | 3% fee, plus 6.5% if €65,000 goes in at a €1.0M cap | up to €235,000 uncapped, MFN |
| [EWOR Traction](https://www.ewor.com/faq) | €500,000 | 7.3% for €110,000 at a €1.5M cap | €390,000 uncapped, MFN |
| [SFP](https://solofounders.com/program) | $100,000 | 2.5% | the $100,000 is an uncapped MFN SAFE |
| [Antler, Continental Europe](https://eu.antler.co/) | up to €500,000 | 8.5% for €100,000 | €100,000 uncapped MFN note, and up to €300,000 in a next round within nine months |

MFN means the investor later takes the best terms given to anyone else, so its cost is unknown at signing. Seed investors usually take about 20% (Carta, search excerpt; Unverified). On that basis, a founder who takes YC and then a normal seed keeps roughly 72% before staff options (Inference).

### 2.4 The founder's time and presence

- **YC:** "working full-time on their company during the batch and afterwards", in person in San Francisco ([FAQ](https://www.ycombinator.com/faq)).
- **speedrun:** a twelve-week residency in San Francisco, with about one day a week in its office, and full-time work on the company. Some founders commute in. It has backed founders before they left their jobs ([FAQ](https://speedrun.a16z.com/faq)).
- **EF:** full-time, London then San Francisco. **SFP:** "No remote option".
- **EWOR:** virtual-first. It is the only accelerator here that fits living in Romania (Inference).

**Scale is also a requirement.** EWOR tells applicants that "90% of founders don't fit the math that VCs rely on" and asks for ten years or more ([FAQ](https://www.ewor.com/faq)). Redpoint says many firms "require a multi-billion dollar outcome" ([2023](https://www.redpoint.com/content-hub/written/so-how-many-stars-is-enough/)).

### 2.5 Licence, IP and agent-written code

**Licence.**
- **Stated:** Open Core Ventures (OCV) prefers MIT, Apache or BSD, "or the option to relicence", with paid code in its own source-available directory ([handbook](https://handbook.opencoreventures.com/startup-manual/fundamentals/licensing-and-distribution)).
- **Shown:** both raise. Herdr moved from AGPL to Apache-2.0 shortly before announcing YC ([post](https://herdr.dev/blog/herdr-is-joining-y-combinator/)). Paradev went from Apache-2.0 to Elastic License 2.0 in [February 2026](https://github.com/ParadevAI/Paradev/commit/362d7ded22), raised its $11.5M seed under it in [July](https://superset.sh/team), and moved to [MIT](https://github.com/ParadevAI/Paradev/blob/main/LICENSE.md) on 2026-11-04.
- **Inference:** Apache-2.0 is not an obstacle. The question would be which part is paid, and that is undecided.

**Ownership.** Techstars runs an ownership and IP check before it pays ([terms](https://www.techstars.com/newsroom/investment-terms)). Today the code belongs to a person, so it would have to be assigned to the company (Inference; **Lawyer**). One author and no merged outside code make that simple (`docs/scene-integration-layer-research/README.md → ## 5. Relicensing, and the clean-IP question`).

**Largely agent-written code.**
- **No funder was found that refuses it.** YC's Spring 2026 form had an optional question asking for a coding-agent session the founder is proud of ([OfficeChai](https://officechai.com/ai/yc-applications-now-ask-founders-to-show-a-coding-agent-session-theyre-proud-of/), secondary). It now accepts an optional report on the founder's coding sessions ([FAQ](https://www.ycombinator.com/faq)).
- **The legal side is weaker.** The US Copyright Office holds that "prompts alone do not provide sufficient human control" for authorship. Sidley advises recording what humans contributed ([September 2026](https://www.sidley.com/en/insights/publications/2026/09/legal-considerations-and-best-practices-for-ai-assisted-software-development)). Kingsley Napley says investors now ask detailed questions about AI-built IP ([July 2026](https://www.kingsleynapley.co.uk/our-insights/articles/ip-ai-generated-content-who-owns-what-youre-building/)). Both are law firms, not funds.
- **Inference:** it weighs little on an Apache core, and more on any closed part an investor pays for.

### 2.6 How first contact happens

- **By form:** YC does not rely on introductions "the way many investors do" ([FAQ](https://www.ycombinator.com/faq)). speedrun, [Heavybit](https://www.heavybit.com/faq) and [Antler](https://www.antler.co/pitch) also have open forms.
- **By being found:** OCV picks projects by "GitHub stars and monthly pull requests" and contacts the author ([handbook](https://handbook.opencoreventures.com/how-we-work/project-and-founder-selection)). Redpoint says many funds run scripts that look for fast-growing repositories ([2023](https://www.redpoint.com/content-hub/written/so-how-many-stars-is-enough/)).
- **By cold email:** Mem0's founder sent over 200 from Bangalore, once an earlier project had passed 8,000 stars ([TechCrunch, October 2025](https://techcrunch.com/2025/10/28/mem0-raises-24m-from-yc-peak-xv-and-basis-set-to-build-the-memory-layer-for-ai-apps/)).

---

## 3. What recent deals show

### 3.1 What funders say about having no users

| Funder | What it says |
|---|---|
| YC | 40% of the companies it funds are "just an idea"; waiting for traction is "a mistake" ([FAQ](https://www.ycombinator.com/faq)) |
| Seedcamp | Backs companies from "pre-product and pre-revenue"; what matters is "the founder and the scale of their ambition" ([FAQ](https://seedcamp.com/faqs/)) |
| EF | Applicants need no business, idea or co-founder; it looks for exceptional outcomes relative to peers ([FAQ](https://www.joinef.com/faqs/)) |
| Credo | First cheque "before product, before revenue, often before a deck" ([site](https://www.credoventures.com/)) |
| Redpoint (one partner) | "More than willing to make seed bets" before an open-source release; 2 of its last 3 open-source seeds that year were pre-product ([2023](https://www.redpoint.com/content-hub/written/so-how-many-stars-is-enough/)) |

**So users are not a stated condition.** Without them the bet is on the founder. The same Redpoint study says a seed needs a very strong team and market alone; or that plus one sign of community growth; or that plus good design partners.

**What a founder with no users needs instead (Inference from the above and §3.2):**
- **A track record:** a company built or sold, a senior role in the field, or a project others already know.
- **A referral** from a founder the fund has backed, or from a respected engineer. Helpful at funds; YC says it needs none.
- **Customer evidence:** two or three teams that will pilot, in writing. This is the one a first-time founder can create fastest.

**The benchmark for those who did have users.** Of Redpoint's 69 seed rounds, 54 had released their project, with medians of **2,850 stars, 25 contributors and 300 chat members**. At least 49 had no revenue. The study is from 2023, partly drawn from pitches, and its author calls the numbers an upper bound. No such dataset for pre-seed was found.

### 3.2 Cases nearest the candidates

Traction is dated where possible; otherwise it is the figure given at the announcement. Dealroom and SaaS News rows are secondary.

| Company | Round | Founders | What existed |
|---|---|---|---|
| **Herdr**, agent runtime: YC | Announced 2026-08-06 | **One, in Ankara** | 25,000 stars and 340,000 downloads in that day's [post](https://herdr.dev/blog/herdr-is-joining-y-combinator/). **The count when it applied is unknown** (see below) |
| **Herdr**: seed | $6M led by Bessemer, announced 2026-09-08 | Same | No figure in the [post](https://herdr.dev/blog/herdr-raised-a-seed/); an archived page shows 36,586 stars that day |
| **Supermemory**, open-source agent memory | $3M led by Susa Ventures and others, announced 2025-10-06 | **One**, ex-Cloudflare, in SFP | 50,000+ users and 10,000 stars for its earlier consumer app; companies asking to pay; 11,359 stars on an [archived page](https://web.archive.org/web/20251010175300/https://github.com/supermemoryai/supermemory) four days later ([post](https://supermemory.ai/blog/supermemory-raises-3-million-and-building-the-best-memory-engine-for-llms)) |
| **SuperPlane**, open-source event workflows, Serbia | $2.6M pre-seed led by Credo, June 2026 | Two leads who built Semaphore | 30+ integrations, 300+ components, design partners ([Tech.eu](https://tech.eu/2026/06/24/superplane-secures-26m-to-turn-production-operations-into-an-ai-native-workflow-layer/)); stars at the round unknown; 4.4k on [2026-07-31](https://web.archive.org/web/20260731152621/https://superplane.com/), five weeks **after** it |
| **Modiqo**, agent runs into fixed workflows | $3M pre-seed, co-led by Heavybit, 2026 | One named | "Early adopters", no figures ([Dealroom](https://dealroom.co/news/132978-modiqo-raises-3m-to-turn-unreliable-ai-agents-into-repeatable-workflows/)) |
| **Cognee**, open-source agent memory, Berlin | $7.5M seed led by Pebblebed, early 2026 | Founder and team | 12,000+ stars, live in 70+ companies ([Cognee](https://www.cognee.ai/cognee-raises-seven-million-five-hundred-thousand-dollars-seed)) |
| **GitHits**, code search for agents, Finland | €1.5M pre-seed, June 2026 | Two | Before its beta ([SaaS News](https://www.thesaasnews.com/news/githits-raises-1-5m-pre-seed/)) |
| **Laminar**, agent tracing | $3M seed led by Atlantic.vc, March 2026 | Two, ex-Palantir and AWS, YC | Browser Use and OpenHands as customers ([Tech.eu](https://tech.eu/2026/03/17/agent-debugging-startup-laminar-raises-3m-seed-to-tackle-the-observability-gap-in-ai-agents/)) |
| **Paradev**, desktop app for parallel coding agents | $11.5M seed led by Union Square Ventures, July 2026 | Three former CTOs of YC companies, YC Spring 2026 | 145,000+ developers, as reported in October, after the round ([Dealroom](https://dealroom.co/news/166945-paradev-raises-11-5m-seed-to-run-coding-agents-by-the-hundreds/)) |
| **slicer.dev**, Lithuania, not open source | €100,000 pre-seed, 2026 | **One, built alone with AI tools** | **User count unknown**; the company names designers at six firms as users. Founder: seven years at Vinted in product design and programme management; no earlier company found ([Dealroom](https://dealroom.co/news/156022-solo-built-ai-design-tool-slicer-dev-raises-100-000-pre-seed/)) |

**Herdr's growth, from archived GitHub pages** (Documented): 1 star on [28 March](https://web.archive.org/web/20260328215431/https://github.com/ogulcancelik/herdr), 429 on [6 May](https://web.archive.org/web/20260506185632/https://github.com/ogulcancelik/herdr), 3,066 on 29 May, 6,961 on 24 June, 13,995 on 8 July, 20,573 on [25 July](https://web.archive.org/web/20260725114928/https://github.com/ogulcancelik/herdr) and 22,327 on 29 July. YC's on-time deadline was 27 July ([archived page](https://web.archive.org/web/20260726082714/https://www.ycombinator.com/apply)); the dates of its application and acceptance are not published. The repository went from 1 star to over 20,000 in four months, and that speed was probably part of what was funded (Inference).

**Inference.** Money came before revenue, but mostly not before evidence. Where traction was thin, the founders had a record or the cheque was small. Herdr and Supermemory are the closest precedents: one founder and an open-source agent tool. slicer.dev is the only confirmed solo case here with no high adoption on record (Modiqo names one founder, but whether there are others was not checked), for €100,000 and a product that is not open source; it does not show that a solo open-source founder can raise a normal round without users. These are the ones that raised; how many tried is unknown.

### 3.3 The counter-case

Bloop, the company behind Vibe Kanban, shut down on 2026-04-10. Thousands of engineers used it daily, but "the vast majority are free users and we couldn't find a business model that we could get excited about" ([post](https://vibekanban.com/blog/shutdown), Documented). It is the case most like Studio: a board for coding agents, with investors and users, that still did not sell.

---

## 4. What investors would ask of each candidate

GraphScene, RagScene and TraceScene have no public repository, so they have no traction to show (`_brief.md → ## Maintainer rulings`).

### 4.1 GraphScene

**Without automation nodes: the weakest.** Frameworks are crowded and large vendors give them away. Secondary trackers count at least 14 purchases of agent-framework and infrastructure startups between late 2024 and early 2026 (search excerpt; Unverified). Earlier research put its standalone audience at "probably small to none" (`docs/scene-integration-layer-research/README.md → ## 2. GraphScene and the flow-host split (#425)`).

**With automation nodes: more fundable, against stronger companies.** Money is moving here: SuperPlane, Modiqo, and Restate's $20M Series A in September 2026, won with six- and seven-figure contracts ([TechCrunch](https://techcrunch.com/2026/09/30/restate-lands-20m-as-the-need-for-durable-infrastructure-increases-with-ai-agents/)). But SuperPlane had 300+ components and a decade of CI/CD work behind it. It would need one narrow job; "workflow automation" is too broad (Inference).

**Must exist first:** a public repository with its own documentation; an example that runs in minutes without DevScene; three to five outside users who run it weekly; and a decision on nodes, since the two versions are different companies.

### 4.2 RagScene

**Category.** No 2026 round for plain open-source retrieval was found. What is funded is called memory or context: Supermemory, Cognee, and Uvi's $7.5M seed, with Monday.com and Lemonade as customers ([SiliconANGLE, October 2026](https://siliconangle.com/2026/10/14/uvi-raises-7-5m-help-ai-agents-learn-business-context/)). Cognee's post says "Retrieval alone is not enough". GitHits is a narrow retrieval product that raised a small early round.

**Fit.** RagScene is planned as a CLI and MCP server over Postgres, keyword search by default, with no model download and no data leaving the machine (`docs/rag-extraction-research/README.md → ## 1. The answer in brief`). That is a clear choice, but easy to copy, and its paid part is undefined (Inference).

**Must exist first:** the extracted repository; a benchmark others can rerun; registry listings; a few outside teams using it on private documents.

### 4.3 TraceScene

**Category.** The most crowded, with active buyers. Seven tracing and evaluation tools changed hands, or said they were doing so, between May 2025 and May 2026, among them Langfuse (ClickHouse), Promptfoo (OpenAI), Galileo (Cisco) and Traceloop (ServiceNow) ([Developers Digest](https://www.developersdigest.tech/blog/llm-observability-acquisitions-2026), secondary, citing vendor pages). New rounds still closed in 2026: Laminar, [Respan ($5M)](https://siliconangle.com/2026/03/18/respan-raises-5m-bring-proactive-observability-ai-agents/) and [Lemma ($2.3M)](https://dealroom.co/news/143810-lemma-raises-2-3m-pre-seed-to-catch-ai-agents-that-fail-silently/). They sell finding and explaining failures, not recording traces.

**Fit.** Poor as designed. TraceScene is a neutral library that writes OpenTelemetry files, with no viewer and no database on purpose (`docs/tracescene-research/README.md → ## 1. The answer in brief`). In this fork's judgement that leaves nothing for an investor to see as a company (Inference). One search for a funded library that only records traces found none. The nearest, Traceloop, raised its $6.1M seed as it launched a paid platform over its open-source library ([Calcalist](https://www.calcalistech.com/ctechnews/article/s1awfhqmex)).

**Must exist first:** a decision to reverse that scope and build the analysis layer, then users with production agents. Otherwise judge it under fork 04, as public infrastructure.

### 4.4 Studio with team features

**Category.** The clearest demand and the clearest warning. Paradev charges $20 per user a month, with single sign-on and audit logs in an Enterprise tier. Vibe Kanban had the users and closed.

**Fit.** The only candidate with a visible user, a natural per-seat price, and no need to resell compute (Inference). Earlier research has **low** confidence that any team feature sells, because no team was asked (`docs/team-features-research/README.md → ## 1. The answer in brief`).

**They would ask:** what a team gets that Paradev, GitHub and Linear do not give; whether it works with agents other than Claude Code; how many teams, not developers, use it weekly.

**Must exist first:** a download that works on a stranger's repository in one sitting; five to ten teams in weekly use; two or three that agreed in writing to pay or pilot.

### 4.5 Compared

All cells are Inference. The order puts **distance from a first conversation above interest in the category**, because one person has limited hours.

| Candidate | Interest in the category | Distance from a first conversation | Fit as designed |
|---|---|---|---|
| Studio with team features | High, strong rivals | Medium: exists, 0 stars, needs teams | Best |
| RagScene | Medium, as "context" or "memory" | Medium: extraction and a benchmark | Fair |
| GraphScene with nodes | Medium to high, strong rivals | Far: nodes do not exist | Fair |
| GraphScene alone | Low | Medium | Poor |
| TraceScene | High, but consolidating | Far: needs a different product | Poor |

**RagScene's second place is low confidence.** It rests on distance alone: its work is extraction and a benchmark, while GraphScene's nodes do not exist. On category interest the order reverses, since SuperPlane, Modiqo and Restate raised near GraphScene with nodes, and nothing was found for plain retrieval. If RagScene stays plain retrieval, second place means "quickest to test", not "most fundable".

---

## 5. Testing the single pitch (F4)

The assumption: lead with one product, Studio or DevScene, and present the three libraries as the open-source parts under it.

### 5.1 What funders say

- **One thing per application.** YC, on two ideas: "pick your favorite idea and apply with that one" ([FAQ](https://www.ycombinator.com/faq)). speedrun: focus "on your strongest idea" ([FAQ](https://speedrun.a16z.com/faq)). OCV builds each company on one open-source project ([about](https://opencoreventures.com/about/)). F4 passes; four products do not (Inference).
- **The community comes first in the usual order.** An a16z partner sets out project-community fit, then product-market fit, then what people will pay for ([a16z](https://a16z.com/open-source-from-community-to-commercialization/)). F4 reverses that order.

### 5.2 What companies did

| Company | Shape | What the money followed | Outcome |
|---|---|---|---|
| **HashiCorp** | Five open-source tools, then one product, Atlas, joining them all | $10M Series A, 2014. The lead investor cited the tools' popularity with developers ([TechCrunch](https://techcrunch.com/2014/12/09/hashicorp-announces-new-devops-management-tool-and-10m-in-funding)) | **Raised, then Atlas failed.** It needed the whole stack, and no single team would buy that. Selling single products such as Vault worked ([Pragmatic Engineer](https://newsletter.pragmaticengineer.com/p/mitchell-hashimoto), secondary, from an interview with a founder) |
| **Pydantic** | One library, then a different paid product, Logfire | Seed in 2023 on 40M+ monthly downloads ([Sequoia](https://sequoiacap.com/article/partnering-with-pydantic-no-more-steel-seats-for-developers)); $12.5M Series A at Logfire's launch, 2024 | The library earned trust. Without it, the founder says, "people would have ignored us" ([TechCrunch](https://techcrunch.com/2024/10/01/sequoia-backs-pydantic-to-expand-beyond-its-open-source-data-validation-framework)) |
| **Astral** | One tool, then more | Seed on Ruff's 12,000+ stars in a few months ([Accel](https://www.accel.com/news/our-seed-investment-in-astral-accelerating-python-development)) | OpenAI announced it would acquire it ([Accel](https://www.accel.com/news/astral-how-a-side-project-changed-python-tooling)) |
| **VoidZero** | Several tools by one maker, then one product over them, Vite+ | $4.6M seed, on Vite's 15M+ weekly downloads ([VoidZero](https://voidzero.dev/posts/announcing-voidzero-inc)) | Vite+ went to beta free under MIT ([Groundy](https://groundy.com/articles/vite-beta-mit-licensed-now-paid-tier-later/), secondary). The team joined Cloudflare ([Cloudflare](https://blog.cloudflare.com/voidzero-joins-cloudflare/)) |
| **Paradev** | Product first; no separate libraries mentioned | A team of former CTOs, and fast adoption of the app | Charging per seat |

### 5.3 What that means for F4

**For it.** Companies with several open-source parts by one maker, and one product planned or launched over them, have raised (HashiCorp, VoidZero). Paradev shows that a product can lead with no famous library, if the product itself has users.

**Against it.**
- In every multi-part case found, at least one part was already popular. **No case was found of money raised for a product whose selling point was its maker's own unknown libraries.** The search was limited, so this is absence of evidence, not proof.
- At HashiCorp, the lead investor cited the popularity of the parts, and customers refused the combined product. The sources do not say the investors backed Atlas's shape.
- **The comparison with Studio is Inference, and limited.** GraphScene, RagScene and TraceScene would ship inside Studio or DevScene as dependencies, so a customer would not buy them separately. The similar risk is narrower: a Studio that is useless until a team adopts DevScene.
- VoidZero and Astral ended inside larger companies. No evidence was found that a paid product over their tools had reached real revenue first.

**Inference.**
1. F4 is a better pitch than four products, and Studio is a better lead than DevScene. Leading with DevScene is the harness under another name, which F1 rules out.
2. The libraries add little to an equity pitch until one has users of its own.
3. Studio must be worth buying alone: useful to a team before it adopts the full harness.
4. The other order, one popular library first and the paid product later, has the better funding record (Pydantic, Astral). It also takes longer, and none of the libraries has started.

---

## 6. Funders outside Romania

| Funder | Stated stage and cheque | A founder resident in Romania |
|---|---|---|
| [Credo Ventures](https://tech.eu/2026/03/23/credo-ventures-raises-88m-fund-5-to-double-down-on-pre-seed-in-cee-and-its-global-diaspora/), Prague and Krakow | **$1–5M cheques**, leading pre-seed rounds ([site](https://www.credoventures.com/)); $88M fund, March 2026 | **Yes, its core market.** Co-led the pre-seed of UiPath, from Romania. Best fit by region, stage and sector, **not by likelihood** |
| [Seedcamp](https://seedcamp.com/faqs/), London | $350,000–$1.25M, from "pre-product and pre-revenue" | Yes: focuses on companies based in Europe |
| [First Momentum](https://www.firstmomentum.vc/), Germany | €0.25–2.5M pre-seed; software infrastructure | Yes: Europe. Joined SuperPlane |
| [Point Nine](https://www.pointnine.com/), Europe | $1–10M per company, globally | Open, but large cheques |
| [EWOR](https://www.ewor.com/faq), virtual | §2.3; claims 0.1% acceptance | Yes: any country |
| [Antler](https://eu.antler.co/), Continental Europe | Up to €500,000 at pre-seed (§2.3); applications all year; about 2% invited | Yes. "Designed for both solo founders and complete teams" ([post](https://www.antler.co/blog/introducing-antler-one)) |
| [YC](https://www.ycombinator.com/faq) | §2.3 | Yes: "anywhere in the world", with three months in San Francisco |
| [Heavybit](https://www.heavybit.com/faq), San Francisco | From $500,000 at pre-seed; names open source and engineering tools | Has founders in 15 countries; Romania not mentioned |
| [GitHub Fund with M12](https://github.com/open-source/github-fund) | Pre-seed to seed; developer tools | Not stated; contact form |
| [Runa Capital](https://runacap.com/), Luxembourg | $0.5–5M from pre-seed | Not stated. The newest investment on its home page is November 2024, so ask if it is active |
| [OCV](https://opencoreventures.com/about/), US | Starts the company, pays the author a salary, recruits a CEO | Not stated. Looks for existing traction |

**Credo's SuperPlane deal was a bet on a record.** Its partner said the two founders had "been at the state of the art for long enough to make it happen" ([Tech.eu](https://tech.eu/2026/06/24/superplane-secures-26m-to-turn-production-operations-into-an-ai-native-workflow-layer/)). Its [manifesto](https://www.credoventures.com/manifesto) also accepts CVs "not ticking the traditional boxes".

**Not a fit:** byFounders invests in the [New Nordics](https://byfounders.vc/). EF's San Francisco residency is for Europeans who [graduated in 2023 or later](https://www.joinef.com/faqs/europe/).

**OCV is the only model found for a maintainer who wants to build and not run a company.** Founder equity is 10–25% by a search excerpt of its handbook (Unverified).

**Angels** in the rounds above were mostly leaders of technology companies, such as Shopify's Tobi Lütke in Herdr, joining a round a fund led. No case was found of such angels funding a project with no users.

---

## 7. Romanian funders, and the maintainer's expectation

**"Only from outside" is right as an order of search, and too strong as a fact.**

**Against it (Documented):**
- [GapMinder](https://gapminder.vc/) lists developer tools among its preferences and leads seed rounds of €0.5–5M. It also asks for "complementary skills across team members", which counts against a solo founder, and "early signs of traction".
- In April 2024 it led the $2M pre-seed of Genezio, a Bucharest developer platform, with Underline. The product was in beta with thousands of developers, under a serial founder ([Business Forum](https://www.businessforum.ro/economy/20240405/genezio-raises-2-million-pre-seed-round-160)). In June 2026 it led a €2.6M seed in Codeplain, a Slovenian AI code-generation company whose founder had already sold a company ([The Recursive](https://www.therecursive.com/slovenian-codeplain-seed-round-gapminder/)).
- [Early Game Ventures](https://earlygame.vc/) usually starts at €500,000–2M, "many at idea stage". [Underline](https://underline.vc/) averages $500,000.
- [TechAngels](https://www.techangels.ro/founders/criteria/) members invest €10,000–200,000. Revenue is not required; a working prototype and full-time commitment are.

**For it:** the pool is small. TechAngels members invested €1.09M in the first half of 2026, reviewed 128 startups and met 35 ([StartupCafe](https://startupcafe.ro/comunitate-investitori-techangels-romania-peste-1-milion-euro-investitii-directe-prima-jumatate-an-2026-106804)). No Romanian-led round in an **open-source** developer tool was found.

**Inference.** Lead with Credo and the European funds, and keep GapMinder as a follow-up. The gap today is users, and it is the same in both places.

---

## 8. Windows, read on 2026-12-18

| Programme | Window | Note |
|---|---|---|
| [EF London, Spring 2027](https://apply.joinef.com/) | **10 January 2027** | Co-founder matching, aimed at early careers; weak fit. Its XF2 programme, for 7+ years' experience and an earlier startup, only registers interest |
| [YC Spring 2027](https://www.ycombinator.com/apply) | **15 February 2027, 8pm PT**; answer by 5 March | Batch March–June. Late applications are read |
| [SFP](https://solofounders.com/program) | "Apply by Feb. 2027", no day given; rolling | The programme also starts in February |
| [speedrun](https://speedrun.a16z.com/faq) | SR008 closed 1 November 2026 | Applications now go to SR009, from late July 2027. Fewer than 0.4% accepted |
| [Techstars London](https://www.techstars.com/accelerators/london) | Closed 18 November 2026 | Next dates not published |
| EWOR, Antler, Seedcamp, Heavybit, TechAngels | No fixed date shown | Open all year or rolling |
| [OCV Catalyst](https://opencoreventures.com/catalyst/) | **No 2027 date**; the site still shows Summer 2026 | $10,000, remote, part-time: a sponsorship, so fork 04's ground. The [handbook](https://handbook.opencoreventures.com/catalyst) asks for a US W-9 form; how a non-US person is paid is unclear |

YC says about half the companies in a batch had applied before, so a refusal costs little (Inference).

---

## 9. At the present stage

**On paper, the maintainer can apply now.** Nothing stated excludes a solo founder in Romania with no company, and several funders say they need no users (§3.1).

**In practice these funders would very probably pass (Inference, high confidence).** The reason is two gaps together:
1. **No users.** Three candidates are not public, and the fourth has none visible. The absence of promotion explains this; it does not replace it.
2. **Nothing on file that stands in for users:** no earlier company, known project, referral or customer commitment. If the maintainer has one, this judgement improves, and Credo and Seedcamp become worth an early conversation.

No paid part is stated either.

**What an equity route would reverse:**
- The decision that the suite is free and paid for by donations and sponsorship.
- For Studio, staying wholly open source, if the team layer is closed or source-available.
- For TraceScene, having no viewer and no store.
- Control and pace.

**The useful step is the same with or without investors:** make one product usable by a stranger, promote it, and see whether anyone returns. Several funders state they do not need this; the recent deals found mostly had it, or a founder record.

---

## Open questions

1. Full-time work and about three months in San Francisco are conditions of some funders. Without them, EWOR, Credo, Seedcamp, First Momentum and angels remain; YC, speedrun, SFP and EF do not.
2. Can Studio be useful to a team that has not adopted DevScene? §5.3 turns on this.
3. Investors check who owns the code before paying. Confirm it before any application.
4. What are the Romanian tax effects of a foreign parent, and of assigning personally owned code to it? **Lawyer.**
5. Is Romania an approved country for Techstars, and how does OCV pay a maintainer outside the US?
6. What record, referral or likely pilot team does the maintainer have? §9 turns on this.
7. Does any fund have an unpublished rule on agent-written code?

## Fork verdict

Equity is open to a solo founder in Romania on paper, and in this fork's judgement not realistic for this suite today. Several funders say they need no users, but they then bet on the founder; the suite has no users, and no track record, referral or customer commitment is on file to take their place. The single pitch in F4 is better than pitching four products, if Studio leads and is useful before a team adopts DevScene. Judged separately, Studio with team features fits best. RagScene is second only because it is quickest to test (low confidence), GraphScene needs its automation nodes and a narrow job, and TraceScene as designed is, in this fork's judgement, not an investable product. Looking outside Romania first is right, with Credo Ventures the closest match by region, stage and sector, though Romanian money for developer tools exists. The nearest relevant deadline is Y Combinator's on 15 February 2027. Confidence is high on stated rules and dates, medium on Studio and F4, low on the order below Studio, and low on any odds, because funders do not publish refusals.

## Review response

Revised 2026-12-18; each finding was checked on the primary page first.

- **Must 1 (Herdr):** applied. Split into YC and seed; archived counts added after re-reading each page, including 1 star on 28 March and 36,586 on the seed date, which the review lacked. The 27 July deadline is now cited from an archived YC page.
- **Must 2 (HashiCorp):** applied. The claim about investors is corrected, and the Studio comparison is labelled Inference and limited to DevScene.
- **Must 3 (evidence asked for):** applied. §3.1 quotes five funders and says what can stand in for users; §9 and the verdict rest on both gaps.
- **Should 1 (Credo):** applied.
- **Should 2 (GapMinder criteria):** applied.
- **Should 3 (Genezio):** applied.
- **Should 4 (Antler):** applied, and further: the equity split is on Antler's own site, so nothing stays "not found".
- **Should 5 (visas):** applied, as a column in §2.2.
- **Should 6 (Supermemory):** applied in part. The company's $3M is used; TechCrunch's $2.6M was seen only in a search excerpt, so it is noted here (Unverified). "A lower bar than Herdr" is not adopted: it had 50,000+ users and companies asking to pay.
- **Should 7 (TraceScene):** applied. One search was run for a funded record-only library; Traceloop was the nearest.
- **Should 8 (RagScene):** applied. The criterion is stated, the reversal is stated, and confidence is lowered.
- **Nice 1–4:** applied. **Nice 5 (length):** applied in part; text was cut, but the added evidence and this section keep the body at about 4,900 words.
- **Later check, Paradev's licence:** corrected. The licence file's history shows Elastic at the seed and MIT since 2026-11-04, so forks 01 and 03 described different dates. The point that both kinds of licence raise still holds.
- **Later check, SuperPlane's stars:** applied. Fork 02's archived page holds; the figure is marked as after the round.
- **Later check, slicer.dev:** applied. Its user count is unknown and no earlier company was found. It is a small exception to fork 01's pattern, not a counter-example for open-source founders.
