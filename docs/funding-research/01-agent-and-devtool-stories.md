# Funding research — How AI and agent developer tools got their money

**Who reads this:** the maintainer, and the author of fork 05. **It owns:** how fourteen AI, agent and developer-tool companies won their first outside money and the round that changed them, their state on that date, how each earns now, and cases that declined, failed to raise or closed. **It does not own:** infrastructure and regional companies (fork 02), what investors require today (fork 03), money without equity (fork 04), the plan (fork 05), or n8n's licence, prices, rounds and revenue (`docs/scene-integration-layer-research/13-n8n-precedent.md`, "fork 13" below).

## How this was researched

- **Date and route.** 2026-12-18. Web searches, then pages downloaded and read: founder and funder posts, interviews, YC pages, pricing pages, news reports. GitHub star counts near a round come from Internet Archive captures, with the capture date.
- **Scope changes.** Rulings F1 and F4 (`_brief.md`) arrived during the work. The neighbour slots went to comparables of GraphScene, RagScene, TraceScene and Studio; Paradev stays as the one orchestrator. SageOx was added in revision to test F4, and Graphify and Herdr to test the claim about solo founders.
- **Statements.** **Documented** means a page I opened states it; a linked sentence with no label is Documented. A founder's account of his own round is Documented as his statement, not as checked fact. **Inference** is mine. **Unverified** means secondary only, seen only in a search excerpt, or disputed.
- **Searched without result:** how Benchmark met LangChain's founder; how Menlo chose OpenHands; how Greylock first reached LlamaIndex's founder; how OSS Capital met Plane; how 42CAP met Qdrant; Moss's YC application; n8n's revenue before its Series B; how Canaan met SageOx.
- **Candidates not profiled:** Arize Phoenix was not researched. Chroma has one line in `§4.3`.

---

## 1. The named companies

### 1.1 LangChain (LangGraph, LangSmith)

**Relevance: close.** LangGraph is GraphScene's nearest large competitor. LangSmith is TraceScene's.

