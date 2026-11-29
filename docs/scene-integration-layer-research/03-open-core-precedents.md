# Scene integration layer research — open-core precedents, forks and sponsorship

**Who reads this:** the maintainer weighing where the free / paid line sits across the Scene suite, and the author of fork 05 (`05-free-paid-lines.md`), who compares the options side by side.
**It owns:** the outside evidence on four questions: how comparable projects draw the free / paid line when nothing is hosted; what happened when a relicensed or open-core project was forked or its paid code redistributed; what donations and sponsorship really yield for a maintainer of developer tools, and what stars and forks do; and what small or solo open-core businesses have earned.
**It does not own:** licence mechanics and enforcement (fork 04), the module map of `devscene-flow-host` (fork 02), the GraphScene comparison (fork 01), or the recommended line (fork 05). It does not repeat what `docs/paid-team-layer-research.md` → `### F1`, `### F3` and `### F4` already establish (LangChain's revenue route, OpenHands' self-hosted Teams plan, Langfuse's `ee/` key, Sidekiq's private gem server, n8n's Sustainable Use License, Sentry's FSL). It cites them and builds on them.

## How this was researched

This was a supervised session on 2026-11-29, which is the retrieval date for every URL below. The route:
- web searches, then page fetches of primary sources: vendor pricing, licence and documentation pages, licence files read through `gh api`, SEC filings, a court order, maintainers' own posts, and peer-reviewed papers;
- download counts read from the NuGet search API, and star and fork counts from the GitHub API.

Secondary sources (press, aggregators, vendor surveys) are marked as such. Some primary pages refused automated fetches (Indie Hackers, ACM, Business Wire). Claims that rest only on those pages are marked Unverified or dropped. Searches that found no published revenue figures:
- Indie Hackers solo open-core reports;
- Oban Pro;
- Laravel Nova;
- Livewire's paid products beyond the Porzio posts;
- Redis Ltd.

Three kinds of statement, as in `docs/paid-team-layer-research.md` → `## How this was researched`:
- **Documented:** a source states it, and the source is linked.
- **Inference:** this fork's own conclusion.
- **Unverified:** only secondary sources say it, no source checked states it, or the sources disagree.

A commercial number with no source is not written.

---

## 1. Where comparable projects draw the free / paid line

### 1.1 Who earns from hosting, and so does not transfer

