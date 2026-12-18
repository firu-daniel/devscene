# Funding research — non-dilutive funding

**Who reads this:** the maintainer deciding whether to apply for money that takes no equity, and the author of `05-readiness-and-plan.md`. **It owns:** programmes that pay cash or credits without equity: live status, next deadline, eligibility for an individual in Romania, rules on AI, what winners looked like, effort and duties, judged separately for GraphScene, RagScene, TraceScene and Studio with team features. **It does not own:** equity routes (`03-investor-requirements.md`), how companies raised (`01`, `02`), donation and sponsorship yields (`docs/ai-demand-research/09-studio-donations.md`), or the order of work (`05`).

## How this was researched

- **Date and route.** 2026-12-18. Every programme page linked below was retrieved on that date. Pages were downloaded and read as text; searches were used to find them. "Open" and "closed" mean as shown on that day.
- **Rulings.** F1–F3 of `_brief.md` arrived mid-work, F4 after the first draft. Programmes run outside Romania lead; Romanian-run ones are in one section (§6). F4, the single pitch, is tested in §8.
- **Statements.** **Documented:** a linked page states it. **Inference:** my conclusion; every project-fit judgement and the ranking are Inference. **Unverified:** seen only in a search excerpt or a secondary source. Unlabelled sentences with a link are Documented.
- **Star counts** are today's (GitHub API, 2026-12-18), not those at the time of the award. They are upper hints only.
- **Refused access.** `mozillafoundation.org` returned 403, so every Mozilla Foundation fact here is Unverified. The Catalyst Fund's application form did not render, so its fields are known only from the fund's own pages.
- **Searched, nothing found:** a call naming workflow, retrieval or tracing libraries; any named recipient of the Sentient Foundation grants; a 2027 EU cash prize for open-source developers; a UK grant for a developer tool open to a non-resident.

## 1. The answer in brief

| | Count | Which |
|---|---|---|
| **Cash, rules allow an application now, weak odds** | 3 | Spiral grants; Sentient Foundation grants; Emergent Ventures |
| **Cash, opening soon, weak odds** | 1 | O'Shaughnessy Fellowships and Grants (1 January 2027, Unverified) |
| **Cash, after a change** | 5 groups | NLnet; Catalyst Fund for research software; GitHub Secure Open Source Fund; FLOSS/fund and similar usage-based funds; EIC |
| **Credits, application possible now** | 3 | OpenAI's two open-source programmes; Claude for Open Source, by its exception clause |

All of this table is Inference from §2–§5. Three barriers explain most of it. **Many open-source funds pay for existing use**, and three of the four candidates have no repository of their own. **NLnet, the large European fund that pays individuals for early work, bars AI-generated code in funded work.** **The cash calls that welcome agent tooling want a public good**: an open, non-commercial project (Spiral) or a benefit to research software (Catalyst). None asks for a team product.

## 2. How each candidate stands

