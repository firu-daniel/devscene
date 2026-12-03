# Scene integration layer research — The n8n precedent

**Who reads this:** the maintainer, weighing whether the "no hosting" line (`docs/paid-team-layer-research.md` → `## Decision`, item 1; fork 07; the 2026-11-30 "suite stays free" decision) should be reopened in the light of the one fair-code project whose largest revenue line is hosting. **It owns:** n8n's licence and its history, its free / paid line, its funding, its revenue and its mix, how it paid staff before revenue did, and which of these transfer to the Scene suite. **It does not own:** hosting risk for one person (fork 07), licence mechanics and relicensing (forks 04, 11), the governance line (fork 06), services (fork 08) or the odds (fork 12). It adds a precedent to fork 03 and fork 07 → `### 3.1`, which already list n8n's prices.

## How this was researched

Supervised session, 2026-12-03, branch `chore_n8n_precedent_research`, cut from `dev`. Web searches plus fetched pages: n8n's pricing page, `LICENSE.md` on `master`, the Series B and Series C posts, the licence-change announcement and docs, Felicis' profile, the careers page, TechCrunch's seed and Series B articles. Failed: the docs page for the Sustainable Use License at its old path (not found), `n8n.io/embed/` (404), the 2022 announcement at two old blog paths (404; found later at its current path through search). Not fetched: the SAP partnership page, Sacra's report body, the Sequoia podcast. No review round ran.