| Project | Free part | Paid part | Transfers to a no-hosting suite? |
|---|---|---|---|
| Temporal | Server and SDKs, MIT (`gh api repos/temporalio/temporal`) | Temporal Cloud ([pricing](https://docs.temporal.io/cloud/pricing), cited in F3) | **No.** No paid self-hosted tier was found. The [self-hosted guide](https://docs.temporal.io/self-hosted-guide) names no commercial option. |
| Prefect | Server, Apache-2.0 (`gh api repos/PrefectHQ/prefect`) | Prefect Cloud, priced by seats ([pricing](https://www.prefect.io/pricing)) | **Mostly no.** A self-hosted "Customer Managed" tier was once offered. Pricing trackers say it left the pricing tables in April 2026 ([secondary](https://pricingsaas.com/companies/prefect/diffs/2026W17)). Its old URL ([page](https://www.prefect.io/customer-managed)) now shows only a hosted Agentic Workflows page, which is consistent with withdrawal. **Unverified.** |
| Dagster | Apache-2.0 (`gh api repos/dagster-io/dagster`) | Dagster+ Serverless and Hybrid. In Hybrid the customer runs the agent and code servers, and Dagster hosts the UI, API, metadata and schedulers ([docs](https://docs.dagster.io/dagster-plus/deployment/hybrid)). | **No.** Even "Hybrid" sells a hosted control plane. Prefect agreed to acquire Dagster Labs on 2026-07-13 ([Dagster](https://dagster.io/blog/prefect-is-acquiring-dagster)). |
| LangGraph / LangSmith | Library, MIT (F1) | LangSmith seats, traces and Deployment (F1) | **Mostly no.** See the self-hosted row in 1.2. |
| Cal.com | Since 2026-04-15, Cal.diy under MIT: core scheduling, booking flows, app store, API v2 ([Cal.com](https://cal.com/blog/cal-diy-open-source-to-closed-source)) | The commercial codebase went private: teams and organisations, routing forms, workflows, insights, SAML/SSO signup, audit logging (same source). | **No.** Cal.com says the removed features "only apply to Cal.com as a managed service" (same source). |

**Inference:** the durable-execution and orchestration vendors earn from a hosted control plane. Their free / paid line is "run it yourself, or pay us to run it". Under the 2026-11-24 decision (`docs/paid-team-layer-research.md` → `## Decision`, item 1) that line is not available, so these four are evidence about funnels, not about pricing.

### 1.2 Who sells something the customer runs

| Project | Licence shape | What the paid self-run part adds | Enforcement |
|---|---|---|---|
| LangSmith self-hosted | Enterprise contract only ([support](https://support.langchain.com/articles/7011309930-how-do-i-obtain-a-self-hosted-langsmith-license-key)) | The whole tracing and eval product on the customer's Kubernetes, as an add-on to the Enterprise plan ([docs](https://docs.langchain.com/langsmith/self-hosted)) | Key from sales, checked at startup and periodically after. Billing telemetry is required unless the instance runs offline (same docs). |
| Langfuse | MIT outside `/ee` folders ([handbook](https://langfuse.com/handbook/chapters/open-source)) | On 2025-06-04 every remaining product feature moved to MIT, evals and experiments included. The paid part is now "Enterprise Security and Platform Teams": SCIM, audit logs, data retention ([blog](https://langfuse.com/blog/2025-06-04-open-sourcing-langfuse-product)). | Key in an environment variable (F3, F4) |
| n8n | Sustainable Use License, except files with `.ee.` in the name or `.ee` in the directory name, which need an n8n Enterprise License (`gh api repos/n8n-io/n8n/contents/LICENSE.md`) | Business and Enterprise self-hosted plans. Third-party summaries list SSO, LDAP, Git version control and environments (**Unverified**, [secondary](https://dev.to/beton/n8n-pricing-teardown-2026-4oa)). | Licence key |
| **Grafana Enterprise** | Self-managed Enterprise edition ([Grafana](https://grafana.com/products/enterprise/)) | **Paid integrations.** The Enterprise plugins are data sources for Splunk, New Relic, AppDynamics, Oracle, Dynatrace, ServiceNow and Datadog (same page). The Splunk plugin needs "a self-managed Grafana Enterprise license that includes `grafana-splunk-datasource`" ([install docs](https://grafana.com/docs/plugins/grafana-splunk-datasource/latest/install/)). Grafana's own Loki, Tempo and Prometheus data sources ship as core data sources ([data sources](https://grafana.com/docs/grafana/latest/datasources/)). | Licence text in `GF_ENTERPRISE_LICENSE_TEXT` or a licence path (install docs) |
| **Kong Gateway Enterprise** | Self-managed gateway with an Enterprise subscription | Enterprise-tier plugins. `openid-connect` is `tier: enterprise` and runs in the traditional, hybrid and DB-less on-prem topologies ([plugin page](https://developer.konghq.com/plugins/openid-connect/)). | Licence from `KONG_LICENSE_DATA`, a file, or the Admin API. On expiry, configuration becomes read-only and traffic continues ([licence entity](https://developer.konghq.com/gateway/entities/license/)). |
| Mattermost | Compiled builds under MIT. Source under AGPL-3.0 or a commercial licence. Use of the name needs prior written approval (`gh api repos/mattermost/mattermost/contents/LICENSE.txt`). | Not re-checked | Licence plus trademark |
| Sidekiq | LGPL-3.0 core. Pro and Enterprise under a commercial licence (`gh api repos/sidekiq/sidekiq/contents/LICENSE.txt`). | Pro: batches, reliability, metrics, multi-cluster UI. Enterprise: rate limiting, cron, unique jobs, rolling restarts, multi-process, encryption, Web UI authorisation ([sidekiq.org](https://sidekiq.org/)). | Per-customer gem-server credentials. Enterprise phones home daily with aggregate usage ([FAQ](https://github.com/sidekiq/sidekiq/wiki/Commercial-FAQ)). |

**What the self-run precedents sell.**
- **Governance and compliance:** SCIM, audit, retention, SSO (Langfuse, n8n, LangSmith).
- **Scale and reliability:** Sidekiq.
- **Integrations:** Grafana and Kong.
  - **Documented:** Grafana's paid integrations connect it to *third-party commercial* systems (Splunk, ServiceNow, Datadog and others).
  - **Documented:** its links to its own open backends (Loki, Tempo, Prometheus) are core data sources.
  - **Not checked:** the documentation does not say whether Mimir is built in.
- **Was the paid part ever the link between a vendor's own open packages?** No such case was found among the projects above.
  - **Documented:** Langfuse moved the other way in 2025, opening its product features and keeping only enterprise security and platform features paid.
  - **Inference:** paid integrations on self-run software are a working pattern, but what is sold reaches systems the customer already pays someone else for, while the links inside the vendor's own open stack stay free. That is evidence against closing the links between the Scene packages. It points to a different candidate: paid connectors from DevScene to third-party commercial systems (an issue tracker, an observability vendor, an enterprise identity provider).

---

## 2. Forks and renames: what happened to the original

### 2.1 Large relicensings

| Original → fork | Trigger | What happened to the original | What protected it |
|---|---|---|---|
| Terraform → OpenTofu | Apache-2.0 to BSL in August 2023 | **Documented:** fiscal 2024 revenue (year to 2024-01-31) was $583.1M, up 23%, with 4,423 customers ([SEC 8-K](https://www.sec.gov/Archives/edgar/data/1720671/000162828024008867/hcp-q4fy24xex991.htm)). That year ended five months after the switch, too early to show the fork's effect. IBM completed the purchase on 2025-02-27 at an enterprise value of $6.4B ([IBM](https://newsroom.ibm.com/2025-02-27-ibm-completes-acquisition-of-hashicorp,-creates-comprehensive,-end-to-end-hybrid-cloud-platform)), so no later standalone figure exists. | **Inference:** enterprise contracts, the hosted Terraform Cloud and the trademark. The fork could take the code, not the contracts. The fork's effect on revenue is unmeasured. |
| Redis → Valkey | BSD to RSALv2/SSPL in March 2024 | **Documented:** AWS launched ElastiCache for Valkey priced 33% lower (serverless) and 20% lower (node-based) than its other engines ([AWS](https://aws.amazon.com/about-aws/whats-new/2024/10/amazon-elasticache-valkey)). Redis 8 added AGPLv3 on 2025-05-01 ([Redis](https://redis.io/blog/agplv3/)). No revenue figure for Redis Ltd was found. | **Inference:** the relicensing did not stop the largest cloud from carrying the fork and undercutting on price. |
| Elasticsearch → OpenSearch | Apache-2.0 to SSPL/ELv2 in January 2021 | **Documented:** revenue grew from $608.5M in fiscal 2021 ([10-K](https://www.sec.gov/Archives/edgar/data/1707753/000170775321000026/estc-20210430.htm)) to $1.483B in fiscal 2025, of which Elastic Cloud was about $688M ([8-K](https://www.sec.gov/Archives/edgar/data/1707753/000170775325000015/a25q4erex991.htm)). Elastic added AGPL as an option in August 2024 ([press release](https://www.businesswire.com/news/home/20240829537786/en/Elastic-Announces-Open-Source-License-for-Elasticsearch-and-Kibana-Source-Code)). OpenSearch moved to a Linux Foundation foundation in September 2024, reporting more than 700M downloads ([Linux Foundation](https://linuxfoundation.org/press/linux-foundation-announces-opensearch-software-foundation-to-foster-open-collaboration-in-search-and-analytics)). | **Inference:** its own hosting, sales and brand. Nearly half its revenue is its own cloud. |

**Fork adoption.**
- **Documented:** OpenTofu entered the CNCF sandbox on 2025-04-23 ([CNCF](https://www.cncf.io/projects/opentofu/)) and reported more than 10M downloads by October 2026 ([CNCF blog](https://www.cncf.io/blog/2026/10/02/kubecon-cloudnativecon-north-america-2026-join-the-cloud-native-community-at-opentofu-day/)).
- **Documented:** on 2026-11-29 `valkey-io/valkey` had 27,918 stars against 77,753 for `redis/redis` (GitHub API).
- **Unverified:** a survey by Percona, which backs Valkey, says 75% of 151 Redis users were testing, considering or using Valkey ([Percona](https://www.percona.com/blog/redis-users-want-a-change/)).

**Inference, for the large cases:**
- The original kept, and grew, its revenue where figures exist. Hosting, enterprise contracts, the trademark and its own development pace protected it, not the licence.
- Two of the three (Redis after about 14 months, Elastic after about 3.5 years) went back to an OSI option. The relicensing cost goodwill and did not stop the fork.
- Of those protections, only the trademark is open to a solo maintainer under the no-hosting decision.

### 2.2 Small libraries that relicensed, the closer analogue

These are single-maintainer or small-team developer libraries.
- **How the counts were taken:** summed per major version from the NuGet search API on 2026-11-29. A re-run the same day gave AwesomeAssertions 30.5M, so the counts drift.
- **What they measure:** lifetime totals, and they count CI restores, not users.
- **What they cannot show:** they do not control for how long each line has been on sale. Ratios between lines are not like-for-like, and they cannot show whether the old permissive versions keep most of the installs.

| Library | Change | Lifetime downloads per line | Fork |
|---|---|---|---|
| FluentAssertions | v8 (January 2025) moved from Apache-2.0 to an Xceed licence. Commercial use costs $129.95 per developer per year ([InfoQ, secondary](https://www.infoq.com/news/2025/01/fluent-assertions-v8-license)). v7 stays Apache-2.0. | v8.x (paid): 62.6M. v7.x (Apache): 100.5M. | AwesomeAssertions, a community fork of v7: about 30.5M |
| MediatR / AutoMapper | MediatR 13 and AutoMapper 15 (2025-07-02) are dual-licensed RPL-1.5 or commercial. Free under $5M annual revenue, with a key still required ([Bogard](https://www.jimmybogard.com/automapper-and-mediatr-commercial-editions-launch-today/)). | MediatR 13–15 (paid): 25.8M. v12: 249.5M. AutoMapper 15–17 (paid): 49.1M. v14: 61.3M. | Not checked |
| PySimpleGUI | v5 required a paid commercial licence. Shutdown announced February 2025 ([README](https://github.com/PySimpleGUI/PySimpleGUI)). The commercial effort ended in early 2026, and the code was released as LGPL-3.0 ([FAQ](https://docs.pysimplegui.com/FAQ/)). | Not measured | Forks of the earlier LGPL v4 exist on PyPI ([example](https://pypi.org/project/pysimplegui4/)) |

**Inference:**
- The paid lines of the three .NET libraries are installed in volume, tens of millions of downloads each.
- None of the three has published revenue, so their commercial outcome is **unknown**, not failed.
- PySimpleGUI is the one licence-required case with a known outcome, and it failed (4.2).

### 2.3 Paid-tier code stripped and redistributed free

- **Neo4j → ONgDB.**
  - **Documented:** Neo4j Enterprise Edition was distributed under AGPL plus the Commons Clause. PureThink and iGov redistributed it as ONgDB, with the Commons Clause removed, as a free drop-in replacement.
  - **Documented:** summary judgment (2021) found that no reasonable reading of the licence let a licensee remove the Commons Clause, and enjoined the false "open source" claims and the trademark use. The Ninth Circuit affirmed in 2022 ([OSI](https://opensource.org/blog/court-affirms-its-false-advertising-to-claim-software-is-open-source-when-its-not), [The Register](https://www.theregister.com/2022/04/02/court_neo4j_ruling/)).
  - **Documented:** the court's findings of fact after a November 2023 bench trial (N.D. Cal. 5:18-cv-07182, Doc. 248, dated 2024-07-22, [CourtListener](https://storage.courtlistener.com/recap/gov.uscourts.cand.335295/gov.uscourts.cand.335295.248.0_26.pdf)):
    - record that the court had found a **DMCA violation**: removing the Commons Clause and replacing the licence;
    - award **$597,000 in actual damages plus prejudgment interest**. Neo4j asked for $2,370,598 in lost licensing revenue, and the court found that amount unproven.
  - **Not checked:** whether the award was appealed.
  - **Documented:** Neo4j had already stopped publishing Enterprise source from version 3.5 ([Neo4j](https://neo4j.com/blog/news/open-core-licensing-model-neo4j-enterprise-edition/)).
  - **Inference:** this is the one documented case of paid-tier code stripped and redistributed. Trademark, false advertising and the DMCA did the protecting, in a case that ran from 2018 to at least 2024. Removing licence information was itself actionable, which bears on a patched-out key check. Fork 04 owns that point.
- **An `ee/` folder with its key check patched out and redistributed at scale:** no case was found. Searches covered GitLab EE, Langfuse, n8n, Mattermost and generic "license check removed fork" queries.
- **PySimpleGUI** removed its own licensing code in its final release (FAQ above). The paid tier ended because too few paid, not because of a fork.

---

## 3. Donations and sponsorship for developer-tool maintainers

### 3.1 Typical figures

| Source | Figure |
|---|---|
| GitHub ([blog, 2026-07-20](https://github.blog/open-source/maintainers/100-million-for-open-source-a-milestone-built-by-the-community/)) | More than $100M paid through Sponsors since 2019, to "over 70,000 maintainers and organizations", from more than 280,000 sponsors. In 2022 nearly 40% came from organisations, whose average sponsorship was nearly 15 times an individual's. |
| Inference from that row | A **cumulative mean of about $1,430 per recipient** since 2019. A per-year figure cannot be computed without recipients' join dates, which GitHub does not publish; there is no bulk sponsorship API ([arXiv:2604.03846](https://arxiv.org/abs/2604.03846)). The distribution is skewed (3.2), so the median is lower than the mean. |
| PySimpleGUI ([README](https://github.com/PySimpleGUI/PySimpleGUI)) | "Sponsorships and donations (GitHub Sponsors, Buy Me a Coffee). At peak, this brought in about $150 per month." This is a solo Python library with tens of thousands of registered corporate users. |
| Tidelift 2024 survey, 437 respondents (breakdown via [The Register](https://www.theregister.com/2024/09/18/open_source_maintainers_underpaid/)) | 60% call themselves unpaid hobbyists, and 47% say they are unpaid for their work. Among income sources, donations were named most often (25%), ahead of employer salary (24%) and Tidelift (19%). No amounts are reported. Tidelift sells maintainer payments, which is a possible bias. |
| Overney et al., ICSE 2020 ([paper](https://par.nsf.gov/biblio/10190350); [review](https://neverworkintheory.org/2021/10/13/an-empirical-study-of-donations-in-open-source.html)) | 25,885 GitHub projects asked for donations. No clear evidence that donations change activity. Donations rarely fund a full-time engineer. |
| Babel ([blog, 2021-05-10](https://babeljs.io/blog/2021/05/10/funding-update)) | It brought in about half of the $333,000 a year it needed. Three maintainers were on a temporary $6,000 a month each. Major sponsors left in 2020. |

**Inference:** the typical yield of sponsorship for a developer tool is pocket money. Even a ubiquitous build tool raised about $166,000 a year for a whole team.

### 3.2 Outliers, kept apart

| Who | Figure | What the money actually bought |
|---|---|---|
| Caleb Porzio (Livewire, Alpine) | An annual run rate of $112,680 in June 2020 ([post](https://calebporzio.com/i-just-hit-dollar-100000yr-on-github-sponsors-heres-how-i-did-it)). Over $1M in total by August 2024 ([post](https://calebporzio.com/i-just-cracked-1-million-on-github-sponsors-heres-my-playbook)). | About $725k of it came from premium screencasts gated behind sponsorship (2024 post): a paid product sold through the Sponsors button. |
| Filippo Valsorda (Go cryptography) | Six clients on yearly retainers "in the five-figures range". Income equal to his Google total compensation ([post, 2023-02-02](https://words.filippo.io/full-time-maintainer/)). | B2B maintenance retainers, explicitly not Sponsors donations (same post). It grew into the firm Geomys ([post](https://words.filippo.io/dispatches/geomys/)). |
| Tailwind Labs | Revenue down "close to 80%" while usage grew. Docs traffic, the funnel to its paid products, fell about 40% after early 2023, which the founder tied to AI. Three of four engineers were let go in January 2026 ([DevClass, secondary](https://www.devclass.com/ai-ml/2026/01/08/tailwind-labs-lays-off-75-percent-of-its-engineers-thanks-to-brutal-impact-of-ai/4079571)). Companies pledged sponsorships afterwards ([PPC Land, secondary](https://ppc.land/tech-giants-rush-to-sponsor-tailwind-css-after-devastating-layoffs/)). | A docs-to-paid-product funnel exposed to AI-mediated discovery. **Unverified** in detail: the original comment was not fetched. |

**Inference:**
- The large "sponsorship" incomes on record are a product or a contract sold through a sponsorship channel. The people behind them had an audience first.
- A Donate button by itself has no documented case of funding a solo developer-tool maintainer at a salary level.

### 3.3 What stars and forks do

- **Choosing a project.** **Documented:** three out of four of 791 developers surveyed said they consider stars before using or contributing to a GitHub project ([Borges and Valente, JSS 2018](https://arxiv.org/abs/1811.07643)).
- **Stars can be faked.** **Documented:** about 6.0M suspected fake stars were found across 18,617 repositories between 2019 and 2024. Fake stars promote a repository for under two months and become a burden after that ([He et al., arXiv:2412.13459](https://arxiv.org/abs/2412.13459)).
- **Hiring.** **Documented:** Marlow and Dabbish (CSCW 2013) interviewed seven employers and six job seekers ([PDF](https://www.cs.cmu.edu/~xia/resources/Documents/Marlow-cscw13.pdf)).
  - Employers rated "number of watchers or forks of project" an **unreliable** signal. One said popularity depends on "how good a marketer that person was".
  - They read the code in the project where a candidate made the most commits.
  - Contributions accepted into others' well-known projects were the most reliable signal: five of seven named active participation in others' projects.
  - The sample is small and dates from 2013.
- **Do forks promote the original?** Two cases:
  - **Forks that keep the name.** Each fork page shows "forked from" its upstream, and the upstream shows its fork count. That is a mechanism for the brief's "visible forks are promotion", but no study measuring its effect on adoption or hiring was found.
  - **Forks that rename** (OpenTofu, Valkey, AwesomeAssertions). These present themselves as alternatives. **Inference:** they compete for attention rather than adding to the original's. This is not measured.

---

## 4. Small and solo open-core businesses

### 4.1 Sidekiq, the main documented success

| Date | Figure | Source |
|---|---|---|
| 2012 | A $50 commercial licence, offered as an *alternative* to the LGPL core, not required for team use. "In nine months … I sold 33 for $1,650." He called it a failure. | [Perham 2013](https://mikeperham.com/2013/10/01/how-to-make-100k-in-oss-by-working-hard) |
| 2012–13 | Sidekiq Pro at $500 per company: about 140 copies, $70,000 in a year, with a run rate of about $100,000 a year. Sold by word of mouth and the docs. | Same |
| 2016 | Revenue up "about +75% in 2016" | [Perham 2017](https://mikeperham.com/2017/01/18/public-relations-blast) |
| 2023 | **Unverified (secondary relay):** "closer to 10 million than 1 million in annual revenue … 2000 customers". This is Rob Walling recalling an earlier interview with Perham. | [Startups for the Rest of Us #661](https://www.startupsfortherestofus.com/episodes/episode-661-millions-in-revenue-as-a-one-person-software-company) |
| Now | Pro at $99 a month or $995 a year, unlimited. Enterprise from $269 a month per 100 threads. | [sidekiq.org](https://sidekiq.org/) |
| Now | "several thousand customers using Sidekiq Pro or Enterprise". No free trials: buy a month, refundable. | [Commercial FAQ](https://github.com/sidekiq/sidekiq/wiki/Commercial-FAQ) |

**What Sidekiq shows:**
- **Documented (one data point):** an optional $50 licence for the same code sold poorly, while features at ten times the price sold.
- **Inference:** the $50 offer was a voluntary licence, not one that team use required, so it is not the same offer as licence-required payment. It shows that paying for permission alone attracted little. It does not test a mandatory licence.
- **Documented, on what kept it going:** its own gem-server distribution, daily usage reporting from Enterprise, and features that save money at scale. In the vendor's own case study, Enterprise paid for itself by cutting one $250-a-month dyno ([Perham 2019](https://www.mikeperham.com/2019/07/19/something-for-nothing/)).
- **Share of users who pay:** not computable. No active install base is published.

### 4.2 Other small cases

- **Oban Pro (Elixir).** A two-person open-core business on the Sidekiq pattern ([Changelog](https://changelog.com/backstage/23)). Its dashboard, Oban Web, was later made open source ([ElixirConf profile](https://www.elixirconf.eu/archives/lisbon_2024/participants/parker-selbert/)). No revenue was found.
- **PySimpleGUI.** A licence-required model, and the one with a known outcome.
  - **Documented:** "If the metric is financial sustainability, it didn't go well." "Tens of thousands of corporate users registered under the free tier. It wasn't unusual to see large companies with hundreds of users and only a handful of paid licenses." "Even clear licensing terms didn't consistently change that behavior" ([README](https://github.com/PySimpleGUI/PySimpleGUI)).
  - **Documented:** the FAQ says revenue was barely enough to cover servers and costs ([FAQ](https://docs.pysimplegui.com/FAQ/)).
  - **Unverified:** a mirrored README says 600 people paid the $99 licence out of hundreds of thousands of v5 users, which would be well under 1%.
- **FluentAssertions, MediatR, AutoMapper (2.2).** Licence-required, installed in volume, no revenue published. Their outcome is unknown.

### 4.3 What share of users pay

No primary source gives a measured paying share for a self-hosted open-core developer tool. The only figure is PySimpleGUI's Unverified "600 of hundreds of thousands", and its README's "a handful of paid licenses" among "hundreds of users".

**Inference:** plan on a paying share that is a small fraction of 1%, and on companies rather than individuals paying, as the organisation-sponsor ratio in 3.1 also suggests. This rests on thin evidence.

---

## 5. What this means for the Scene suite

Each point is **Inference**. Fork 05 weighs them.

1. **Closing the links between the suite's own packages runs against the closest precedent.**
   - Grafana sells integrations with third-party commercial systems and ships the links to its own open backends free. No vendor was found that closes the links inside its own open stack.
   - A narrower candidate survives: paid connectors from DevScene to third-party commercial systems that teams already run.
2. **Licence-required payment over open code: one known failure, three unknowns.**
   - The failure is PySimpleGUI: "even clear licensing terms didn't consistently change that behavior".
   - The unknowns are three .NET relicensings installed in volume with revenue unpublished.
   - Where the code is open, compliance is what enforces the licence. The one redistributor case, Neo4j, was stopped through litigation that ran six years and recovered $597,000 plus interest. A solo maintainer could hardly fund that.
3. **Sponsorship is a supplement.** It also works as a frame for B2B retainers (the Valsorda model), which matches option C in `docs/paid-team-layer-research.md` → `## Delivery options`.
4. **Forks.** The last permissive release stays available as a free line. Here that is the current Apache-2.0 code, the public `devscene-flow-host` included (`_brief.md` → `## Framing given by the maintainer, to be taken as settled`, last bullet).
5. **The showcase.**
   - Public code keeps its showcase value under every option, a source-available EE folder included, because employers read code.
   - A private package (option B, or a closed bridge) removes that code from view.
   - AI-mediated discovery may weaken any docs-to-paid funnel (Tailwind, Unverified in detail).

---

## Open questions

1. **Paying share.** No measured rate exists for a self-hosted developer tool. Only a real offer to real teams will give one, and option C is the cheapest way to make one.
2. **The .NET relicensings' revenue.** FluentAssertions and MediatR are the closest analogue to "open library, newer versions need a paid key". Asking the maintainers, or watching for a retrospective, would turn unknown into known.
3. **Third-party connectors as a paid line.** Which commercial systems DevScene teams actually use (Jira, Linear, Datadog, an enterprise identity provider) would decide whether the Grafana pattern has anything to sell here.
4. **Trademark.** The one case that stopped a redistributor of paid code turned partly on trademark (Neo4j). Whether the Scene names are registrable is still open (`docs/paid-team-layer-research.md` → `### Enforcement without hosting`, The trademark). Fork 04 owns the mechanics and the DMCA point.
5. **Prefect's self-hosted tier.** It is unconfirmed whether the withdrawal is real. The evidence so far is the trackers and the emptied page.

## Fork verdict

The evidence is thin where it matters most: small, self-hosted, solo.
- The closest precedent for paid integrations on self-run software is Grafana Enterprise. It sells connectors to third-party commercial systems and keeps the links to its own open backends free. That argues against closing the links between the Scene packages, and leaves third-party connectors as a narrower candidate alongside the governance line of 2026-11-24.
- Licence-required payment over open code has one known failure (PySimpleGUI) and three .NET relicensings still installed in volume, with revenue unpublished. Its outcome is open, not settled either way.
- Sponsorship rarely funds a developer-tool maintainer: about $150 a month at peak for PySimpleGUI, half of Babel's need. The large earners sold content or retainers through the channel.
- Forks did not take revenue from large originals, which hosting, contracts and trademark protected. Stars help a project get chosen, while employers read code.

This fork's lean, at low to moderate confidence, confirms the 2026-11-24 order (`docs/paid-team-layer-research.md` → `## Decision`, item 4) rather than adding a new conclusion: services first, sponsorship as a supplement, any paid code kept public and readable. Fork 05 should treat "no workable licence revenue for a solo maintainer" as a live outcome.

---

## Review response

Review: `reviews/03-open-core-precedents.md`. Each reviewer claim was checked before it was applied.

| Finding | Status | Note |
|---|---|---|
| Must 1: licence-required verdict | Applied | §2.2, §4.2, §5.2 and the verdict now say "one known failure, three unknowns". The reviewer called Bogard "essentially solo"; I did not verify the headcount, so the file says "small-team". |
| Must 2: Grafana and Kong | Applied | Checked on official pages: the Grafana Enterprise product page and Splunk install docs (licence via `GF_ENTERPRISE_LICENSE_TEXT`); the Grafana data-sources page (Loki, Tempo and Prometheus are core; Mimir is not stated, so it is not claimed); Kong's `openid-connect` page (`tier: enterprise`, on-prem topologies) and licence-entity page. Rows added to §1.2; §1.2's conclusion, §5.1 and the verdict rewritten. Kong's own-stack links were not checked, so nothing is claimed about them. |
| Must 3: PySimpleGUI misquote | Applied | Checked with `gh api …/readme`: the quoted phrase is absent, and the reviewer's quotes, including "$150 per month" and "Even clear licensing terms…", are present verbatim. |
| Should 1: Sponsors per-year figure | Applied | Kept the $1,430 cumulative mean and said a per-year figure cannot be computed. Removed "$200 a year" everywhere. |
| Should 2: Neo4j damages and DMCA | Applied, as Documented | The order (Doc. 248, dated 2024-07-22) was fetched and read: it awards $597,000 plus prejudgment interest and records the earlier DMCA finding. The primary source states both, so they are not Unverified. The appeal was not checked and is marked so. |
| Should 3: NuGet column | Applied | Renamed the column and added the caveat on time on sale. Dropped "old versions keep most installs" and the ratios. |
| Should 4: "two to four years" | Applied | Now about 14 months (Redis) and about 3.5 years (Elastic). |
| Should 5: HashiCorp timing | Applied | Added to the row. |
| Should 6: forks and visibility | Applied | Split into unrenamed forks (link back; effect unmeasured) and renamed forks (Inference). |
| Should 7: relayed quote | Applied | Marked Unverified in the table. |
| Should 8: 2016 +75% | Applied by verifying | Fetched the 2017 post, which states "about +75% in 2016". The row stays, now Documented. |
| Should 9: $50 licence | Applied | Says it was an optional alternative to the LGPL, not a required team licence. |
| Nice 1: length | Applied in part | Cut §1.3 GitLab, the stars table, the Percona detail, Scoold and the search list (moved to the method section). §5 is kept but trimmed, because the verdict's 3–8 sentences cannot also carry the showcase and fork points the brief asks for. |
| Nice 2: GitLab SaaS share | Not applied | The section was cut. |
| Nice 3: Prefect page | Applied | Fetched: the old URL now shows a hosted Agentic Workflows page. Kept Unverified. |
| Nice 4: verdict restates the decision | Applied | The verdict now says it confirms `## Decision` item 4. |