| | **GraphScene** | **RagScene** | **TraceScene** | **Studio with team features** |
|---|---|---|---|---|
| State | Working package inside the `devscene` repository; "a generic flow-graph navigation library" (`graphscene/README.md` → `## What it is`) | Retrieval code exists as a backend in `devscene`; the separate product is not extracted (`docs/rag-extraction-research/README.md` → `## 7.`) | A design: "Every design is unbuilt" (`docs/tracescene-research/README.md` → `## How this was researched`) | Public repository, 0 stars (`_brief.md`); team features are a plan |
| Is it an AI project? | The library calls no model. Its dispatch nodes carry a prompt source, and its only known host runs coding agents | Default is planned to be model-free lexical search; optional embedding and reranking models. Its current use is serving documents to coding agents | Yes in purpose: it maps agent runs to OpenTelemetry **GenAI** spans (`docs/tracescene-research/README.md` → `## 1.`) | Yes: it is the desktop front of an AI delivery harness |
| NLnet test 1: scope (§3.1) | **Possible, not shown.** The rule turns on use outside AI, and there is none today | **Likely in scope, on conditions:** the grant covers only the non-AI part, models are optional and off by default, and use outside agents is shown | **Out** | **Out** |
| NLnet test 2: no AI-written code in funded work | Fails as the suite is built now | Fails as built now | Fails as built now | Fails as built now |
| Spiral: open, non-commercial AI work (§3.2) | Possible; a working package can be linked | Weak: search is not among its themes | Best topic ("model observability"); needs a prototype | Out: a product meant to be sold |
| Catalyst: benefit to research software (§3.3) | Not as it stands | Not as it stands | Not as it stands | Out |
| Core-infrastructure tests (Sovereign Tech, Alpha-Omega) | Out: no dependants | Out: no dependants | Out: does not exist | Out: a user-facing app |
| Funds for open AI (Sentient, GitHub's AI group) | Fair on topic | Fair on topic | Good on topic, nothing to show | Weak: the value is a team view, and paid parts may not be open |
| Open-source condition | Met | Met once extracted | Met if built as planned | Met only for the parts released openly |
| Needs its own public repository first | Strongly advised | Yes | Yes, and code | Has one |

The verdict cells are **Inference**. No project should be described to a funder as non-AI. The accurate account of GraphScene is: a model-free graph library, built for and so far used only by an AI coding harness.

**Automation nodes (F2).** They would move GraphScene towards visual workflow software, which NLnet has funded: [Erlang-Red](https://nlnet.nl/project/Erlang-RED), "visual flow based programming", is in the [October 2026 selection](https://nlnet.nl/news/2026/20261015-47-new-projects.html). If those nodes called models, the AI question would return. They do not remove the code-authorship rule (**Inference**).

**One bar crosses all four.** This repository "has adopted its own harness" (`.claude/CLAUDE.md`), so agents write much of its code. That matters wherever a funder regulates how code is made.

## 3. Cash programmes run outside Romania

### 3.1 NLnet (Netherlands, EU money)

- **Status.** Open. Restack and CodeSupply close **3 January 2027, 12:00 CET** (13:00 in Romania) ([Restack](https://nlnet.nl/restack/), [CodeSupply](https://nlnet.nl/codesupply/)). There is a deadline "on the 3rd of every odd month" ([funding page](https://nlnet.nl/funding/)), so the next should be 3 March (**Inference**). NGI Zero Commons Fund, the broader predecessor, is in its concluding phase and is not a choice on the [form](https://nlnet.nl/propose/).
- **Who.** Individuals, with no entity: "You can apply as an individual" ([Restack FAQ](https://nlnet.nl/restack/faq/)). Romania is on the [eligible list](https://nlnet.nl/OIS/european-dimension/).
- **Amount.** €5,000–50,000 for a first grant; at most €500,000 per party over Restack's life ([guide](https://nlnet.nl/restack/guideforapplicants/)). Restack has €7 million; CodeSupply has €400,000 for open calls.
- **AI projects.** Restack, quoted: "AI-related projects are not within scope — unless they are already widely used throughout society (> 1 million active human users) and directly relevant to the stack." Its note says the rule concerns GenAI, and that "non-GenAI forms of machine learning" are potentially in scope. It also calls "the development, application and/or integration of artificial intelligence" orthogonal to the work supported ([Restack](https://nlnet.nl/restack/)). The same exclusion is announced for [GeoCommons](https://nlnet.nl/funding/), which opens on 3 January 2027 and is geospatial anyway.
- **Scope, as the [policy FAQ](https://nlnet.nl/foundation/policies/generativeAI/faq/) applies it** (section "Creation of AI-related projects"):
  - Infrastructure that AI can consume but that contains no AI: "If it is also consumable and useful outside of the AI ecosystems, then it would likely be considered." The example asked about is a deterministic library of document references.
  - "My project has an optional local AI, off by default, only for searching documents", where the grant does not fund the AI part: "It would likely be in scope."
  - A tool for humans that AI can optionally use: "Yes. When the AI functionality is an additional feature, the project is in scope".
  - Optional AI connectors must "stay outside of the scope of the funded work".
- **Scope, per candidate (Inference).** **RagScene** matches the second answer closely, as planned. It does not match as built: the model-free default "cannot be built today" in either runtime (`docs/rag-extraction-research/README.md` → `### 5.3`). That work could itself be the grant. **GraphScene** fits the first answer only if someone uses it outside AI; nobody does yet. **TraceScene** records AI runs by purpose, and **Studio** fronts an AI harness, so both are out.
- **CodeSupply** shows no AI-scope exclusion on the pages read. Its subject is software-package metadata: origin, licences, vulnerabilities, quality. None of the four candidates does that (**Inference**).
- **GenAI-written proposals.** [Policy 2.0, 20 October 2026](https://nlnet.nl/foundation/policies/generativeAI/2.0/): "It is not allowed to use generative AI during the writing of proposals, nor when providing answers during the interactive evaluation of proposals." That includes idea generation, restructuring and LLM translation. An accessibility need is the only exception.
- **GenAI-written code.** Same policy: "It is not allowed to use generative AI for producing artefacts of any kind, including code, design, and documentation." Read-only use, such as asking a model to find flaws, is allowed. This is a **separate test** from scope: a project can pass one and fail the other. The FAQ asks whether using AI as a coding partner, and meaning to go on, makes a project ineligible: "The short answer is yes."
- **Existing AI-written code does not disqualify**, if disclosed: it "does not render the project ineligible". Code written with GenAI while an application is under review also "will fall under pre-existing code" (same FAQ). Review takes three to five months from the deadline ([Restack FAQ](https://nlnet.nl/restack/faq/)), so extraction could go on as now until an award. Two limits: generating your own dependencies to create an artificial boundary is barred, and writing excluded parts with AI to merge later is "not the intent of the policy" and must be disclosed.
- **Public statement.** The policy also requires a project-level description of past and present GenAI use, in the README and on the website.
- **Odds and winners.** From "almost 8500 applications" NGI Zero funded 1,215 projects ([June 2026](https://nlnet.nl/news/2026/20260612-NGIZero-stocktaking.html)), about 14% (**Inference**, arithmetic). That predates the new rules and calls; over 2,500 applications came in the first five months of 2026. The 47 projects chosen from the April 2026 deadline range from KiCad features to small libraries. Erlang-Red's repository was created on 2025-04-04, about a year before that deadline, under one person's account, and has 338 stars today. **So an early, small project can win there.**
- **The money may run out.** New Restack calls come "until the budget of the programme has been fully allocated (expected in the first half of 2027)" ([guide](https://nlnet.nl/restack/guideforapplicants/)). The 3 January round should be decided between April and June, and a 3 March round between June and August (**Inference**, from the three to five months). March may be among the last rounds.
- **Effort.** One short form: summary, budget, comparison, challenges, ecosystem. A few days (**Inference**).
- **Duties.** Paid per finished milestone, not up front ([FAQ](https://nlnet.nl/restack/faq/)). The [sample agreement](https://nlnet.nl/foundation/request/sample_MoU.pdf) asks for a public status report every two months, treats payments as donations, and leaves tax to the grantee. Failing to finish has "no other consequence than the termination". No work done before the award is paid. No co-financing duty was found.

**What changed since September 2026:** the AI-scope exclusion stands, and the GenAI rules became stricter: they now cover code, not only the proposal. The FAQ's scope answers are kinder to RagScene than the call text alone suggests.

### 3.2 Spiral grants (Block, US)

- **Status.** The [grants page](https://spiral.xyz/grants/) has a live "Apply now", by email, and no deadline. [goose's grant programme](https://goose-docs.ai/grants/) is "now administered by Spiral". Grantees are listed up to September 2026.
- **Amount.** "$100K USD. 12 months. Remote. That's a Spiral grant, basically." Grantees direct their own projects.
- **Who.** Most listed grantees are named persons. No residence, nationality or company rule is stated, so no published rule bars a Romanian resident (**Inference**). Payment and tax terms are not published.
- **Scope.** "Spiral funds open-source, non-commercial projects that make money and intelligence lasting, open-source public goods." Its open-AI themes include "model observability" and "agent sandboxing", and open tools and agents that "beat closed alternatives".
- **What "non-commercial" means here.** The page does not define it. The word describes the *project* funded, and no rule on an applicant's other products was found. An open library, complete without a paid tier, can be put forward honestly; Studio team features cannot. If the library is also the base of a product meant to be sold, the applicant should say so and ask. Spiral could reasonably refuse (**Inference**).
- **Application.** A detailed proposal (ambition, long-term impact, adoption plan, 12 months of work); a proof of concept, where "a quick prototype is the best way"; and a pitch video under one minute. One to two weeks (**Inference**).
- **AI-written work.** No rule on AI-written proposals or code was found. The video must show "an actual person in their own words". That is not permission.
- **Odds.** Not published. The record is mainly bitcoin: its page data tags 92 grantees as bitcoin and 4 as AI (all for goose, February to April 2026). The "AI" filter on the page shows only those four.
- **Fit (Inference).** TraceScene is nearest by theme but is unbuilt. GraphScene can be shown today, with a weaker theme match. DevScene's tie to Claude Code, a closed model's tool, is a handicap for a funder of open AI; support for an open agent such as goose would answer it.

### 3.3 Catalyst Fund for research software, exploratory grants (US charitable money)

- **Status.** Open. Closes **31 December 2026** ([apply](https://researchsoftwarecatalyst.fund/apply/)). **No hour or time zone is given** on the home, apply, scope or FAQ pages. Anyone applying should submit by 30 December, Romanian time.
- **Who.** "Individuals, informal teams, institutions, and non-profits, anywhere in the world"; it "can pay individuals and unincorporated groups". "Not LLCs, companies, or other for-profit organisations."
- **Amount and time.** Up to $50,000, most between $15,000 and $50,000 ([FAQ](https://researchsoftwarecatalyst.fund/faq/)), for three to six months. Decision by mid-March 2027; work from April to September.
- **Application.** At most five pages in plain language: the work and what exists at the end, who is involved, a simple budget (overheads up to 10%), a schedule, and how it connects to the community's priorities.
- **AI-written proposals and code.** No rule was found on those four pages. The form could not be read. Unlike NLnet, the fund exists to improve AI-assisted work, but silence is not permission.
- **Fit to its examples.** [What it funds](https://researchsoftwarecatalyst.fund/what-we-fund/) includes "Agentic verification tools and workflows that scaffold testing and review" (~$50k) and "Agent workflows that take on routine maintenance" (~$30k). That is close to what DevScene does.
- **Does any candidate honestly serve research software as it stands? No.** The test is whether the work "advances the practice of producing trustworthy research software with AI" and who benefits "Beyond the applicants themselves". It cannot fund "Work that mainly benefits a private company or individual rather than the research community." Nothing found in this repository shows a research-software user, partner or requirement. A grant to extract GraphScene, finish RagScene or add Studio team features would be the suite's own roadmap under another name.
- **What would be honest (Inference).** A new, bounded output: an openly licensed verification or review workflow, designed with and tried by a named research-software team, with a report of what failed. GraphScene and DevScene would be its tools, not its purpose. TraceScene's idea also meets a need the fund names: "The decisions and reasoning behind generated code are often not recorded". Without such a partner before the deadline, do not apply.
- **Duties.** A public output and "a short note on what you learned". No co-financing was found; funds come "once the paperwork is complete".
- **Fallback.** A second track, up to $200,000 for 9–12 months, opens in 2027. No date yet.

### 3.4 Sentient Foundation, Open Source AGI Grant

- **Status.** Open, "reviewed on a rolling basis. No cohorts, no deadlines" ([page](https://sentient.foundation/grants)).
- **Terms.** The grant track offers "No equity, no lockups, no claim on your work" to "open-source maintainers, researchers, and public-goods builders". The same form feeds an **investment** track, so the applicant must state which one is wanted.
- **Amount.** $42 million is "committed" over both tracks. No grant size is published.
- **Fit.** Its [product requests](https://www.sentient.foundation/product-requests) include "Sandbox for Agents" and "Token and Economic Optimization for Agents", which "should attach to any harness". GraphScene with cost-aware routing, or TraceScene once built, is near that. The wider theme is open models for underserved people, which none of the four addresses (**Inference**).
- **Winners.** None found by name. The foundation is reported to run a crypto token, SENT (**Unverified**, search excerpt). Ask for the grant agreement, payment currency and past recipients before relying on it.
- **Rules on AI-written proposals or code; residence; reporting.** None found on the page. That is not permission.

### 3.5 Awards to a person

| Programme | Status | Amount | Who | Catch |
|---|---|---|---|---|
| [O'Shaughnessy Fellowships and Grants](https://www.osvfellowship.com/) | Closed since 30 April 2026. Reopens **1 January 2027** per an [aggregator](https://opengrants.io/oshaughnessy-ventures-grants/) that traces it to a press release of 16 September 2026 (**Unverified**) | $10,000–100,000, no equity | Adults worldwide, "aimed primarily at individuals"; they keep all IP ([official FAQ](https://help.osv.llc/article/10-faqs)) | Anyone who plans to raise outside investment for a venture-scale company is sent to its venture arm instead (same FAQ), so it sits badly beside fork 03's routes. 11,834 applicants in 2026 (official page). At least 40 hours a week is preferred, though no one must quit a job. Rolling review favours early applications |
| [Emergent Ventures](https://www.mercatus.org/emergent-ventures) | Open, no deadline shown | Not published on the page | Age 13 or over; "worldwide" | Wants ideas to "meaningfully improve society". Quoted: "Emergent Ventures no longer accepts AI-written applications." AI proofreading is allowed |
| [Sequoia Open Source Fellowship](https://sequoiacap.com/oss) | Apply link live; newest fellows shown are from 2024, so activity is unclear | Not on the page | No entity, "location agnostic", nothing owed in return | Wants projects "that have real world adoption" |
| [Cosmos fast grants](https://cosmos-institute.org/fast-grants) | Latest round closed 26 July 2026 | $1,000–10,000, cash and compute | Builders of prototypes | Themes are truth-seeking and autonomy, not developer tools |
| [Mozilla Foundation Fellowship 2027–28](https://grantedai.com/blog/mozilla-foundation-fellowship-125000-december-17-2026) | Letter of intent was due 17 December 2026, 23:59 Pacific: **missed by hours** | $100,000 or $125,000, ten places | Individuals; output openly licensed | All **Unverified** (aggregator). Themes are public interest, not developer tools |

The first two reward an unusual person and a large social claim. A developer library is a poor match to that (**Inference**).

### 3.6 Funds that pay for existing use

| Programme | Status and next date | Amount | Rule that decides it | Recent winners |
|---|---|---|---|---|
| [GitHub Secure Open Source Fund](https://github.com/open-source/github-secure-open-source-fund) | Open, rolling. Session 5 intake closed 24 August 2026; later forms roll on to future sessions | $10,000 cash ($6,000 in the programme, $2,000 at 6 and 12 months), plus $10,000 Azure credits | "Open source first project with demonstrated community traction and adoption"; governance in place before kick-off | Session 4: [50 projects, 71 maintainers, 22 countries](https://github.blog/open-source/maintainers/what-50-open-source-projects-taught-us-about-security-in-the-ai-era/) |
| [Neon Open Source Program](https://neon.com/programs/open-source) | Open, form live | $200,000 or more a year over all projects, six-month terms, through GitHub Sponsors | Judged on popularity, uniqueness and activity. Commercial open source is accepted if the project and community are "substantial" | Not examined |
| [FLOSS/fund](https://floss.fund/faq/) (Zerodha, India) | Open; decided each quarter | $10,000–100,000 | "Very new projects or projects with minimal usage are not considered for the time being." | [April 2026](https://floss.fund/projects/2026/): LibreOffice $100,000; Warpgate $30,000 (repository from 2022, 8,542 stars today). Only $130,000 is listed for 2026 |
| [Alpha-Omega](https://alpha-omega.dev/grants/how-to-apply/) | Next intake **1–31 January 2027**, then April, July, October | Not on the page | "critical open source software"; security work only | Not examined |
| [Sovereign Tech Fund](https://www.sovereign.tech/programs/fund) (Germany) | Open, no deadline shown | Above €50,000 | "Speculative or recently launched projects are not eligible." It must name technologies that depend on it | Not examined |
| [Open Source Endowment](https://endowment.dev/grants) | No application; selection by data, nominations do not affect rank | Up to $5,000 | "only active nonprofit projects without corporate ties or startups behind them" | August 2026: ws, lxml, serde, libexpat, at $2,500 each |

- **GitHub's fund is the nearest of these.** Its [project list](https://github.com/open-source/github-secure-open-source-fund/projects) has an AI group with LangChain, Deep Agents, n8n-MCP, OpenClaw, Cognee and Code-Graph-RAG. Most are large. Caracal has 229 stars today, so the traction bar is not a fixed star count. One case does not show that a project with almost no users would pass (**Inference**).
- GitHub's fund accepts individuals aged 18 or over in a GitHub Sponsors region, and [Romania is one](https://docs.github.com/en/sponsors/getting-started-with-github-sponsors/about-github-sponsors). Cost: 15 hours over three weeks, then two check-ins of 2.5 hours, 20 hours in all.
- **Neon** matters later: it is the one usage-based fund found that says yes to a commercial open-source project, so it would survive a paid Studio.
- FLOSS/fund needs a `funding.json` file and tax papers. Publishing the file is cheap, but the application is public and would fail the quoted rule today.
- **Sovereign Tech's other programmes.** The [Fellowship](https://www.sovereign.tech/programs/fellowship) closed on 6 April 2026. Its freelance option is worldwide, but asks for maintaining or contributing to at least three FOSS projects that meet a prevalence test. [Standards](https://www.sovereign.tech/programs/standards) closed on 19 May 2026. The [EU Sovereign Tech Fund pilot](https://www.sovereign.tech/programs/eu-sovereign-tech-fund) selects "a small cohort of critical projects" from spring 2027, and is for infrastructure, "not individual user-facing applications". No application route is published.

### 3.7 EIC (EU, Horizon Europe)

| | [EIC Accelerator](https://eic.ec.europa.eu/eic-funding-opportunities/eic-accelerator_en) | [EIC Pre-Accelerator](https://eic.ec.europa.eu/eic-funding-opportunities/eic-pre-accelerator_en) |
|---|---|---|
| Next date | Short proposal any time; full proposals 20 January, 17 March, 1 September, 4 November 2027 | Opens 5 May 2027, closes **18 November 2027** |
| Who | SMEs, and natural persons "intending to establish an SME" | Companies only, registered in a "widening" country; **Romania is named** |
| Amount | Grant part up to €2.5 million; grant-only "under certain conditions"; otherwise grant with equity | €500,000–1 million lump sum, up to 2 years. Pays "70 % of eligible cost"; the other 30% from "its own resources" |
| Maturity | TRL 6–8 | TRL 4–6, deep tech |
| Effort | 12-page short form, then up to 20 pages, pitch deck, video, budget, jury interview | Full EU proposal |
| Odds | 38 companies in the [June 2026 round](https://eic.ec.europa.eu/news/38-start-ups-and-smes-secure-eic-support-latest-round-eic-accelerator-2026-06-15_en); 8.6% of full applications per a consultancy (**Unverified**) | Not found |

No AI exclusion was found for either. The obstacle is substance: neither workflow nor tracing libraries are obviously deep tech, and there is no company, team, market evidence or revenue (**Inference**). Much of the Accelerator is **not** non-dilutive, because it blends a grant with equity. The Accelerator's co-financing share was not confirmed. For the Pre-Accelerator, a €500,000 grant implies about €214,000 of own money (**Inference**, arithmetic). A one-person firm with no revenue does not have that.

### 3.8 Other EU calls

Horizon projects pass money to small firms through "cascade" calls. The [December 2026 list](https://cascadefunding.eu/cascade-funding-opportunities-december-2026/) has 12: farming, wood, city energy, mobility, health and similar. None is for a general developer tool. This route means watching the list for a sector pilot, usually as a company (**Inference**).

## 4. Credits, kept apart

Credits lower a bill. They are not income, and they cannot pay the maintainer.

| Programme | Status | What | Position today (Inference) |
|---|---|---|---|
| [Codex for Open Source](https://openai.com/form/codex-for-oss/) | Open, rolling | 6 months of ChatGPT Pro; possible API credits | Can apply. [Terms](https://developers.openai.com/codex/codex-for-oss-terms) weigh repository usage and ecosystem importance: weak |
| [Codex open source fund](https://openai.com/form/codex-open-source-fund/) | Form live, "ongoing" | Up to $25,000 API credits | Can apply, but it is for projects that use Codex CLI and OpenAI models. DevScene is built for Claude Code |
| [Claude for Open Source](https://claude.com/contact-sales/claude-for-oss) | Form live; [terms](https://www.anthropic.com/claude-for-oss-terms) cap it at 10,000 people | 6 months of Claude Ultra | No numeric threshold appears met (for example 200,000 monthly downloads, or 20 outside contributors). The page adds "Don't quite fit? … apply anyway". Automated activity may be discounted |
| [Claude Startups](https://claude.com/programs/startups) | **Closed:** "not accepting new applications right now" | Offers and partner credits | None |
| [Anthropic Defender Advantage Fund](https://claude.com/blog/bringing-claude-mythos-5-to-more-defenders) | Pilot | $35 million in credits, all recipients together | For organisations that secure open-source software: no fit |
| Cloud start-up credits: [AWS](https://aws.amazon.com/startups/credits), [Google](https://cloud.google.com/startup/benefits), [Microsoft](https://www.microsoft.com/en-us/startups) | Open | AWS $1,000, up to $5,000 if self-funded; Google $2,000 at the Start tier; Microsoft up to $5,000 after business verification | Need a start-up profile or a business. Google also asks for plans to seek venture funding |
| [Vercel Open Source Program](https://vercel.com/open-source-program) | **Closed** | $3,600 over 3 years | Project must be hosted on Vercel. Small projects did win: one in the Spring 2026 cohort has 42 stars today |

Cloud credits matter only if a hosted product is chosen. That would reopen a question now left to the maintainer.

Anthropic's 2026 [hackathons](https://claude.com/resources/articles/meet-the-winners-of-our-built-with-opus-4-6-claude-code-hackathon) gave 500 selected people $500 each in API credits. No 2027 edition was found.

## 5. Closed, dormant or not a grant

- **GitHub Accelerator:** the [page](https://accelerator.github.com/) still describes the 2024 cohort, with applications closed on 5 March 2024. It paid $40,000 per project and its theme was AI. No later cohort was found. Treat it as dormant.
- **Mozilla Builders:** the [site](https://builders.mozilla.org/) shows no open call. Mozilla Foundation's Human-Scale AI incubator closed on 20 November 2026 (**Unverified**).
- **Prototype Fund (Germany):** closed on 30 November 2026. Quoted: "As individual developers, you must be residents of Germany" ([page](https://www.prototypefund.de/en/application)). The [Swiss fund](https://prototypefund.opendata.ch) asks for eligibility to work in Switzerland.
- **HeroDevs' [sustainability fund](https://www.herodevs.com/sustainability-fund):** aimed at projects with end-of-life versions to support. No fit.
- **Open Source Pledge:** [member companies](https://opensourcepledge.com/) pay maintainers of software they depend on. There is no application.
- **GitHub Sponsors:** open in Romania, no fee on personal sponsorships. It is a payment rail, not a funder. Yields are in `docs/scene-integration-layer-research/03-open-core-precedents.md` → `## 3.`

## 6. Romanian-run schemes

| Scheme | Live status | Rule that decides it |
|---|---|---|
| Start-Up Nation, second session | Open until **30 December 2026, 20:00** ([StartupCafe](https://startupcafe.ro/?p=111039), secondary) | Ages 18 to under 30; places for older applicants were filled in the first session, and the general places for Bucharest-Ilfov are all taken. Course first, then up to 250,000 lei for a **new** firm, with at least 10% own money ([same site](https://startupcafe.ro/?p=107638)). The [procedure](https://legislatie.just.ro/Public/DetaliiDocument/295748) ties the aid to at least two jobs |
| PoCIDIF Action 2.1, advanced technology | Closed 30 October 2026 ([StartupCafe](https://startupcafe.ro/?p=107622)) | Firms only, large projects |
| Innovation Labs 2027 | Pre-registration to March 2027; hackathon 20–21 March ([StartupCafe](https://startupcafe.ro/inscrieri-2027-studenti-tineri-pre-inregistrare-noua-editie-innovation-labs-111844)) | Mentoring for students and young people. No grant found |

**Does the evidence support "money only comes from outside"? Mostly, with one correction.** Every cash programme found that a Romanian resident can enter now, without founding a firm, is run from outside the country. "Only" is too strong in two ways. Start-Up Nation is real money if the maintainer is under 30, which is not on record. And a Romanian registration is an **advantage** for the EIC Pre-Accelerator: it is Brussels money, but only companies in widening countries can have it, and a company moved to Delaware or Germany could not apply. The 30% own share makes that advantage theoretical today. All **Inference** from the rules cited.

## 7. Ranked

Ranking is **Inference**: first by whether the rules admit the project, then by fit, cash and effort.

### Could be applied to now

| # | Programme | Candidate | Date | Why this place |
|---|---|---|---|---|
| 1 | Spiral | GraphScene now; TraceScene, better, once a prototype exists | No deadline | $100,000 published, individuals funded, no usage rule. Against it: bitcoin-heavy record, and the non-commercial condition |
| 2 | Sentient Foundation, grant track | GraphScene; TraceScene once built | Rolling | Cash, individual maintainers. Award size and recipients unknown |
| 3 | O'Shaughnessy | The person, with one project | From 1 January 2027 (Unverified) | Cash and no entity, but a long shot by volume and theme. Not for someone planning to raise |
| 4 | OpenAI's two programmes | GraphScene, or DevScene if it supports Codex | Rolling | Credits only |
| 5 | Claude for Open Source, exception clause | DevScene | Rolling | Credits only; thresholds unmet |
| 6 | Emergent Ventures | The person | Rolling | Cash; poor theme match |

None of these should be planned on as income. With no deadline at Spiral, a TraceScene prototype first costs nothing but time.

### Need a change first

| # | Programme | Change needed | Candidate | Date |
|---|---|---|---|---|
| 1 | NLnet Restack | (a) grant scope limited to the non-AI part, with use outside agents shown; (b) a proposal written without AI; (c) all granted code, tests, design and documents written by hand, from award; (d) the public GenAI statement | RagScene; GraphScene only with a user outside AI | 3 January or 3 March 2027 |
| 2 | Catalyst Fund, research software | A named research-software team, and a bounded output made for that field | None as it stands; a new verification workflow | **31 December 2026**; larger track in 2027 |
| 3 | GitHub Secure Open Source Fund | Public repository, real outside users, stated governance, a security case | GraphScene, RagScene, or DevScene | Rolling |
| 4 | Neon; FLOSS/fund; Sequoia | Wide use, over some time | Whichever gets used | Rolling |
| 5 | EIC Pre-Accelerator | Romanian company, a deep-tech case, TRL 4–6 evidence, 30% own money | None today | 18 November 2027 |
| 6 | Cloud start-up credits | A company and a hosted product | RagScene, TraceScene | Rolling |

**NLnet turns on 1(c), not on scope.** It suspends, for the granted work, the way the suite is built. A €20,000–50,000 scope written by hand could cost more than the grant pays. If the maintainer will not work that way, NLnet is closed whatever the scope answer. If he will, RagScene's model-free mode is the natural scope, and waiting has a cost: March may be among the last rounds. The January round is 16 days away, but the form is short and a declined proposal can be sent again.

### Ruled out today

| Programme | Rule, quoted from the primary page |
|---|---|
| NLnet Restack, for TraceScene and Studio | "AI-related projects are not within scope — unless they are already widely used throughout society (> 1 million active human users)" |
| NLnet, any call, if the granted work is built with coding agents | "It is not allowed to use generative AI for producing artefacts of any kind, including code, design, and documentation." |
| Spiral, for Studio team features | It funds "open-source, non-commercial projects" |
| Catalyst Fund, for a company or for the suite's own roadmap | "Not LLCs, companies, or other for-profit organisations"; not "Work that mainly benefits a private company or individual rather than the research community" |
| Sovereign Tech Fund | "Speculative or recently launched projects are not eligible." |
| FLOSS/fund, until there is use | "Very new projects or projects with minimal usage are not considered for the time being." |
| Open Source Endowment | "only active nonprofit projects without corporate ties or startups behind them" |
| Alpha-Omega | No single quoted bar; its mission is "critical open source software", and nothing critical depends on the suite (**Inference**) |

## 8. What the rules mean for the suite's decisions

All **Inference**.

- **The single pitch (F4) does not suit grants.** Leading with Studio or DevScene, with the three libraries under it, fails at NLnet (scope), Spiral (non-commercial) and Catalyst (benefit to research, no companies). Each of those funds one bounded open piece of work with its own public use. So a grant should lead with one library or workflow, and name DevScene only as its first user and proof. The single pitch may still be right for equity, which is fork 03's question. The two can run side by side if each application says the other exists. One conflict is documented: O'Shaughnessy redirects people who plan to raise.
- **Selling Studio later does not close these routes, if the library stands alone.** It must be complete and useful without the paid product, and the plan to sell must be disclosed.
- **Open source is an asset here.** Nearly every programme requires it. Closing a product's core would end these routes for that product. NLnet does let firms "keep part of their business model away from free and open source software", if the funded part stands on its own ([FAQ](https://nlnet.nl/restack/faq/)). So paid team features in Studio do not poison an open library beside them.
- **A company is not needed for the early cash routes.** It is needed for the EIC Pre-Accelerator and most cloud credits. Forming one for grants alone is not justified.
- **Extraction comes before most applications.** A repository, a README for outsiders and a first outside user improve every route in §7.
- **AI authorship is now a funding question.** Two funders restrict AI-written applications, and one restricts code. For Spiral and Catalyst no rule was found. Applications should be drafted by the maintainer, not from these files. NLnet allows a proposal to refer to LLM-assisted planning if that is disclosed.

## Open questions

1. Would the maintainer write a granted scope by hand? This decides NLnet, and only he can answer.
2. Who uses, or would use, RagScene or GraphScene outside AI agents? NLnet's scope answers turn on it.
3. Does Spiral accept a library whose maintainer plans to sell a product built on it? The page does not say. How does it pay, and under what terms?
4. Is there a research-software team that wants a verification workflow? Without one, the Catalyst Fund is not an honest fit. What hour and zone does its deadline use, and does its form ask about AI?
5. How much of each package was written by agents? The NLnet form asks for a description, and there is no measured figure.
6. What does a Sentient grant pay, in which currency, under what agreement, and who has received one?
7. What use did the smallest projects in GitHub's fund have when they were chosen?
8. How is a foreign grant or donation to an individual taxed in Romania? Ask an accountant before signing.
9. Start-Up Nation takes applicants under 30 only, and closes on 30 December.
10. Does O'Shaughnessy reopen on 1 January 2027 as reported?

## Fork verdict

Open programmes do exist that a Romanian individual may enter now for cash, but none is a strong fit as the suite stands. **Spiral replaces Sentient as the best open cash application:** it publishes $100,000, funds individuals and names model observability. It wants a non-commercial open project, and only 4 of its 96 tagged grantees are for AI. It suits a TraceScene prototype best, or GraphScene now. **The Catalyst Fund** closes on 31 December 2026 and describes work like DevScene's, but no candidate honestly serves research software today, so it should be skipped unless a research-software team joins first. **NLnet** is more open on scope than first judged: RagScene is likely in scope on conditions, and GraphScene is possible. The ban on AI-written code in funded work is the real barrier, and the budget may be gone by mid-2027. Usage-based funds come after extraction and real users. Grants favour one library, not the single pitch. The maintainer is mostly right that the money is outside Romania; the EIC Pre-Accelerator's advantage for a Romanian company is theoretical without 30% own money. Confidence is high on quoted rules and dates, moderate on fit, and low on Sentient, O'Shaughnessy, Mozilla and how Spiral reads "non-commercial".

## Review response

Review: [`reviews/04-non-dilutive-funding.md`](reviews/04-non-dilutive-funding.md), 2026-12-18. Each finding was checked on the primary page before it was applied.

- **MF1 (Catalyst Fund):** applied, §3.3. Verified. Added: no hour or time zone is given, and the form could not be read. Placed under "need a change first", because no candidate serves research software as it stands.
- **MF2 (Spiral):** applied, §3.2. Verified, including the 92 and 4 tags in the page's script. The non-commercial condition is undefined on the page and is now an open question.
- **MF3 (NLnet scope answers):** applied, §2, §3.1, §7. All quotes verified; the first draft had missed that FAQ section. Added: RagScene's model-free mode cannot be built today, so its match is with the plan, not the code.
- **MF4 (NLnet budget timing):** applied, §3.1 and §7. "March is more realistic" is withdrawn.
- **SF1 (Start-Up Nation):** applied, §6. Link and Bucharest-Ilfov wording corrected; the 10% own share now cites the page that states it.
- **SF2 (Pre-Accelerator 30%):** applied, §3.7, §6, §7.
- **SF3 (work before the decision):** applied, §3.1, with the FAQ's two limits. The stronger "ineligible" answer is quoted.
- **SF4 (O'Shaughnessy sources):** applied, §3.5. Only the reopening date stays Unverified.
- **SF5 (Neon):** applied, §3.6.
- **SF6 (GitHub timing and hours):** applied, §3.6.
- **SF7 (counts and verdict):** applied, §1 and verdict. "Good fit" is still refused, with the reason given per programme.
- **SF8 (F4):** applied, §8.
- **NtH1 (HeroDevs):** applied in part, §5. The aggregator's amounts are left out, as the fund's own page was read and does not show them.
- **NtH2 (public GenAI statement):** applied, §3.1 and §7.
- **NtH3 (session date question):** applied.
- **Length:** the revision is over the brief's 4 500 words, because of the two added programmes and the per-candidate NLnet test.