Three kinds of statement, as in PTL → `## How this was researched`: **Documented** (a source states it), **Inference** (this file's conclusion), **Unverified** (only secondary sources, or sources disagree).

---

## 1. The licence: fair-code, never open source

- **Before 2022.** Apache 2.0 with the Commons Clause "until 17 March 2022" ([n8n license docs](https://docs.n8n.io/reference/license/), Documented). The Commons Clause forbids selling the software, so n8n was never OSI open source.
- **Since 17 March 2022: the Sustainable Use License**, based on ELv2 with Elastic's permission ([announcement](https://blog.n8n.io/announcing-new-sustainable-use-license/), Documented). From [`LICENSE.md`](https://raw.githubusercontent.com/n8n-io/n8n/master/LICENSE.md) (Documented):
  - "You may use or modify the software only for your own internal business purposes or for non-commercial or personal use."
  - "You may distribute the software or provide it to others only if you do so free of charge for non-commercial purposes."
  - Files with ".ee." in the name or ".ee" in the directory name need "a valid n8n Enterprise License".
- **Stated reason:** the Commons Clause and wording "open to interpretation" caused "confusion and uncertainty". The new text drops the old restriction on consulting and support (announcement, Documented). A community thread argued it is less permissive, because redistribution is now non-commercial only ([thread](https://community.n8n.io/t/a-new-license-for-n8n/11873)).
- **Inference:** no one but n8n may sell hosted n8n, from the first public commit on. That right was never given away, so n8n's Cloud has no competing host of the same code.

## 2. The free / paid line

From [n8n's pricing page](https://n8n.io/pricing/), read 2026-12-03, Documented unless marked:

| Plan | Where | Price | What it adds |
|---|---|---|---|
| Community Edition | Self-hosted | Free | The whole engine and every integration |
| Starter | Cloud | €20 / month, annual | 2.5k executions, 1 shared project |
| Pro | Cloud | €50 / month, annual | 10k executions, 3 projects, admin roles |
| Business | "Self-hosted only" | €667 / month, annual | 40k executions; "for companies with < 100 employees"; 6 projects; SSO and LDAP, environments, Git, queue mode (listed on the plan card; the comparison table puts some on Enterprise, **Unverified**, as fork 06 found) |
| Enterprise | Cloud or self-hosted | Sales | Audit logs, log streaming, external secrets, custom roles, SLA, unlimited projects |

- "All plans include unlimited users and workflows and every integration. Pricing is based on monthly workflow executions."
- "Our pricing is not tied to how much it cost us to run n8n but the value it brings to you and your organisation."
- Self-hosted keys "must ping our license server daily to stay active"; usage is reported through that ping.
- A startup plan gives 50% off Business under 20 employees.

**Inference:**
- n8n prices by execution, not by seat. Collaboration and governance are what move a self-hosting team to a paid plan: projects, sharing, SSO, environments, Git, audit.
- That is the governance line of PTL → `### The free / paid line` and fork 06 → `§4`.
- n8n's key is online. PTL's is offline.

## 3. Funding: venture capital paid the salaries first

| When | Round | Source |
|---|---|---|
| 2018–2019 | Built by the founder in spare hours while working part time; repository public June 2019 | [Felicis](https://felicis.com/blog/how-jan-oberhauser-and-n8n-became-essential-to-the-ai-revolution); [Taskade](https://www.taskade.com/blog/n8n-workflow-automation-history) (secondary) |
| March 2020 | Seed, $1.5M, co-led by Sequoia and firstminute, to "introduce its first commercial elements" | [TechCrunch](https://techcrunch.com/2020/03/13/n8n-a-fair-code-workflow-automation-platform-raises-seed-from-sequoia-as-vc-firm-steps-up-in-europe) (Documented) |
| 2021 | Series A, about $12M, led by Felicis | Felicis (secondary) |
| March 2025 | Series B, €55M, led by Highland Europe; about $270M valuation; its first round with a deck | [n8n](https://blog.n8n.io/series-b/) (Documented); valuation [AI Corner](https://www.the-ai-corner.com/p/n8n-jan-oberhauser-5-2b-lessons-slush-2026) (**Unverified**) |
| October 2025 | Series C, $180M at $2.5B, led by Accel; $240M raised in total | [n8n](https://blog.n8n.io/series-c/) (Documented) |
| May 2026 | SAP, more than €60M at $5.2B, with a deal to embed n8n in Joule Studio | [Sacra](https://sacra.com/c/n8n/); [RevenueMemo](https://www.revenuememo.com/p/n8n-funding) (**Unverified**) |

**Staff.** About 430 people in November 2026 (AI Corner, **Unverified**; other trackers range from about 370 to over 1,000). "Remote-first, with teams across Europe, the UK, and select US locations"; workspaces in Boston, Berlin and London ([careers](https://n8n.io/careers/), Documented). How salaries are set is not published.

**Inference:** from the seed in 2020 to profitability claimed in 2026, about six years, salaries were paid from about $240M of venture money. Revenue paid for them only at scale.

## 4. Revenue

- **Level.**
  - 2022: business was "inbound", the pipeline "essentially 100% inbound" (Felicis, secondary).
  - 2025: "6x user growth, 10x revenue growth" (Series C post, Documented). More than 80% of 2025's workflows involved AI agents (Felicis, secondary).
  - ARR above $40M in mid-2025 (CEO, via [tech.eu](https://tech.eu/2025/12/01/i-definitely-want-a-european-listing-says-nvidia-backed-n8n-ceo/), Documented as his statement).
  - About $100M by April 2026 (Sacra estimate, **Unverified**).
  - "Passed $100M ARR" and profitable, September 2026 (CEO at Slush, via AI Corner, **Unverified**).
- **Mix.** n8n publishes no split. Sacra estimates 55% Cloud subscriptions, 30% enterprise licences, 15% embed and OEM ([Sacra PDF](https://sacra-pdfs.s3.us-east-2.amazonaws.com/n8n.pdf), **Unverified**). Enterprise licences are mostly self-hosted (Inference).
- **Funnel.** 200,000 users and 3,000+ enterprises in March 2025 (Series B post, Documented); about 213,000 GitHub stars on 2026-12-03 (pricing page, Documented); 1.7M monthly active builders (secondary, **Unverified**).
- **Ecosystem.** Consultants earn around n8n, not n8n from them: an Expert Partners pilot with system integrators ([partners](https://n8n.io/partners); fork 08), and the n8n freelance demand in `docs/ai-demand-research/05-services-and-implementation.md` → `§3.1`, `§5.1` and `07-demand-side.md` → `§3`.

## 5. What transfers to the Scene suite

All Inference.

**Transfers:**
1. **Charging for your own layer while the customer brings the model key fits Anthropic's terms.** n8n charges per execution, and AI nodes run on the user's own keys. Hosted runs on the customer's own Claude key are the DevScene analogue, and fork 07 → `§5` rule 1 allows them. Anthropic's terms forbid a margin on usage, not hosting. Fork 07's case against hosted runs (H1) therefore rests on the risk to one operator, not on the terms.
2. **Unlimited users** removes seat counting from a team's purchase, an alternative to PTL's per-seat prices. The unit n8n meters does not transfer, though. An n8n execution is short and roughly uniform; a DevScene run ranges from minutes to hours, and the roadmap's Task researcher and Multi-plan programs split one large task into several branches automatically, so one request would be billed as several runs (the maintainer's thought, not a ruling: `README.md` → `## Maintainer rulings (2026-12-03)`, R4.3). A flat team price, or one tied to repositories, avoids both problems.
3. **The governance line has a second price point:** €667 a month, self-hosted, under 100 employees, beside OpenHands Teams' $500 (fork 06 → `§5.3`).
4. **Allowing consulting grew an ecosystem.** n8n's 2022 licence removed the consulting ban, and freelancers and partners now sell n8n work. For DevScene this supports fork 12's services-first reading.

**Does not transfer:**
1. **An installed base under a protective licence.** n8n's Cloud is protected by a licence that never allowed others to sell hosted n8n. DevScene ships under Apache-2.0 today, but that is its current form, not a block (`README.md` → `## Maintainer rulings (2026-12-03)`, R4.1). A future version can carry an n8n-style licence, and the Apache copies already out lose value as new versions move on. What does not transfer is the timing: n8n had that licence while its community grew, whereas a DevScene relicence would come after its first users.
2. **A buyer who does not want to run a server.** Much of n8n's Cloud base avoids self-hosting. DevScene's user already runs git, Claude Code and GitHub Actions, which is the group that self-hosts. Fork 07 → `§6`: GitHub is already DevScene's control plane.
3. **Capital to carry the risk.** n8n's Cloud holds customers' OAuth tokens for their mail, CRMs and databases, which is as sensitive as fork 07's H1. It carries that with staff, SOC 2 and an SLA, funded by $240M. The solo-operator risks in fork 07 → `§4.2`–`§4.5` are untouched by n8n's example.
4. **The funding model.** n8n's route was venture capital into a free product with a large community, then paid features for the companies that use it. The 2026-11-30 decision is a free suite funded by Studio donations and GitHub Sponsors, with no paid tier and no hosting. That decision is revisable once a revenue path is proven (R4.2). n8n is evidence for hosting that is protected by a licence and funded by venture capital. It is not evidence for hosting by one person.

## 6. What it would take to follow n8n

All Inference. Listed for the decision, not recommended:
- a source-available licence (Sustainable Use, ELv2 or FSL) on future versions, so that only the maintainer may sell them as a service or unlock their governance features (fork 04 → `§2.1`, fork 11). Under R4.1 this is an option, not a migration problem;
- hosted runs on the customer's own Claude key, priced flat per team or per repository rather than per run (R4.3), with no Claude credential stored where a key can serve instead (fork 07 → `§5`, open question 2);
- self-hosted governance as the second line, with a key;
- co-founders or outside capital for security, support and SOC 2 (fork 07 → `§4.3`), or a hosted scope kept to fork 07 → `§8`'s push-only dashboard.

The first three are the paid line the 2026-11-30 decision closed. Under R4.2 they reopen once evidence shows one can hold. The fourth is a different company from the one that decision describes.

## Open questions

1. **Revenue mix.** n8n's own split between Cloud, self-hosted licences and embed. Sacra's is an estimate.
2. **Cloud launch.** When n8n Cloud launched, and how much revenue n8n had before the Series B; neither was found.
3. **Licence enforcement.** Whether n8n has ever enforced the Sustainable Use License against a third-party host, and how; not searched.
4. **Demand.** Whether any DevScene user would rather pay for hosted runs than set up the GitHub route; this is fork 10's gap, unchanged.

## Verdict

n8n is the strongest case found for hosting: by Sacra's estimate, about half of a $100M ARR comes from its Cloud. Three things make it work: a licence that has kept the right to host for n8n alone since the first public commit, buyers who do not want to run a server, and about $240M of venture money that paid salaries for six years and carries the security and support load. Of these, only the licence is within the maintainer's reach, and under R4.1 it is the suite's current form, not a block. The buyer and the capital are the real gaps: DevScene's users already self-host through GitHub, and one person carries fork 07's operator risk alone. What transfers is narrower. Charging for your own layer while the customer supplies the model key fits Anthropic's terms, so fork 07's case against hosted runs rests on the risk to one operator, not on the terms; a flat team or per-repository price would suit DevScene better than n8n's per-execution unit (R4.3). Self-hosted governance has a second price point, €667 a month, and under R4.2 the governance key reopens once it can be shown to hold. Allowing consulting grew the ecosystem that services can draw on. For one person, n8n does not reopen hosting beyond fork 07's push-only dashboard; it would for a company with outside capital. Confidence is high on the licence, the prices and the rounds; low on the revenue level and the mix, which only n8n can confirm.
