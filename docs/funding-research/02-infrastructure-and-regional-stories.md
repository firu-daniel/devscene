# Funding research — infrastructure and regional stories

**Who reads this:** the maintainer, and the author of fork 05. **It owns:** how Docker, Grafana Labs, Honeycomb, JumpCloud, Semaphore, Mozilla, Muck Rack and RebelDot were funded, whether each is a fair comparison, how each earns now, and five Central and Eastern European (CEE) companies that raised. **It does not own:** AI and agent tools (fork 01), investors' stated rules (fork 03), grants and Mozilla's live calls (fork 04), or the plan (fork 05).

## How this was researched

- **Date:** 2026-12-18, revised the same day after review. **Route:** web search, then the pages themselves, read as downloaded text.
- **Sources, best first:** founder talks with transcripts (Hykes, Dutt, Ödegaard, Yen, Galant, Mlejnský, Burazin), investor posts (Lightspeed, Scale, Seedcamp, Trinity where reachable), company releases, Mozilla's audited accounts, then press. Star counts at past dates come from Wayback Machine copies.
- **Statement kinds:** **Documented** means a page I opened says it. A founder's account of their own company is Documented as their account, not as checked fact. **Inference** is my conclusion. **Unverified** means seen only in a search excerpt, reported second-hand, or contradicted elsewhere. An uncited sentence in a "what it teaches" line is Inference.
- **Relevance** is judged against GraphScene, RagScene, TraceScene and Studio team features (`_brief.md → ## Maintainer rulings`, F1), not the DevScene harness.
- **Pages that refused access:** The New Stack's Honeycomb interview, Business Insider, Trinity's Medium post on the Docker pivot, Grafana's "at 5" post, VentureBeat, WebProNews, Muck Rack's pricing page, and Mozilla Foundation's grants pages. Claims resting on them are marked Unverified.
- **Searches that found nothing:** who led Grafana's seed and when; how Benchmark and Trinity met dotCloud; JumpCloud's customer numbers at its seed or Series A; any outside round for RebelDot; a one-person CEE founder who raised equity on an early open-source tool (a limit of the search, not proof).

## 1. Who belongs in the neighbourhood

| Company | Sells | Verdict | Informs |
|---|---|---|---|
| Grafana Labs | Dashboards, logs, metrics, traces | **Close.** Open-source project first, company second | TraceScene, then the suite's open-core shape |
| Honeycomb | Hosted tracing and observability | **Close by field, not by model.** Closed and hosted | TraceScene |
| Docker, Inc. | Developer desktop tool, registry, now agent sandboxes | **Adjacent.** Best case of an open-source side project replacing the product | Extraction of GraphScene, RagScene, TraceScene; Studio seats |
| Semaphore (CI/CD) | Continuous integration, hosted and self-run | **Adjacent.** Closest founder profile: CEE, bootstrapped, later raised | GraphScene, Studio |
| JumpCloud | Identity and device management per user | **Weak.** IT admin product, repeat founder | Studio team features, for seat pricing only |
| Mozilla | Browser; search royalties | **Contrast as a company.** Relevant as a funder | None as a model |
| Muck Rack | PR software and journalist database | **Not in the neighbourhood.** Useful only as a bootstrapping case | Studio seats, loosely |
| RebelDot | Software development services | **Not a product company** | None |