**First money: $10M seed, led by Benchmark, announced April 2023.**
- **Founders.** Harrison Chase, joined by Ankush Gola as the project grew. Chase was a machine-learning engineer at Robust Intelligence. He ["knew I was going to leave my previous job"](https://www.latent.space/p/langchain) and was looking for what came next.
- **Company.** Formed in [January](https://www.latent.space/p/langchain) or [February 2023](https://blog.langchain.com/three-years-langchain); sources differ.
- **Product.** One Python package, [about 800 lines, "a side project"](https://blog.langchain.com/three-years-langchain), released 24 October 2022. No paid product: LangSmith's beta came that summer.
- **Traction.** [1,410 stars on 29 December 2022](http://web.archive.org/web/20221229190052/https://github.com/hwchase17/langchain). At the announcement, [over 20K stars, 10K Discord members and 350 contributors](https://www.langchain.com/blog/announcing-our-10m-seed-round-led-by-benchmark).
- **Contact and reason.** No evidence found.
- **Paid the founder before:** his job.

**The round that changed it: $25M Series A, led by Sequoia.** Announced in February 2024 [together with LangSmith's general availability](https://www.langchain.com/blog/langsmith-ga), which had over 80K signups.

**Earns today.** LangSmith: [$39 per seat plus metered usage](https://www.langchain.com/pricing), including agent deployment billed partly by uptime. Self-hosting is an [add-on to the Enterprise plan](https://docs.langchain.com/langsmith/self-hosted). The libraries are free.

### 1.2 n8n (only what fork 13 lacks)

**Relevance: adjacent;** close if GraphScene gains automation nodes (ruling F2).

**First money: $1.5M seed, March 2020, co-led by Sequoia and firstminute.**
- **Contact: inbound.** n8n [came to both firms' attention](https://techcrunch.com/2020/03/13/n8n-a-fair-code-workflow-automation-platform-raises-seed-from-sequoia-as-vc-firm-steps-up-in-europe) through a short Hacker News post and a Product Hunt listing. The founder's later words: ["I didn't reach out to any investors. I didn't build a pitch deck."](https://www.the-ai-corner.com/p/n8n-jan-oberhauser-5-2b-lessons-slush-2026)
- **He turned down Y Combinator.** He did not want to leave Berlin, where he had a young family, nor to incorporate in Delaware (same TechCrunch article).
- **State.** One founder, with a previous start-up behind him. The product had been public for five months, self-hosted, with no paid version. [6,016 stars on 24 January 2020](http://web.archive.org/web/20200124132531/https://github.com/n8n-io/n8n), seven weeks before the announcement.
- **Paid him before:** part-time work; n8n was a "side hustle" (same article).
- **What was promised.** A SaaS version "next month", then consulting and support, then licence fees for larger users.

**Fork 13's open question 2, half answered.** [n8n.cloud Early Access](http://web.archive.org/web/2021/https://medium.com/n8n-io/december-updates-2a61dc998349) launched in December 2020, about nine months after the seed (the year is from a search excerpt, **Unverified**). No revenue figure before the Series B was found.

**What nodes and integrations did for the funding case.**
- No investor was found saying that nodes decided a round. By the Series A in April 2021, the press case rested on them: [over 200 integrated applications, 16,000 community members, 16 staff](https://techcrunch.com/2021/04/26/n8n-raises-12m-for-its-fair-code-approach-to-low-code-workflow-automation/).
- Many came from outside. One early user wrote "dozens of integrations" unpaid, and was [hired once the seed closed](https://felicis.com/blog/how-jan-oberhauser-and-n8n-became-essential-to-the-ai-revolution).
- **Inference:** the nodes were the growth engine, giving each user a reason to arrive and something small to contribute. A GraphScene node catalogue would help a funding case only if outsiders write it.

### 1.3 OpenHands (All Hands AI)

**Relevance: close to DevScene and to Studio's team features.**

**First money: $5M seed, led by Menlo Ventures, announced 5 September 2024.**
- **Founders.** Three maintainers who [met in the project](https://openhands.dev/blog/openhands-from-readme-to-open-source-movement): Robert Brennan (ex-Google, then start-up executive roles), Graham Neubig (Carnegie Mellon professor) and Xingyao Wang (who [interrupted his PhD](https://techcrunch.com/2024/09/05/all-hands-ai-raises-5m-to-build-open-source-agents-for-developers/)). None of them started the repository: Junyang Lin and Binyuan Hui did, and kept their jobs.
- **Contact: inbound, very early.** "VCs started reaching out to us within a week or two of things starting to take off" ([Brennan](https://openhands.dev/blog/openhands-from-readme-to-open-source-movement)). The company idea came from them.
- **Product.** Open source, about six months old, no revenue. It began in March 2024 as a README.
- **Traction.** [3,747 stars on 26 March 2024](http://web.archive.org/web/20240326011853/https://github.com/OpenDevin/OpenDevin), about when investors first wrote; [over 30,000 and 150 contributors](https://techcrunch.com/2024/09/05/all-hands-ai-raises-5m-to-build-open-source-agents-for-developers/) at the announcement.
- **What decided it.** Pillar, a participant: ["the largest open source community developing coding agents"](https://www.openhands.dev/blog/press-release-all-hands-announces-5m-to-scale-ai-agent-for-software-development).
- **What was promised.** Closed-source enterprise features, later.

**Series A: $18.8M, led by Madrona, November 2025.** At [over 65,000 stars and 3 million downloads](https://openhands.dev/blog/weve-just-raised-18-8m-to-build-the-open-standard-for-autonomous-software-development).

**Earns today.** The price page sells only self-hosted plans: [Teams, $500 a month for 10 users with the customer's own model key](https://openhands.dev/pricing), and Enterprise. A hosted [OpenHands Cloud](https://docs.openhands.dev/openhands/usage/cloud/openhands-cloud) is still documented; it was the [paid version in late 2025](https://oss-startup-podcast.launchnotes.io/announcements/ann_WgWU9Dl5tpSDh). What each brings in is not published.

### 1.4 Pydantic (Logfire)

**Relevance: close to TraceScene;** the clearest case of one maintainer funded on a library.

**First money: $4.7M seed, led by Sequoia, announced 16 February 2023.**
- **Founder.** Samuel Colvin, alone, in London. He had [run a start-up before](https://sequoiacap.com/article/bending-the-arc-founders-share-their-journeys).
- **Contact: inbound.** "Sequoia wonderfully reached out to me. It wasn't a company before that. It was just me working on it. And so I started the company as I got the seed round" ([interview](https://softwareengineeringdaily.com/wp-content/uploads/2025/11/SED18883-Pydantic-AI.txt)).
- **Product.** A free library begun in 2017, with [over 40M downloads a month](https://pydantic.dev/articles/company-announcement.md). No product to sell: he promised "cloud services" without saying which.
- **Paid him before.** Full time from March 2022 on [savings and corporate sponsorship, including GitHub, AWS and Salesforce](https://techcrunch.com/2023/02/16/sequoia-backs-open-source-data-validation-framework-pydantic-to-commercialize-with-cloud-services/). Sponsorship was the bridge, not the business.
- **What decided it.** Sequoia's post cites developer experience and downloads, no single reason.

**Series A: $12.5M, led by Sequoia again, October 2024,** with the launch of Logfire. Colvin: they used the library to ["cash-in on our credibility and our brand name"](https://techcrunch.com/2024/10/01/sequoia-backs-pydantic-to-expand-beyond-its-open-source-data-validation-framework) and sell a different product.

**Earns today.** [Logfire plans at $49 and $249 a month plus metered records](https://pydantic.dev/pricing); Enterprise can be cloud, dedicated or self-hosted. Mostly hosted SaaS priced on data.

### 1.5 Lovable (GPT Engineer)

**Relevance: contrast.** An open-source hit turned into a closed consumer product.

**First money: $7.5M pre-seed, led by Hummingbird and byFounders, announced October 2024.**
- **Founders.** Anton Osika and Fabian Hedin, Stockholm. Osika was co-founder and CTO of Depict, a YC-backed start-up that had raised about $20M ([secondary](https://thomasyeddou.substack.com/p/100m-arr-in-8-months)).
- **Contact: before the company.** ["Hummingbird met Anton Osika in May 2023, before Lovable existed. We instantly had conviction that he was a special founder"](https://www.vestbee.com/blog/articles/lovable-raises-200-m).
- **Date.** byFounders lists its investment as [November 2023](https://www.byfounders.vc/portfolio/lovable), so part of the money came about a year before the announcement (Inference).
- **Product then.** A command-line tool with [46,427 stars on 6 December 2023](http://web.archive.org/web/20231206050537/https://github.com/AntonOsika/gpt-engineer), weeks after byFounders' listed date. At the announcement, a newly launched web product. He [declined YC for Lovable](https://thomasyeddou.substack.com/p/100m-arr-in-8-months), to avoid more dilution (secondary).

**The round that changed it: $15M, led by Creandum, February 2025,** [three months after the relaunch](https://lovable.dev/blog/fundraise-series-a-announcement), at a self-reported $17M ARR and 30,000 paying customers. Revenue decided this one (Inference).

**Earns today.** [Subscriptions with credits](https://lovable.dev/pricing) that pay for building, hosting and AI use.

### 1.6 ElevenLabs

**Relevance: contrast.** A model company, included for a European pre-seed without open source.

**First money: $2M pre-seed, led by Credo Ventures with Concept Ventures, announced 23 January 2023.**
- **Founders.** Two school friends from Poland, based in London: Piotr Dabkowski (ex-Google) and Mati Staniszewski (ex-Palantir). Both [quit and lived on savings](https://cc.cz/na-zacatku-byl-spatny-polsky-dabing-dnes-je-to-raketa-na-niz-muze-ceske-credo-vydelat-miliardy/).
- **Product.** A model in private testing; the [public beta opened with the announcement](https://elevenlabs.io/blog/elevenlabs-raises-2m-pre-seed-and-announces-ai-speech-platform-promising-to-revolutionize-audio-storytelling/). No revenue is mentioned.
- **Outbound, mostly refused.** Summaries of his 20VC interview say [30 to 50 investors were approached and most declined](https://videohighlight.com/v/whVdDLtkiKs), that a US accelerator's offer was refused, and that the round was priced at $9M post-money (**Unverified**: summaries, not the recording).
- **What worked: a referral by fit.** Later-stage funds in London saw Central European founders and told Credo ["You should look at these guys."](https://vestbee.com/blog/articles/credo-ventures-interview-on-backing-cee-s-biggest-breakouts) Credo could not fully check the technology. It says the geography, the team and the technology all fitted.

**The round that changed it: Series A, June 2023,** with a16z and Sequoia among the investors, [five months after the launch](https://cc.cz/na-zacatku-byl-spatny-polsky-dabing-dnes-je-to-raketa-na-niz-muze-ceske-credo-vydelat-miliardy/).

**Earns today.** [Credit subscriptions](https://elevenlabs.io/pricing) and enterprise contracts for its own models: usage of a model.

### 1.7 Moss (YC F25)

**Relevance: adjacent to RagScene.** This is the retrieval runtime at moss.dev (GitHub `usemoss`), as "YC F25" settles.

**First money: Y Combinator, autumn 2025.**
- **Founders.** Sri Raghu Malireddi (machine-learning lead at Grammarly and Microsoft) and Harsha Nalluru (second name seen only in a search excerpt, **Unverified**). The team had [known each other for over eight years](https://www.ycombinator.com/companies/moss).
- **Contact: an application.** What they showed YC is not published. The main public repository was [created on 4 October 2025](https://github.com/usemoss/moss), so open-source traction did not get them in (Inference). It still had only [132 stars on 19 March 2026](http://web.archive.org/web/20260319042248/https://github.com/usemoss/moss).
- **State at the YC launch post.** [Six enterprise design partners, three paying customers](https://www.ycombinator.com/companies/moss). Self-reported.
- **Terms.** Not published. YC's standard deal is [$125,000 for 7%, plus $375,000 on an uncapped MFN SAFE](https://www.ycombinator.com/deal).

**Earns today.** [Plans from $0 to $200 a month plus usage](https://www.moss.dev/pricing), and metered inference on its own model. Hosting and model usage. The [released SDKs carry a source-available licence](https://github.com/usemoss/moss) that forbids competing products.

---

## 2. Closest comparables

### 2.1 CrewAI — agent orchestration (GraphScene)

**First money: an "inception round" led by boldstart; [first cheque 1 March 2024](https://boldstart.vc/companies/crewai).**
- **Founder.** João Moura, alone at the start, from Brazil. Director of AI engineering at Clearbit, recently bought by HubSpot. He had [founded start-ups before](https://techcrunch.com/2024/10/22/crewai-uses-third-party-models-to-automate-business-tasks).
- **Product.** A framework made for his own use, [released in November 2023](https://www.insightpartners.com/ideas/crewai-scaleup-ai-story/). It had [4,481 stars on 14 January 2024](http://web.archive.org/web/20240114180620/https://github.com/joaomdmoura/crewai). No paid product.
- **Contact: warm introduction.** ["Thanks to Amit Vasudev, cofounder of Clearbit"](https://boldstart.vc/?p=2198), his former employer.
- **What decided it.** Not the popularity of agents ("they were not at the time"), but "a clear and compelling market vision", and that he "was building / shipping extremely fast" (same page).
- **What made it a company.** [Large firms asked for help running it in production](https://www.insightpartners.com/ideas/crewai-scaleup-ai-story/). A co-founder, Rob Bailey, joined.

**Series A, led by Insight, October 2024;** $18M in total across both rounds. At [over 20K stars](https://www.insightpartners.com/ideas/behind-the-investment-crewai/) and, by Insight's account, 150 enterprise customers within six months.

**Earns today.** [Enterprise contracts](https://www.crewai.com/pricing): governance (SSO, roles, policies), on CrewAI's cloud, the customer's cloud or the customer's machines. Plans are sized by workflow executions, with overage. Training and engineers are sold beside it. The split is not published.

### 2.2 LlamaIndex — retrieval (RagScene)

**First money: $8.5M seed, led by Greylock, announced 6 June 2023.**
- **Founder.** Jerry Liu began alone, after hours, as an engineering manager at Robust Intelligence. Simon Suo, a former Uber colleague, joined two months in. Liu [left his job in early March 2023](https://www.latent.space/p/llamaindex).
- **Product.** GPT Index, an open library from November 2022. [7,887 stars on 22 March 2023](http://web.archive.org/web/20230322102942/https://github.com/jerryjliu/llama_index); [16K stars and 200K monthly downloads](https://llamaindex.ai/blog/building-the-data-framework-for-llms-bca068e89e0e) at the announcement. No revenue.
- **Contact: many investors wrote first; Greylock's own route is not stated.** ["A lot of investors were kind of reaching out around like December, January, February"](https://www.latent.space/p/llamaindex). The raise itself took "a week or like three days".
- **What decided it.** Greylock's customers all needed to connect models to company data, and ["this realization led us to meet Jerry Liu and Simon Suo"](https://greylock.com/portfolio-news/the-data-framework-for-llms/).
- **What was promised.** An ["enterprise solution"](https://techcrunch.com/2023/06/06/llamaindex-adds-private-data-to-large-language-models/) on top of the library.

**Earns today, not from the library.** [LlamaParse](https://www.llamaindex.ai/pricing) sells document parsing by the page, $0 to $500 a month in credits. **Inference:** even a leading retrieval library had to find something else to sell.

### 2.3 Qdrant — retrieval (RagScene)

**First money: €2M pre-seed, 42CAP and IBB Ventures, January 2022.**
- **Founders.** Two, in Berlin. Andrey Vasnetsov, who had [led search at a Russian bank](https://www.ibbventures.de/news/qdrant-financing), [learned Rust and wrote the first version in his spare time](https://www.unusual.vc/why-we-led-qdrants-7-5m-seed-round) beside a full-time job. André Zayarni had been product and technology chief at a job-matching company.
- **Product.** On GitHub first; [the company was formed after developers responded](https://qdrant.tech/about-us), in October 2021, three months before the round was announced. [754 stars on 11 January 2022](http://web.archive.org/web/20220111215356/https://github.com/qdrant/qdrant), the day before.
- **What was promised.** An open core under Apache 2.0 with paid enterprise features ([announcement](https://www.ibbventures.de/news/qdrant-financing)).
- **Contact.** No evidence found. IBB Ventures is a Berlin public fund, part-financed by the EU's regional fund, that invests in Berlin companies (same page).

**The round that changed it: $7.5M seed, led by Unusual Ventures, April 2023.** Qdrant Cloud had opened in February and [ran over 1,000 clusters](https://www.unusual.vc/why-we-led-qdrants-7-5m-seed-round). Unlike the others, this was prepared: ["the better part of a month" on the deck, a first term sheet two days after sending it, over 20 funds interested](https://techcrunch.com/2023/04/19/qdrant-an-open-source-vector-database-startup-wants-to-help-ai-developers-leverage-unstructured-data/).

**Earns today.** [Managed cloud](https://qdrant.tech/pricing/), plus hybrid and private versions on the customer's own infrastructure. Mainly hosting (Inference).

### 2.4 Langfuse — agent tracing (TraceScene)

**First money: Y Combinator W23, on another product.** Three founders from Berlin were accepted in November 2022 with [a billing tool that had first customers](https://langfuse.com/handbook/chapters/story). They [dropped it during the programme](https://posthog.com/spotlight/startup-langfuse).

**The round that changed it: $4M seed, Lightspeed and La Famiglia with YC, September 2023** ([handbook](https://langfuse.com/handbook/chapters/story); announced in November).
- **Product.** A few months old, opened to the public in July and August 2023. Its first customers were YC batch-mates. It reached [1,000 stars only in October](https://langfuse.com/handbook/chapters/story), so it raised below that.
- **Contact: a five-year relationship.** Lightspeed's partner ["first met Marc and Max 5 years back in Munich's founders scene"](https://www.lsvp.com/stories/building-with-langfuse-observability-analytics-for-llm-applications.md).
- **What decided it.** The fund already held a thesis: the new stack needs "an independent third-party middleware" (same post).

**What followed.** ClickHouse [bought Langfuse on 16 January 2026](https://langfuse.com/handbook/chapters/story). The founders say they held Series A term sheets at the time.

**Earns today.** [Hosted plans from $29 to $2,499 a month](https://langfuse.com/pricing) plus metered data. A paid licence covers a few security features for self-hosters. Almost everything else has been [MIT since June 2025](https://langfuse.com/handbook/chapters/story). Mainly hosting (Inference).

### 2.5 Plane — team project board (Studio team features)

**First money found: $4M seed, OSS Capital alone, November 2023.**
- **Founders.** Two brothers, Vamsi and Vihar Kurama, in India with a Delaware company. Plane began as [an internal tool at Vamsi's consulting firm](https://plane.so/blog/plane-raises-4m-seed).
- **Product.** An open-source Jira alternative under AGPL, live for about a year, in public alpha. [18,377 stars on 24 November 2023](http://web.archive.org/web/20231124113341/https://github.com/makeplane/plane). The paid plan was still being worked out.
- **Contact.** No evidence found. OSS Capital invests only in commercial open source.
- **What decided it.** Publicly, the top GitHub position in its category and a disliked incumbent: products ["customers can't wait to drop like hot potatoes"](https://plane.so/blog/plane-raises-4m-seed).
- **What was promised.** A hosted plan, and [enterprise features for self-hosters](https://techcrunch.com/2023/11/28/plane-takes-on-jira-with-open-source-project-management-tools-for-software-teams/).

**Earns today.** [Per seat](https://plane.so/pricing), with cloud and self-hosted sold side by side. The [paid self-hosted edition](https://docs.plane.so/self-hosting/editions-and-versions) adds governance and compliance to the AGPL one. The split is not published. Plane is a web application with a wide market, not a desktop board for one harness.

### 2.6 Paradev, formerly Superset — coding-agent desktop app (contrast; Studio)

**First money: Y Combinator, spring 2026; then an $11.5M seed led by Union Square Ventures, [July 2026](https://superset.sh/team).**
- **Founders.** Three former CTOs of YC companies, San Francisco.
- **Product.** Built at [a hackathon held at YC's office in November 2025](https://superset.sh/team); open-sourced in December; over 10,000 stars by April 2026.
- **Contact: an application,** from people already inside the network (Inference).
- **Earns today.** [$20 per user a month](https://superset.sh/pricing), now including hours of cloud workspace, so seats bundled with compute. The code is [MIT today](https://raw.githubusercontent.com/superset-sh/superset/main/LICENSE.md).
- **Why it matters.** This is Studio's funded competitor.

### 2.7 SageOx — shared team context for people and agents (Studio; the F4 shape)

**First money found: $15M seed, led by Canaan, [6 May 2026](https://sageox.ai/blog/sageox-raises-15m-seed-round).**
- **Founders.** Three, in Seattle: Ajit Banerjee (early AWS EC2 engineer; founded XetHub, bought by Hugging Face), Ryan Snodgrass (one of Amazon's first engineers) and Milkana Brace (sold a start-up to Remitly, then ran product there). Company [founded in 2026](https://www.thesaasnews.com/news/sageox-raises-15m-seed/) (secondary).
- **Product.** A hosted team memory for people and coding agents, reached through a desktop app and an [MIT command-line tool](https://github.com/sageox/ox) whose repository dates from 12 February 2026. "Early design partners"; no revenue mentioned.
- **Traction.** [35 stars on 2 June 2026](http://web.archive.org/web/20260602035839/https://github.com/sageox/ox), a month after the round. Open-source adoption did not win this.
- **Contact, terms, pay before it.** No evidence found beyond amount and lead. Two local funds joined.
- **What decided it.** Not published. **Inference:** the founders' records, and a thesis about a "new systems layer".
- **Earns today.** [Every feature is free](https://sageox.ai/pricing). It sells onboarding, training, custom integrations and enterprise controls at negotiated prices: services and enterprise contracts.

### 2.8 Two solo founders from 2026

- **Herdr**, an agent runtime by one founder in Ankara: terms and traction are in fork 03 (`03-investor-requirements.md` → `§3.1`). What matters here: [four months before joining YC he was looking for a job](https://herdr.dev/blog/herdr-is-joining-y-combinator/), and his [YC profile](https://www.ycombinator.com/companies/herdr) names no earlier company. The repository had [22,327 stars on 29 July 2026](http://web.archive.org/web/20260729185431/https://github.com/ogulcancelik/herdr), before the seed.
- **Graphify**, a code graph for coding agents. Safi Shamsi wrote it alone over a weekend; the [repository](https://github.com/Graphify-Labs/graphify) dates from 3 April 2026. It had [42,134 stars on 4 May](http://web.archive.org/web/20260504085046/https://github.com/safishamsi/graphify/) and [99,623 on 31 July](http://web.archive.org/web/20260731182754/https://github.com/Graphify-Labs/graphify). [YC Summer 2026](https://www.ycombinator.com/companies/graphify-labs) took him without a co-founder, after [pressing him on "whether one person could ship it"](http://web.archive.org/web/2026/https://techfundingnews.com/he-built-an-open-source-tool-ai-coding-assistants-couldnt-ignore/). No earlier company is mentioned. The paid product is a self-hosted enterprise layer, at design-partner stage. No round after YC was found.

---

## 3. Those that did not raise, or that raised and stopped

| Case | What happened | Informs |
|---|---|---|
| **Sidekiq** (Ruby job-processing library, one founder) — **chose not to raise** | Open source from early 2012; paid Pro features came after a commercial licence alone "didn't sell very well". By [a later interview](https://www.startupsfortherestofus.com/episodes/episode-661-millions-in-revenue-as-a-one-person-software-company), millions a year, 2,000 customers, no employees. He rejects "a venture capital need for growth at all costs". Self-reported; another decade, and not AI | GraphScene and the other libraries |
| **pi** (coding agent, one maintainer, Austria) — **declined his own round** | [Funds sent term sheets](https://mariozechner.at/posts/2026-04-08-ive-sold-out) after a popular product was built on it. With a small child, he did not want to run a company. He took the project into a friend's funded start-up, for shares; the core stays MIT | All |
| **Subtl.ai** (company-document retrieval, India) — **failed to raise** | [About $200K](https://inc42.com/buzz/genai-startup-subtl-ai-shuts-shop-after-failing-to-raise-funds) from angels, then no round; closed July 2025. It sold a closed product to unrelated industries. The founder [blames lack of focus first](https://analyticsindiamag.com/ai-startups/subtl-ai-collapse-exposes-cracks-in-indias-ai-scene/), then investors who never committed. Press accounts | RagScene, weakly |
| **TensorZero** (open-source model gateway and observability, two founders) — **raised, then stopped** | $7.3M in 2024. "We raised most of the capital before we had any traction… millions in the bank before we had even published the open-source repository… based on the team's background + vision" ([CEO](https://hn.algolia.com/api/v1/items/48516504)). That background: [one ex-product chief of a finance project with over $1B under management, one Carnegie Mellon PhD in reinforcement learning, both with Stanford degrees](https://www.tensorzero.com/blog/tensorzero-raises-7-3m-seed-round-to-build-an-open-source-stack-for-industrial-grade-llm-applications/). Closed June 2026 with under half spent, the rest returned. Of "many factors" he picks one: "an open-source company has to find product market fit twice: first for the OSS project and again for a commercial product" | TraceScene, and every library |
| **Vibe Kanban** (open-source agent board, by bloop, a YC company) — **raised, then stopped** | [Closed April 2026](https://vibekanban.com/blog/shutdown). "Thousands of software engineers" used it daily, "but the vast majority are free users". It had paid subscriptions, which were refunded | Studio |

**Bruno: refused, then raised.** The maintainer of this desktop API client [turned down eight approaches in late 2023](http://web.archive.org/web/20241108180717/https://www.usebruno.com/blog/bootstrapping) ("An API client is not venture scale") to live on a paid edition. The repository had [9,406 stars on 16 December 2023](http://web.archive.org/web/20231216054338/https://github.com/usebruno/bruno). About August 2025 he [raised $3M](https://blog.usebruno.com/the-funding-announcement-we-never-made) after talking to several investors, choosing Silverton Partners. By then he had a co-founder, Ryan Reynolds. For Studio: a local-first desktop tool sold a paid edition first and chose its investor later.

Also seen:
- **Helicone**, open-source tracing, was [bought by Mintlify](https://www.mintlify.com/blog/mintlify-acquires-helicone) in March 2026 and its team moved to other work.
- **DAGWorks**, whose library Burr builds agents as state machines, is very close to GraphScene. YC lists it as [acquired](https://www.ycombinator.com/companies/dagworks-inc); buyer and price were not found. Burr is [in the Apache incubator](https://github.com/apache/burr).

---

## 4. Comparison

### 4.1 State at the first outside money

"Before" and "after" are relative to the announcement, unless a cheque date is known. Announcements can trail the money by months, so "at" figures may flatter the state when investors decided.

| Company | Founders | Company before the money? | Dated public traction | Revenue | First contact | Informs |
|---|---|---|---|---|---|---|
| LangChain | 2, started by 1 | Months | Before: 1.4K stars, 2022-12-29. At: 20K, 2023-04 | None | Not found | GraphScene, TraceScene |
| n8n | 1 | Not found | Before: 6.0K, 2020-01-24 | None | Inbound, after Hacker News and Product Hunt | GraphScene with nodes |
| OpenHands | 3, met in the project | Months | Before: 3.7K, 2024-03-26. At: 30K, 2024-09 | None | Inbound within two weeks | Studio |
| Pydantic | 1 | No | At: 40M downloads a month, 2023-02 | Sponsorship only | Inbound | TraceScene |
| Lovable | 2 | Same month | **After** the first cheque: 46K, 2023-12-06 | None mentioned | Funder knew him already | Contrast |
| ElevenLabs | 2 | Yes | None public | None mentioned | Outbound, then referral | Contrast |
| Moss | 2 | Yes, founded 2024 | Repository opened during YC. **After:** 132, 2026-03-19 | 3 paying customers by the launch post | Application | RagScene |
| CrewAI | 1, then 2 | About two months | Before: 4.5K, 2024-01-14 | None mentioned | Introduction by ex-employer's founder | GraphScene |
| LlamaIndex | 1, then 2 | About the same time | Before: 7.9K, 2023-03-22. At: 16K, 2023-06 | None mentioned | Inbound interest; Greylock's route not found | RagScene |
| Qdrant | 2 | Three months | Before, by a day: 754, 2022-01-11 | None mentioned | Not found | RagScene |
| Langfuse (YC) | 3 | Yes, founded 2022 | None public | First customers, on another product | Application | TraceScene |
| Langfuse (seed) | 3 | Yes | At: under 1K, 2023-09 | First customers | Five-year acquaintance | TraceScene |
| Plane | 2 | One year | **After,** by days: 18K, 2023-11-24 | None mentioned | Not found | Studio |
| Paradev (YC) | 3 | Not found | Around: 10K, 2026-04 | Not found | Application | Studio |
| SageOx | 3 | Months | **After:** 35, 2026-06-02 | None mentioned | Not found | Studio, F4 |
| TensorZero | 2 | Yes | None: most money came before the repository | None | Not found | TraceScene |
| Graphify (YC) | 1 | Founded 2026 | Near: 42K, 2026-05-04; YC's decision date not found | None mentioned | Application | RagScene, GraphScene |

### 4.2 Who earns without selling cloud compute

| Way of earning | Companies |
|---|---|
| **Team controls, self-hosted and hosted both offered; split unpublished** | OpenHands (only self-hosted on its price page, cloud still documented), Plane (per seat), CrewAI (contracts metered by executions), n8n (fork 13 → `## 2.`) |
| **Hosted SaaS priced on seats or data; self-hosting for enterprise** | LangSmith, Logfire, Langfuse. LangSmith and Logfire also sell some compute |
| **Hosting or metered processing is the product** | Qdrant (with versions on the customer's side), LlamaIndex, Moss |
| **Model use** | ElevenLabs; Lovable (with hosting) |
| **Seats bundled with compute** | Paradev |
| **Services and enterprise contracts** | SageOx |
| **Paid features in a package the customer runs** | Sidekiq, Bruno. The only two here shown earning this way, by their founders' word |

So not all of them live on cloud compute. But self-hosted team controls are **offered** by OpenHands, Plane and CrewAI, and none is shown to live on them. The funded retrieval and tracing companies sell mainly things they run themselves (Inference, from price pages).

### 4.3 What the cases share

**Survivorship first.** The funded cases were chosen because they raised. They say what winners looked like, not the odds. Most raised in the 2022–2024 rush into language-model tools; Liu himself calls the interest "pretty unusual given the… hype wave".

All Inference from the table:

1. **Revenue was rarely there; something else stood in for it.** Four stand-ins appear: public adoption (LangChain, n8n, OpenHands, Pydantic, LlamaIndex, Plane, Graphify), an existing relationship (Lovable, Langfuse, CrewAI), a referral by fit (ElevenLabs), or **the team's record alone** (TensorZero, and probably SageOx). Chroma's [pre-seed in May 2022](https://trychroma.com/blog/seed), long before its 2023 launch, also came before a public product. The exceptions with customers are Moss and Langfuse.
2. **Inbound followed a public launch.** For n8n, OpenHands and LlamaIndex, investors wrote within weeks or months of a launch that travelled. No unsolicited approach to a quiet repository was found.
3. **Stars are not a bar.** Qdrant's 754 is the lowest count found before a round, not the lowest bar: other rounds had none. The less public evidence there was, the more the round rested on the team, a relationship or an accelerator.
4. **What funded solo founders shared was adoption, not a prior company.** n8n, Pydantic and CrewAI's founder had each started something before. Herdr's and Graphify's had no earlier company on record. All five had thousands of stars or millions of downloads first, and the two without a prior company had the most stars, within months. Those two are also the 2026 cases, so the bar looks higher now, not lower. No solo founder was found who raised on a record or a pitch alone.
5. **The company came late.** Pydantic, LlamaIndex, CrewAI and Qdrant formed it around the round or shortly before. Having none today is not the obstacle.
6. **Full time was the price.** Lead founders whose status is documented had left their jobs, or left around the round.
7. **Funders paid for a later commercial product, not for the library.** Pydantic and LlamaIndex ended up selling something other than the library that made them known. This is TensorZero's "twice".
8. **Being outside the US was workable.** Six started in Berlin, Stockholm or London. Two turned YC down, and one refused another US accelerator. Those cities have active funds; Herdr, from Ankara, shows that a founder outside such hubs can raise, on very high adoption.

### 4.4 What this says per candidate

All Inference.

- **GraphScene.** CrewAI, LangChain and n8n show that the category can be funded, and that it is taken, by companies with three to seven years of adoption. A launch needs a reason to exist beside LangGraph that a stranger grasps in one line. Sidekiq shows a library can feed one person without investors, once many companies depend on it.
- **RagScene.** What earns is hosting (Qdrant, Moss) or document processing (LlamaIndex), not a retrieval library. This is the weakest fit with a free, self-hosted library. Subtl.ai adds little: it was a closed product that lacked focus.
- **TraceScene.** The clearest buyer need and the most crowded ground. Langfuse and Helicone were bought and TensorZero closed, all in 2026. Langfuse gives away nearly everything under MIT.
- **Studio with team features.** Plane, OpenHands and SageOx sell to this buyer. Bruno shows a local-first desktop tool selling a paid edition, then raising. Vibe Kanban is the direct counter-example: an agent board with a paid tier, thousands of daily users and too few payers.

TensorZero's reason applies to all three libraries: each would have to win users, then win buyers for something else.

### 4.5 The single pitch (ruling F4)

All Inference, unless linked above.

**For leading with one product over open-source parts:**
- It answers the focus question: one buyer, one price, with the libraries as proof of depth.
- It may avoid the "twice" problem, because the thing people adopt is the thing sold.
- Funded companies did lead with the product: SageOx, Plane, Paradev. SageOx is the closest shape, a team product with an open-source tool under it.

**Against:**
- Where a round rested on adoption, the adopted thing was one open-source project that a single developer could start using alone. The paid product came later.
- SageOx raised on three founders with exits and senior records, not on the shape of its product. It gives every feature away, so it does not prove that teams pay.
- Plane and Paradev are single products, not products over separately branded libraries.
- Vibe Kanban is the nearest product to Studio, and it closed.
- **No solo founder was found who raised by leading with a paid team product over his own libraries.** My own searches, like the review's, found none. Absence in a search is weak evidence, but it is the state of it.

**Reading.** F4 is a sound way to tell the story and a poor substitute for adoption. Against F1, the lead would have to be Studio, since DevScene in front is the harness again. Leading on one library has more funded precedents, but faces the "twice" problem. Either way, what is public first must be something one developer adopts alone: Studio's free edition, or one extracted library.

Every route here, the unfunded ones included, would reverse the 2026-11-30 decision that the suite is free and paid for by donations. An equity round would also require full-time work and a company.

---

## Open questions

1. **Contact not documented:** LangChain and Benchmark, Plane and OSS Capital, Qdrant and 42CAP, SageOx and Canaan.
2. **What Moss showed YC.** A retrieval company accepted without public traction; the application is not public.
3. **Who bought DAGWorks, for what,** and why Burr and Hamilton went to Apache. It is the best available test of a GraphScene-like company.
4. **Income from self-hosted team plans** at OpenHands, Plane and CrewAI.
5. **How many comparable projects sought money and got none.** Only Subtl.ai was documented. Failed raises are rarely published.
6. **Whether Herdr and Graphify mark the 2026 bar for solo founders,** or are outliers. Two cases cannot settle it; fork 03 holds more recent deals.

## Fork verdict

Money came to these companies by four routes: investors wrote after a public launch that spread, someone already knew the founder, an accelerator accepted an application, or the team's record was enough before anything was public. The last route belonged to teams such as TensorZero's, with a former product chief and a PhD, and probably SageOx's; no solo founder was found on it. Funded solo founders shared visible adoption, not a prior company: Herdr and Graphify had none on record, but tens of thousands of stars within months. GraphScene, RagScene and TraceScene have no public repository and no users, so adoption is the missing part, and the cases suggest launching one thing a single developer can adopt before approaching equity investors. Leading with Studio over the libraries (F4) tells a clearer story than four products, but no solo precedent for it was found, and its nearest product, Vibe Kanban, closed with a paid tier. Self-hosted team controls are sold by OpenHands, Plane and CrewAI, all beside a cloud and none with published income, so they are an option to test, not a proven one. Confidence is high on dates, founders and star counts, medium on what decided each round, and low on how far these cases predict 2027.

## Review response

Each finding was checked on the primary page first.

**Must Fix**
1. Bruno: applied. Moved out of the table and retold with the 2025 raise; the `§4.4` sentence is gone. Sidekiq added as a case that chose not to raise; pi and Subtl.ai remain, so there are three.
2. TensorZero: applied. The CEO's account of when and why money came, the "twice" reason and the team's background are in `§3`, `§4.3`, `§4.4` and the verdict.
3. Solo founders: applied. Graphify added; Herdr by reference to fork 03. `§4.3` points 4 and 8, open question 6 and the verdict restated.
4. Team controls: applied. `§4.2`, the three profiles and the verdict name the cloud offers and the unpublished split; "pattern to copy" is cut.
5. F4: applied. SageOx added as `§2.7`, the test as `§4.5`.

**Should Fix**
1. LlamaIndex contact: applied.
2. Dated figures: applied in part. Dates and before / at / after sit in the traction column, not a new one. Earlier captures were found for n8n and OpenHands.
3. Qdrant's 754: applied.
4. DAGWorks: applied; "Burr is a warning" cut.
5. Paradev's licence: applied.
6. Revenue exceptions: applied.
7. Subtl.ai: applied.

**Nice to Have**
1. Chroma: applied in one line. The co-founder's earlier company was left out, as it was seen only in an excerpt. Phoenix: not added, since it says nothing about a first round.
2. Vibe Kanban's paid tier: applied.
3. Qdrant's links: applied.

**Length:** about 5,400 words without this section, above the range, because four cases were added. Detail on the contrast companies was cut.