**Which Semaphore.** I used the CI/CD company from Serbia, now Semaphore Technologies doo, built by Darko Fabijan and Marko Anastasov ([about](https://semaphore.io/about)). It fits a list of developer companies and CEE names. **Semaphore UI**, a separate open-source front end for Ansible and Terraform ([site](https://semaphoreui.com/)), is the other candidate. I did not research its funding.

## 2. The named companies

### 2.1 Docker, Inc.

**First money: Y Combinator, summer 2010.**
- **Founders:** Solomon Hykes and a small team in France. He graduated in 2006 and started the work in 2007. He calls himself an extreme outsider: "I didn't know anyone." He had borrowed money, lived at his mother's and stopped paying himself ([Kubelist interview](https://www.heavybit.com/library/podcasts/the-kubelist-podcast/ep-36-the-docker-story-with-solomon-hykes)).
- **Product:** container tooling that needed a patched kernel. "No one cares" is his summary (same source).
- **Contact:** an application, after he "failed to raise money in France, couldn't find anyone to write a check". YC "was sort of last chance". They moved to Mountain View.
- **What paid before it:** consulting, "but then consulting eats all the time".

**Then, quickly:** alpha use by 20 fellow YC companies at launch in December 2010 ([TechCrunch](https://techcrunch.com/2010/12/22/yc-funded-dotcloud-an-application-platform-that-lets-you-mix-and-match/)); $800,000 from angels and Trinity in February 2011 ([TechCrunch](https://techcrunch.com/2011/02/28/dotcloud/)); $10M from Benchmark and Trinity in March 2011 ([TechCrunch](https://techcrunch.com/2011/03/22/paas-dotcloud-raises-10m-from-jerry-yang-benchmark-and-others/)). Hykes credits timing: Heroku had just been sold. How the lead investors were met: no evidence found.

**The 2013 pivot was paid for by money already raised.** Hykes recalls about $5M in the bank, $300,000 a month of spending and roughly $1M in annual recurring revenue (ARR). "We had plenty of runway … It was more of a morale thing." It still cost people their jobs, including the marketing team (Kubelist interview). Docker was "maybe the sixth attempt"; the earlier ones failed, he thinks, because "we weren't all in" ([YC interview](https://www.ycombinator.com/blog/solomon-hykes-docker-dotcloud-interview)). Greylock led a $15M round in January 2014 ([SiliconANGLE](https://siliconangle.com/2014/01/22/greylocks-jerry-chen-does-first-deal-as-vc-leads-15m-series-b-in-docker/)).

**The 2019 recapitalisation.** Benchmark and Insight, already holders, put in $35M on 2019-11-13, the day Mirantis took the enterprise business ([release](https://www.docker.com/press-release/docker-new-direction)). The new CEO, Scott Johnston, had run product. His reason: "bottom-up developer adoption … that we weren't paying attention to", while money went on selling to operations teams. Staff went from about 420 to about 60, and there were no salespeople for 18 months ([Sacra interview](https://sacra.com/research/scott-johnston-docker-plg-pivot/); the headcounts are the interviewer's). By 2022 ARR was over $50M and the $105M round was, he said, "unsolicited" ([TechCrunch](https://techcrunch.com/2022/03/31/as-docker-gains-momentum-it-hauls-in-105m-series-c-on-2b-valuation)).

**Earns today:** per-seat subscriptions. Docker Desktop needs a paid plan at 250 employees or $10M revenue ([FAQ](https://www.docker.com/pricing/faq/)). That is a licence rule on software running on the buyer's own machine. It **also** now sells compute: cloud sandboxes at $0.07 per vCPU-hour, and model inference ([pricing](https://www.docker.com/pricing/)). No split was found.

**What it teaches.** Free adoption barely paid for about eight years. What paid was a company-size threshold on a desktop tool people already used. That is the nearest precedent for Studio, and it rested on 3.3 million installs in 2021 ([InfoWorld](https://www.infoworld.com/article/3632142/how-docker-broke-in-half.html)).

### 2.2 Grafana Labs

**First money: a small seed, some time after the 2014 founding.**
- **Founders:** three. Torkel Ödegaard (Stockholm) wrote Grafana alone. Raj Dutt (New York) had built the hosting company Voxel for over a decade, and Anthony Woods had worked there with him ([Founders Talk](https://changelog.com/founderstalk/73); [Flagsmith podcast](https://www.flagsmith.com/podcast/the-grafana-labs-origin-story)).
- **Product:** a public, fast-growing open-source project. Ödegaard built the first version in about three months, used it at a client, quit his contract three months after release, and was full time after six.
- **What paid before it:** corporate sponsorship from three companies, among them Squarespace and MediaMath. It "helped postpone" a paid version.
- **Contact:** the future co-founders wrote to *him*. They wanted to build on Grafana and paid him for a week's consulting in New York, on a trip already planned to visit a sponsor (same podcast).
- **Terms:** size disputed. Dutt said "just $4 million in external investment over the first five years" ([TechCrunch, 2019](https://techcrunch.com/2019/10/24/grafana-labs-nabs-24m-series-a-for-open-source-based-data-analytics-stack/)); SiliconANGLE said [about $5M](https://siliconangle.com/2019/10/24/grafana-bags-24-million-advance-open-source-observability-suite/). Lead, date and stars at the time: no evidence found.

**The round that changed it: $24M, October 2019, led by Lightspeed.**
- **State:** 500 paying customers, 100 staff, cash-flow break-even (TechCrunch, above). Revenue reached "several million dollars a year" before a real sales team, from inbound interest (Founders Talk).
- **Contact:** Lightspeed first met the founders in Stockholm the summer before. Who introduced them is not stated.
- **What decided it:** "blown away by how the team grew Grafana Labs thoughtfully and efficiently over the last five years", with "over 400,000 active installations" ([Lightspeed](https://lsvp.com/stories/why-lightspeed-invested-in-grafana-labs/)).

**Earns today:** a usage-metered cloud ([pricing](https://grafana.com/pricing/)) **and** self-managed enterprise licences (`docs/scene-integration-layer-research/03-open-core-precedents.md`). Growth now leans on the cloud (`docs/team-features-research/03-market-placement-precedents.md`). It does not resell raw compute, but hosting is central.

**What it teaches.** The open-source author did not raise alone. A business-minded founder found him because the project was public and spreading. Support contracts and paid roadmap priority helped a team of under ten live on the seed for two years.

### 2.3 Honeycomb

**First money: about $4M seed, 2016, before there was a product.**
- **Founders:** Charity Majors and Christine Yen, both engineers at Parse, which Facebook bought. Based in San Francisco.
- **Product:** none public. They knew the problem from Parse's outages and an internal Facebook tool. In April 2017 a small group of customers, including Docker, had been using an early version "for the past few months" ([Fortune](https://fortune.com/2017/04/11/honeycomb-application-debugging/)).
- **Contact:** inbound. Majors said investors "were throwing money at us" and called once word spread. *Unverified: Business Insider, seen only as a search excerpt.*
- **Terms:** Storm Ventures, Accel, Data Collective, and angels including Parse co-founder Ilya Sukhar (Fortune). VentureBeat reported two lots of $2M (Unverified, excerpt).
- **What was promised:** a paid product. Yen recalls Majors telling investors that if it failed "we'll open source this", and faces closing ([Founders Talk](https://changelog.com/founderstalk/86)).

**Later rounds were harder.** Yen called the $50M Series C in 2021 "probably … the first easy mode fundraising that we've ever done". Earlier ones ran against a "zero cash date". Two rounds were labelled Series A: $11.5M led by e.ventures, reported 2018-02-01 ([SD Times](https://sdtimes.com/data/honeycomb-raises-11-5-million-series-make-observability-part-every-software-engineering-lifecycle/)), and $11.4M led by Scale on 2019-09-26 ([TechCrunch](https://techcrunch.com/?p=1887123)).
- **What decided Scale:** customers. Enterprises that use it "quickly discover they can't live without them" ([copy of Scale's post](https://www.alexanderjarvis.com/why-scale-venture-partners-invested-in-honeycomb/); the original was not reachable). Customer counts then: no evidence found.

**Earns today:** hosted software metered by events, from $150 a month, plus enterprise contracts ([pricing](https://www.honeycomb.io/pricing)). It sells an analysis service, not raw compute, but it lives by hosting customers' data. I found no self-run edition on that page.

**What it teaches.** The seed bought the founders' record, not a product. A TraceScene with no such record cannot copy it. Honeycomb also earns from the store and the query view. TraceScene's own design builds neither (`docs/tracescene-research/README.md → ## 1. The answer in brief`). An investor would ask what is left to sell.

### 2.4 JumpCloud

**First money: founders' own, then a $1.2M seed in December 2012** ([Wikipedia](https://en.wikipedia.org/wiki/JumpCloud), so Unverified), before the public launch at TechCrunch Disrupt in September 2013.
- **Founders:** four named at launch, led by Rajat Bhargava as chairman and David Campbell as CEO; "initially self-funded", then backed by Foundry Group and Bullet Time Ventures ([release](https://jumpcloud.com/press/new-server-ops-and-security-solution-for-user-management)). Bhargava was an "eight-time venture-backed entrepreneur" ([Series A release](https://jumpcloud.com/press/jumpcloud-boosts-server-management-automation-with-3m-series-a-round)).
- **Product:** server user-management for operations teams.
- **Contact and what decided it:** an old relationship. Foundry's Seth Levine: "we had worked with Raj … on eight or nine businesses over the last 20 years". Foundry was "for a long time … the sole investor" ([interview](https://jumpcloud.com/resources/interview-levine-foundry-group/)).
- **Terms:** $3M Series A in January 2014, Foundry and Bullet Time. (The release says 2013, an evident slip.)

**Earns today:** per-user software subscriptions, about $9–$15 per user a month by bundle ([pricing](https://jumpcloud.com/pricing)). **No compute sold.**

### 2.5 Semaphore, and then SuperPlane

**Semaphore took no outside money.** Asked directly, Fabijan answered "That's correct", then: "We have been bootstrap profitable all along. We are now around 40 people." It began beside a Ruby on Rails consultancy, which paid for several years ([Flagsmith podcast](https://flagsmith.com/podcast/semaphore); episode date not established). The core went open source under Apache-2.0 on 2025-02-26, after 12 years as a commercial service ([post](https://semaphore.io/?p=25699)).

**The same founders then raised, for a new open-source product, SuperPlane.**
- **Round:** €2.28M ($2.6M) pre-seed, announced 2026-06-24, led by Credo Ventures (Prague) with First Momentum and founder angels ([The Recursive](https://therecursive.com/serbian-superplane-pre-seed-dev-tool/)).
- **State:** a control plane for AI agents and production workflows, founded 2025, team of nine. Confluent, a Semaphore customer, was "lead design partner", and the company reported talks with over 100 others ([IT Brief](https://itbrief.co.uk/story/superplane-raises-usd-2-6-million-for-ai-ops-platform)). Nearest star count: [4.4k on 2026-07-31](https://web.archive.org/web/20260731152621/https://superplane.com/), five weeks later. Today's 10,595 is not the state at the round.
- **What decided it:** the founders' record. Credo: they "saw greatness building Semaphore and selling it to the likes of Confluent". No source I opened credits open-source adoption. First contact: no evidence found.
- **Earns today:** seats and licences. Team is $20 a seat a month plus usage; Enterprise adds self-hosting. Hosted machines are billed "at our machine rates, no markup" ([pricing](https://superplane.com/pricing/)). The core is Apache-2.0, but since 2026-10-06 an `ee/` folder holds features such as custom roles under a [commercial licence](https://raw.githubusercontent.com/superplanehq/superplane/main/ee/LICENSE). Actual revenue: no evidence found.

**Semaphore earns today:** build minutes, so **compute**; plus self-hosted agents at $0.0025 a minute and an on-premises enterprise edition, which are not ([pricing](https://semaphore.io/pricing)).

**What it teaches.** SuperPlane is the nearest case to GraphScene with automation nodes (ruling F2). It charges for seats and team controls, and only passes compute through. Its way in was a decade of selling to developers, which cannot be copied quickly.

### 2.6 Mozilla

**As a recipient: a parent's parting gift.** AOL pledged $2M over two years when it stepped back in July 2003; Mitch Kapor gave $300,000 ([release](https://blog.mozilla.org/press/2003/07/mozilla-org-announces-launch-of-the-mozilla-foundation-to-lead-open-source-browser-efforts/)).

**Earns today:** search royalties of $498.2M in 2024, against $66.4M from subscriptions and advertising. One customer supplied about 86% of contract revenue ([audited accounts](https://stateof.mozilla.org/pdf/Mozilla%20Fdn%202024%20-%20AuditedFinancials.pdf)). **No compute.** Not a model to copy.

**As a funder** (live status belongs to fork 04): Mozilla Ventures is a $35M fund with 45 investments averaging about $275,000, pre-seed to Series D ([2024 annual report](https://www.mozilla.org/en-US/foundation/annualreport/2024/article/financing-an-open-internet-mozillas-path-forward/)). The Builders Accelerator gave up to $100,000 without equity; its page shows 2024 dates only ([page](https://builders.mozilla.org/programs/)).

### 2.7 Muck Rack

**Contrast.** Public-relations software, not a developer tool. Two founders built a directory of journalists as a side project in 2009, saw PR people using it, and charged from 2011. Under $200,000 of angel money and profit from their awards business carried it past $50M ARR ([talk transcript](https://getlatka.com/interviews/muck-rack-gregory-galant-2024)). In September 2022 Susquehanna Growth Equity, which had approached them, bought a minority stake for $180M ([TechCrunch](https://techcrunch.com/2022/09/07/muck-rack-the-journalist-database-raises-180m-in-its-first-outside-funding)). **Earns by software subscription; no compute.**

### 2.8 RebelDot

**Not a product company.** A Cluj firm that builds software for clients, with 150 staff in 2022 ([StartupCafe](https://startupcafe.ro/cluj-finantari-startup-fond-investitii-htm-19802)). No outside round found. **Earns by services; no compute.**

## 3. Five CEE companies that raised

### 3.1 UiPath (Romania) — the well-documented Romanian path

- **State:** ten years as DeskOver, a Bucharest services firm founded in 2005, later selling toolkits to developers. Ten staff at the seed ([Seedcamp](https://seedcamp.com/views/uipath-ipo-a-monumental-moment-for-european-tech-and-for-seedcamp/); [Sequoia](https://sequoiacap.com/article/daniel-dines-uipath-spotlight)).
- **How foreign money was reached:** through a Romanian. Dan Lupu, a partner at the Turkish-German fund Earlybird Digital East, met Daniel Dines in 2014 and brought in his partner Cem Sertoglu that July. Earlybird wanted to put in $1M but needed co-investors. It "took quite a long time", and many passed ([StartupCafe](https://startupcafe.ro/bloc-uipath-bucuresti-stereotip-hacker-htm-15864), quoting Sertoglu's blog). Seedcamp came in after its partner heard Dines pitch at a Credo Ventures day in Prague.
- **Terms:** $1.6M in 2015 from Earlybird, Credo and Seedcamp. Seedcamp's own post says a $500,000 round; unresolved.
- **Incorporation:** Bucharest and Delaware, about a year after the 2014 meeting (StartupCafe), so around the round.
- **Earns today:** software plans, including a self-hosted install ([pricing](https://www.uipath.com/pricing)).

### 3.2 E2B (Czech Republic) — a viral demo on the last month's rent

- **State before:** two school friends in a Prague flat. Several years of developer tools that never earned more than "a few rents". They had a US company, FoundryLabs Inc., since 2020, after winning a competition run by the Pioneer accelerator ([Forbes Czechia](https://forbes.cz/nechci-do-microsoftu-chci-ho-jako-zakaznika-rika-ceska-nadeje-v-silicon-valley/)). They had applied to YC "multiple times" without success ([E2B](https://e2b.dev/about)).
- **Contact:** in March 2023, with money for one or two more rents, they posted an agent demo on Twitter. OpenAI's Greg Brockman reshared it. They dropped the agent and kept the sandbox under it.
- **State at the round (September 2023):** team of four, sandbox kit just released, [5,390 stars on 2023-08-31](https://web.archive.org/web/20230831134732/https://github.com/e2b-dev/e2b). No revenue figure found.
- **What decided it:** Kaya's Karel Zheng named the potential of AI agents and a team that "can find its way in a fast-changing world". Angel Juraj Masár named the founder's skill, "the right market at the right time", and speed ([CzechCrunch](https://cc.cz/umela-inteligence-bude-v-jadru-vsech-aplikaci-cesky-startup-s-ni-pracuje-a-ziskal-pres-50-milionu/), my translation). Neither mentions stars.
- **Terms:** about $2.5M pre-seed in September 2023, led by Kaya VC of Prague, with the founders of Supabase, Deepnote and Better Stack as angels; $11.5M seed in October 2024 led by Decibel (US) (E2B, above).
- **Moved:** to San Francisco, for users and not for investors: "I just don't have users in Prague." He also says "you can definitely build a DevTool company from Europe" ([Latent Space](https://www.latent.space/p/e2b)).
- **Earns today:** usage-billed sandboxes. **Compute.**

### 3.3 Daytona (Croatia) — a network built over 14 years

- **State at the $2M pre-seed, November 2023:** founders of the cloud editor PHPanywhere, later Codeanywhere, which began in 2009. Closed beta, but large enterprises were already "paying customers—generating real revenue", some in the Fortune 500 ([Daytona](https://dev.to/daytona/daytona-raises-2m-in-pre-seed-19ba)).
- **How foreign money was reached:** a written list of target investors, mostly founders of developer tools, "some I had previous connections with". The first 30% of the target came fast through his network; the next 50% "was much harder"; past 80% inbound took over and they turned people away ([AlleyWatch, 2023](https://alleywatch.com/2023/11/daytona-cloud-development-environment-management-platform-ivan-burazin/)). Funds: 500, Tiny.vc, Silicon Gardens and Firestreak. Angels included the founders of Postman and Supabase, Honeycomb's Charity Majors, and several Croatian founders ([tportal](https://www.tportal.hr/tehno/clanak/startup-daytona-na-korak-do-nove-investicije-burazin-nam-je-otkrio-sto-se-novo-kuha-20240309)).
- **Instrument:** an uncapped SAFE, money now for shares priced at a later round ([HackerNoon](https://hackernoon.com/interview-with-daytona-ceo-ivan-burazin-on-%242m-pre-seed-round)).
- **$5M seed, June 2024, led by Upfront (US):** came after going open source in March 2024, with over 2,000 stars in 48 hours, and ARR nearly doubled in six months ([Daytona](https://www.daytona.io/dotfiles/daytona-secures-5m-to-simplify-development-environments)). Asked what decided it: "Founder market fit first and foremost" ([AlleyWatch, 2024](https://alleywatch.com/2024/06/daytona-open-source-development-environment-manager-platform-ivan-burazin/)).
- **Moved or incorporated abroad:** sources disagree on the head office (Unverified); incorporation date not found.
- **Earns today:** sandboxes billed by the hour ([pricing](https://www.daytona.io/pricing)). **Compute.** In 2024 it charged per user a month for self-hosted software, so it moved *towards* compute.

### 3.4 e2e, formerly TesterArmy (Poland) — accelerator and clients first

- **State at YC entry, spring 2026:** two known React Native contributors, one still finishing high school. YC lists libraries with over 3M weekly downloads for one and 2.5M in total for the other ([YC](https://www.ycombinator.com/companies/e2e)).
- **Pre-seed, €1.04M:** from YC, AIP Seed, Eight Capital, Script Capital and angels including Vercel's Guillermo Rauch. The product was a subscription service with 50+ clients, not open source ([The Recursive](https://therecursive.com/yc-proven-testerarmy-raises-eur1m-for-ai-agents-that-test-software)).
- **Seed, $8M, reported 2026-11-03:** led by Credo, Kaya, Point Nine, Baobab and Script Capital. It was announced a month after they relaunched as a free open-source framework on 2026-10-01, claiming 12,500 stars and 1M downloads ([The Recursive](https://therecursive.com/polish-e2e-raises-eur7m-to-develop-ai-powered-software-testing)). npm counts 2.26M downloads by 3 November ([npm](https://api.npmjs.org/downloads/range/2026-10-01:2026-11-03/e2e)). Whether the launch won the round, or the round was agreed first, is not stated.
- **Earns today:** subscriptions so far. Planned: hosted test infrastructure, so compute, plus enterprise deployments and services.

### 3.5 Tolgee (Czech Republic) — ignored for years, then funded on customers

*Source: [Seedstrapped](https://seedstrapped.substack.com/p/raised-500k-got-married-and-turned), by Zdenko Zvada, who made the investment. It is his account, with founder quotes.*
- **Founders:** Jan and Marketa Cizmar, first-time founders with no network, in Brno; Stepan Granat joined months later. Company registered 2021-03-01, at home.
- **Product:** open-source software for translating apps, begun as a master's thesis in late 2019. First paying customer in August 2022.
- **The refusals:** venture funds "ghosted them for almost 3 years", sceptical of open source and of the founders. Early pitches went only to Czech investors, which Marketa says made it worse. They paid themselves nothing.
- **What changed:** they stopped raising at the start of 2024. Weeks later Zvada, who had seen Tolgee mentioned in a Facebook group, wrote to Jan on LinkedIn. He wanted "profitable SaaS companies with revenue up to €1m".
- **State at the round, August 2024:** about €6,000 a month in revenue, about 70 paying customers, team of four, [1,363 stars](https://web.archive.org/web/20240819002108/https://github.com/tolgee/tolgee-platform). The first 100 customers came from being open source and posting in Reddit's self-hosting and developer groups.
- **Terms:** €500,000 from Flying Founders. The founders had capped the equity sold at 20%; the share actually sold is not given. "The decision that we don't need to raise is exactly what made actually raising the money much easier."
- **Since:** profitable from July 2026, over half the money unspent.
- **Earns today:** subscriptions from €59 a month, and an enterprise licence for self-hosters ([pricing](https://tolgee.io/pricing); [licence](https://raw.githubusercontent.com/tolgee/tolgee-platform/main/LICENSE)). **No compute sold.**

Flying Founders now asks for €100,000–€2M ARR and writes one cheque of €100,000–€500,000, with no pressure to raise again: "not to fund an idea" ([site](https://www.flyingfounders.com/)). Tolgee, at about €72,000 a year, was below today's floor.

### 3.6 Does money only come from outside Romania?

**Mostly, but not only.**
- **Against it:** Genezio, a Bucharest developer platform, raised a $2M pre-seed in April 2024 led by GapMinder, which invests mainly in Romania and nearby countries ([start-up.ro](https://start-up.ro/amp/genezio-raises-2-million-from-gapminder-underline-ventures/)). It was in beta, under a serial founder. It has since changed to AI search visibility ([site](https://genezio.com/)).
- **For it:** UiPath's three seed funds were all foreign, though a Romanian partner opened the door. Tolgee's founder blames pitching only at home.
- **Regional money:** a CEE fund or angel took part in the first named round of UiPath, E2B, Daytona, SuperPlane and Tolgee. e2e's came only at the seed. **This cannot show that regional funds are the usual way in.** I picked companies that are from CEE and that raised, which makes regional backers likely. Tolgee's three years of refusals are the other half of the picture.

## 4. Who failed to raise, chose not to, or raised and still closed

| Case | What happened | Kind |
|---|---|---|
| **Failed for years, then raised** | | |
| dotCloud in France, 2007–2010 | No cheque in three years. Then YC | Documented (2.1) |
| Tolgee, 2021–2023 | No venture round ever closed. Then customers, then a small investor | Investor's account (3.5) |
| E2B's earlier products | Repeated YC rejections, then one viral demo | Documented (3.2) |
| **Could not raise again** | | |
| CodeParrot (YC 2023, AI coding tool) | Nothing at Demo Day, a year of pivots, about $1,500 a month, closed 2025 | Unverified ([StartupTalky](https://startuptalky.com/why-codeparrot-shutdown/)) |
| Touca (open-source testing) | Returned remaining cash, kept the code open | Unverified, excerpt only |
| **Chose not to** | | |
| Semaphore | Profitable for over a decade | Documented (2.5) |
| Flagsmith (open-source feature flags) | "At least one email a day" from investors, February 2024 | Documented ([Failory](https://failory.com/blog/flagsmith-interview)) |
| Coolify (open-source hosting tool) | Donations and a hosted version, "not … pleasing investors" | Documented ([philosophy](https://coolify.io/philosophy)) |
| **Raised, then closed** | | |
| Weaveworks (open-source Kubernetes tools) | Over $61M raised; short of cash when a sale fell through, February 2024 | Documented ([TechCrunch](https://techcrunch.com/2024/02/05/cloud-native-container-management-platform-weaveworks-shuts-its-doors/)) |
| Wing Cloud (open-source language) | $20M raised. CEO: developer experience is "not always seen as business-critical" | Secondary ([Failory](https://newsletter.failory.com/p/a-language-without-a-market)) |

**Coolify is the one-founder CEE case.** Andras Bacsai, in Hungary, went full time in July 2022 ([profile](https://github.com/sponsors/andrasbacsai)). Every feature is free. The paid cloud starts at $5 a month and customers **bring their own servers** ([pricing](https://coolify.io/pricing/)), so it sells convenience, not compute. It reports about $15,000 a month from hosting, $4,500 from GitHub Sponsors and $1,200 from Open Collective ([page](https://opencollective.com/coollabsio); undated, self-reported). Hosting earns more than twice what donations do.

## 5. Comparison

| Company | State at first outside money | First contact | What decided it | Earns now | Without selling compute? | Product informed |
|---|---|---|---|---|---|---|
| Docker | Prototype, small team, no users, broke | YC application | Not published | Seats; also sandboxes and inference | **Partly** | Extraction; Studio |
| Grafana Labs | Popular open-source project, sponsors | Co-founders wrote to the author | Seed: not found. Series A: installs, 500 customers, thrift | Metered cloud; self-managed licences | **Partly** | TraceScene |
| Honeycomb | No product | Inbound (Unverified) | Founders' record; later, customer love | Metered hosted analysis | **Hosted service**, not raw compute | TraceScene |
| JumpCloud | Self-funded, unlaunched | 20-year relationship | The founder | Seats | **Yes** | Studio |
| Semaphore | None taken | — | — | Build minutes; self-run enterprise | **Partly** | GraphScene; Studio |
| SuperPlane | Open repository, design partner, known founders | Not found | Record with Semaphore | Seats; enterprise licence | **Yes**: compute passed through at cost | GraphScene with automation nodes; Studio |
| Tolgee | About 70 customers, €6,000 a month, 1,363 stars | Investor's LinkedIn message | Revenue and fit, by the investor's message | Subscriptions; self-host licence | **Yes** | Studio; any library with a paid tier |
| E2B | Four people, 5,390 stars, no revenue found | Not found; a viral demo came first | Team, timing, market | Sandboxes | **No** | RagScene, as a piece kept from a larger product |
| Daytona | Closed beta, paying enterprises, 14-year record | Founder's own list | Founder–market fit | Sandboxes | **No** | Studio (its 2024 self-hosted seats) |
| e2e | Known maintainers; 50+ clients by the pre-seed | YC application | Not published | Subscriptions; hosting planned | **Not for long** | GraphScene, as a framework |
| UiPath | Ten-year services firm | Compatriot at a foreign fund | Technical vision | Software plans, some self-hosted | **In part** | GraphScene, loosely |
| Mozilla | Mature code, parent company | Parent | AOL's exit | Search royalties | **Yes** | None |
| Muck Rack | Side project | Angels: not found. 2022: inbound | Scale and control | Subscriptions | **Yes** | None |
| RebelDot | None found | — | — | Services | **Yes** | None |

**RagScene has no good match here.** The nearest I opened, outside the assigned list, is Berlin's Qdrant: €2M pre-seed in 2022, then $7.5M seed in April 2023, for an open-source vector database ([TechCrunch](https://techcrunch.com/2023/04/19/qdrant-an-open-source-vector-database-startup-wants-to-help-ai-developers-leverage-unstructured-data/)). Its state at the pre-seed was not checked.

**The compute question, plainly.** No, they do not all live on cloud compute. Two of the closer cases show the alternative: **SuperPlane** charges for seats and an enterprise licence and passes machine costs through, and **Tolgee** charges subscriptions and a self-host licence. Docker Desktop's company-size rule, Grafana's enterprise licence and Coolify's bring-your-own-server plan are further examples. E2B and Daytona sell compute outright. Most still host *something*, which is not the same as reselling compute.

## 6. What the cases have in common

All points here are Inference from a small set. **These are mostly the ones that raised.** Failures leave few records, founders tell tidy stories, and funders write about winners.

1. **Four different things carried the first round**, and they should not be merged:
   - *A commercial record:* SuperPlane, Daytona, Honeycomb, JumpCloud.
   - *Fast adoption:* E2B, and in effect Grafana. E2B's rested on one viral demo after years of failure.
   - *An accelerator:* dotCloud and e2e. e2e also brought known open-source work; its own open-source launch came later.
   - *Paying customers and modest terms:* Tolgee.
2. **Two of these are open to someone with no commercial record:** adoption and customers. An accelerator is open to anyone to apply to, but E2B was refused repeatedly. Tolgee's is slower and less dependent on luck. It took over three years from registration, unpaid.
3. **Raising with nothing public took a strong record.** GraphScene, RagScene and TraceScene have no public repository, so there is nothing yet to be found by.
4. **No lone founder is documented at an institutional round here.** Coolify's founder took donations and customers instead. Outside CEE, Better Auth is a counter-example: one founder, about $5M in 2025, with a claimed 15,000+ stars and YC ([TechCrunch](https://techcrunch.com/2025/06/25/this-self-taught-ethiopian-dev-built-an-authentication-tool-and-got-into-yc/)).
5. **Moving abroad followed users or an accelerator.** Tolgee never moved. E2B had a US company by 2020. UiPath registered in Delaware around its seed.
6. **Open source was accepted with something to sell.** Tolgee, SuperPlane and Grafana all hold back enterprise features under a commercial licence. Taking this route would reverse the decision to stay free and donation-funded. Coolify keeps every feature free and still earns mostly from hosting.
7. **On one pitch for the whole suite (ruling F4).** Docker, E2B and e2e each won later money on one focused piece, after dropping the product around it. None of them raised on a set of libraries. F4 fits the cases if the lead is one product teams pay for, as with Grafana, and the libraries are its parts. It does not fit if the pitch is the set. No case here tests it directly.

| Candidate | Nearest case | What that case had and this lacks |
|---|---|---|
| TraceScene | Grafana (shape), Honeycomb (field) | Fast community growth, or known founders. Both: a viewer to sell |
| GraphScene | SuperPlane, if automation nodes are added | A decade of selling to developers; a design partner; a public repository |
| RagScene | None; Qdrant outside the list | Not assessed |
| Studio team features | Tolgee (route), SuperPlane and Docker Desktop (pricing) | Paying customers; an installed base |

## Open questions

1. Who led Grafana's seed, when, and how widely was Grafana used then?
2. How did SuperPlane meet Credo, and what does it earn?
3. How does Docker's revenue split between seats and compute?
4. Was e2e's seed agreed before or after its open-source launch? That decides whether it supports the adoption route.
5. Would Credo, Kaya or Flying Founders back a single founder? None of their cases here had one. Fork 03 should check.
6. What was Qdrant's state at its 2022 pre-seed?

## Fork verdict

**There is no single path here, and most of the paths need something the suite does not have.** SuperPlane was carried by its founders' record and a design partner, E2B by one viral demo and the adoption after it, and e2e by an accelerator, clients and known maintainers. The closest match for a first-time founder is Tolgee: venture funds ignored it for almost three years, and a small profit-minded investor came only once it had about 70 paying customers. Its order was publish, win customers through developer communities, then take modest money, and it took more than three years with a founding team. dotCloud in 2010 matches the Scene libraries only in having no users or revenue; it had a team, and the product it was accepted with was dropped. The money usually came from outside the home country, but Genezio shows Romanian funds do back developer tools, and this sample cannot show that regional funds are the normal way in. SuperPlane and Tolgee show that seats and licences, without a margin on compute, are a real way to charge. Muck Rack and RebelDot do not belong in the comparison; Mozilla belongs only as a funder, and JumpCloud only for seat pricing. I am fairly sure of the histories marked Documented, less sure of Tolgee's, which its investor wrote, and only moderately sure of the pattern. On RagScene this fork says nothing useful.

## Review response

All findings were checked on the cited pages on 2026-12-18.

**Must Fix**
1. Three cases merged into one path — applied (§6 point 1, verdict). One correction to the reviewer: E2B's is not the only route open without a record, since Tolgee's is too, and E2B already had an accelerator-competition win and a developer following.
2. Tolgee missing — applied (§3.5, §4, §5, §6, verdict). Added its star count at the round and the investor's current entry range.
3. SuperPlane's earnings out of date — applied (§2.5, §5, compute paragraph).

**Should Fix**
1. "Regional fund first" overstated — applied. §3.6 now says the sample cannot show it, and the verdict drops it.
2. E2B stars — applied: 5,390 on 2023-08-31, team of four.
3. E2B "not published" — applied; both investors quoted.
4. SuperPlane stars and Confluent — applied.
5. dotCloud likeness — applied; limited to users and revenue.
6. Docker pivot citation — applied; citations split, layoffs added.
7. Daytona state and investors — applied.
8. e2e rounds — applied; investors listed per round, founders' record added. Also noted that the seed's timing against the launch is unknown.
9. Coolify revenue — applied; open question closed.

**Nice to Have**
1. Better Auth — applied as one line in §6.
2. Split the failures table — applied.
3. e2e downloads — applied; npm sum recomputed at 2,259,024.
4. Length — applied in part: Mozilla, Muck Rack and RebelDot cut, but Tolgee and this section use the space.

**Added beyond the review:** ruling F4 (§6 point 7).
