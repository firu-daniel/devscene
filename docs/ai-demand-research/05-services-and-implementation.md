# AI demand research — services and implementation

**Who reads this:** the maintainer, deciding whether AI work sold as services (agency, consulting, implementation, freelance, fractional) is a market a one-person EU developer can earn in; the author of fork 08 (fit and odds) and of the synthesis.
**It owns:** the evidence on demand for AI services sold to companies: what enterprises and SMBs buy as services rather than as software, who delivers it (integrators, model vendors, start-ups, agencies, freelancers), job volumes and rates on freelance marketplaces, fractional and forward-deployed roles, productised offers and their prices, and how much of the market looks durable versus a gold rush.
**It does not own:** services on the maintainer's own tool (already researched in `docs/scene-integration-layer-research/08-services-setup.md`, cited here, not redone), software start-up revenue (fork 01), enterprise software budgets in general (fork 02), consumer demand (fork 03), solo product precedents (fork 04), product failures (fork 06), buyer-side demand in general (fork 07), or the fit to the maintainer (fork 08).

## How this was researched

A supervised research session on 2026-11-29, the retrieval date for every URL below. The route: web searches, then fetches of primary pages where they loaded (company filings and announcements, survey publishers, statistics offices, marketplace data posts), and press or aggregator pages where the primary refused automated fetches. Fork 08 of the earlier research (`docs/scene-integration-layer-research/08-services-setup.md`, cited as `SIL-08`) already holds sourced evidence on services around one's own open-source tool, the Claude Partner Network launch, AI-consultant packaging and DACH and French rates; this file cites it rather than repeating it.

Pages that refused automated fetches (HTTP 403 or unreadable): Upwork's In-Demand Skills 2026 report and press release, Upwork's State of AI in SMBs page, Fiverr's Q3 2026 release, Goldman Sachs' small-business press release, Gartner's September 2026 AI-spending release, Go Fractional's rate pages, Business Wire's Fractional AI release, and Malt's Tech Trends 2026 PDF (image-based). Figures from them are taken from secondary coverage and labelled.

Searches that found **no** usable figure: a share of SMBs that hire an outside consultant to implement AI; a failure or closure rate for AI automation agencies; Toptal's or Andela's AI demand or rates; the margin a white-label voice-agent agency keeps over Vapi or Synthflow; a Malt day rate for AI engineers; any figure on the Romanian AI services market; a US-wide forward-deployed headcount from a neutral source.

Three kinds of statement, as in `docs/paid-team-layer-research.md` → `## How this was researched`:
- **Documented:** a source states it, and it is linked. A press or aggregator source is marked *(secondary)*.
- **Inference:** this fork's own conclusion.
- **Unverified:** only secondary sources say it, the figure is self-reported with no check, or sources disagree.

Arithmetic on sourced numbers is marked Inference. Survivorship: almost every agency revenue figure below is self-published by a winner or a seller of courses; §5 collects the other side.

---

## 1. What companies buy as services

### 1.1 The big signal: integrators book AI work at scale

- **Accenture FY2025** (year to 2025-08-31): advanced-AI bookings "nearly doubled" to $5.9 billion and advanced-AI revenue tripled to $2.7 billion, against total new bookings of $80.6 billion ([Outlook Business, *secondary*](https://www.outlookbusiness.com/corporate/accentures-fy25-revenue-up-7-yoy-ai-deal-bookings-double-to-59-billion); the [Accenture release page](https://newsroom.accenture.com/news/2025/accenture-reports-fourth-quarter-and-full-year-fiscal-2025-results) loads only its headline, "Early AI investments help drive strong fiscal 2025 results"). Documented *(secondary)*.
- **Accenture FY2026** (to 2026-08-31): new bookings $84.5 billion ([Business Wire via Finviz](https://finviz.com/news/397511/accenture-reports-fourth-quarter-and-full-year-fiscal-2026-results)); the release carries no AI-specific dollar figure. More than 400 clients started their first advanced-AI project in the year, and Accenture ended it with nearly 110,000 AI and data staff ([National CIO Review, *secondary*](https://nationalcioreview.com/articles-insights/cio-field-notes/accenture-sees-lower-ai-costs-unlocking-more-enterprise-use-cases/)).
- **Acquisitions:** Accenture agreed to buy Faculty, a UK AI firm of about 400 staff, on 2026-01-06; terms undisclosed, one report puts it above $1 billion ([The Stack, *secondary*](https://www.thestack.technology/accenture-ai-buyouts-faculty/); [GCN, *secondary*, Unverified on value](https://gcn.com/accenture-agrees-to-acquire-uk-based-ai-specialist/16989)).
- **Gartner** forecasts IT services in 2026 at $1.57 trillion, growing 5.3%, under its July 2026 definition ([Gartner, 2026-07-27](https://www.gartner.com/en/newsroom/press-releases/2026-07-27-gartner-forecasts-worldwide-it-spending-to-grow-14-point-2-percent-in-2026-totaling-6-point-37-trillion)). Its September 2026 AI-spending release (not fetchable) is reported to project a $1.2 trillion AI-services opportunity by 2030 (Unverified: search summary only).

**Inference:** enterprise AI services demand is real and large, but its biggest documented share is booked by global integrators with existing master agreements. The figures say nothing about who wins SMB or mid-market work.

### 1.2 Buy, partner or build

- Menlo Ventures' survey of 495 US enterprise AI decision-makers, fielded 2025-11-07 to 25: "76% of AI use cases are purchased rather than built internally", against 2024's "47% of AI solutions were built internally, 53% purchased"; enterprise generative-AI spend went from $11.5 billion in 2024 (a figure that excludes inference, unlike Menlo's earlier reports) to $37 billion in 2025 ([Menlo Ventures, 2025-12-09](https://menlovc.com/perspective/2025-the-state-of-generative-ai-in-the-enterprise/)). Documented.
- MIT NANDA's *GenAI Divide* (August 2025) is reported as finding 95% of organisations getting no measurable return from generative-AI pilots, and that "purchasing tools from specialized vendors and building partnerships succeed about 67% of the time", with internal builds succeeding "one-third as often" ([Fortune via Yahoo, *secondary*](https://finance.yahoo.com/news/mit-report-95-generative-ai-105412686.html); critique at [HPCwire, *secondary*](https://www.hpcwire.com/bigdatawire/2025/09/04/mit-report-flags-95-genai-failure-rate-but-critics-say-it-oversimplifies/)). Unverified: the report itself was not read, outlets give different sample sizes, and "success" is not defined consistently.
- Gartner predicted on 2025-06-25 that "over 40% of agentic AI projects will be canceled by the end of 2027" from cost, unclear value or weak risk controls ([Gartner](https://www.gartner.com/en/newsroom/press-releases/2025-06-25-gartner-predicts-over-40-percent-of-agentic-ai-projects-will-be-canceled-by-end-of-2027)). Documented; it is a forecast, not a measurement.

**Inference:** "buy" in Menlo's sense mostly means buying software, not services, and MIT's 67% groups bought tools with partnerships, so neither separates services from software. No source found measures how often implementation help, as such, succeeds. The same sources show a high pilot failure rate, which is both the reason buyers hire help and the reason a services engagement can end without a follow-on.

### 1.3 The price of conventional IT services is falling because of AI

Reuters (2026-08-21) reports Indian IT clients asking for "the same work for 25% to 30% less" (Persistent's CEO); Everest Group's CEO: "It's a desperate market for the service providers. The odds are very much in favour of clients." About 80% of TCS's contracts in its business-services segment are now outcome-based; HCLTech's E.ON deal has no payment in year one. TCS, Infosys, Wipro and HCLTech grew 1–3% in April–June 2026, while Persistent and Coforge grew double digits ([Reuters via The Star, *secondary*](https://www.thestar.com.my/tech/tech-news/2026/08/21/ai-reshapes-india039s-it-services-sector-contracts-as-clients-demand-more-for-less)). Documented *(secondary, wire)*.

**Inference:** companies pay for AI-specific work while pushing down the price of every other software service, because AI makes it cheaper to deliver. Selling "development, faster with AI" meets the second trend; selling a measurable AI outcome meets the first.

---

## 2. Model vendors and funded start-ups move into implementation

| Who | What | Date | Source |
|---|---|---|---|
| OpenAI Deployment Company | Standalone, "majority-owned and controlled by OpenAI", more than $4 billion initial investment from 19 firms led by TPG; agreed to buy Tomoro, an applied-AI consultancy, bringing about 150 forward-deployed engineers; engagements start with "a focused diagnostic" and target "industries and company sizes" broadly | 2026-05-11 | [OpenAI](https://openai.com/index/openai-launches-the-deployment-company) |
| Ode with Anthropic | Announced by Anthropic as an enterprise AI services company with Blackstone, Hellman & Friedman and Goldman Sachs as founding partners; it will work with "mid-sized companies across sectors" (community banks, mid-sized manufacturers, regional health systems) and join the Claude Partner Network beside Accenture, Deloitte and PwC; Anthropic's CFO: "Enterprise demand for Claude is significantly outpacing any single delivery model". Later described as a "$1.5 billion AI implementation company", built on the acquired Fractional AI, with about 100 engineers, "over half" former founders | Announced 2026-05-04; Fractional AI deal 2026-05-20/21 (Business Wire release, not fetchable); named Ode by 2026-07-15 | [Anthropic](https://www.anthropic.com/news/enterprise-ai-services-company); [TechCrunch, 2026-07-15, *secondary*](https://techcrunch.com/2026/07/15/anthropic-blackstone-bet-the-next-trillion-dollar-ai-business-is-implementation-not-models) |
| Claude Partner Network, Services Track | 40,000+ firms applied, 10,000+ consultants certified. Lowest tier "Select" needs 10 active certified individuals, 2 joint customers in production in 12 months and 1 public story; "Preferred" 100 / 15 / 3 | 2026-06-03 | [Anthropic](https://www.anthropic.com/news/services-track-partner-hub); launch terms in `SIL-08 → §2` |
| Distyl AI | Palantir-style FDE firm; $175 million Series B at a $1.8 billion valuation; company claims 5× revenue growth in 2024 and "on track for 8x" in 2025 | 2025-09-22 | [Crunchbase News, *secondary*](https://news.crunchbase.com/ai/distyl-raises-valuation-175m-seriesb/); a $31 million 2025 revenue estimate from Latka is Unverified |
| Invisible Technologies | States "$134M in revenue" for 2024; a $100 million round led by Vanara, $144 million raised in total | 2025-09 | [Invisible](https://invisibletech.ai/blog/invisible-technologies-raises-100-million) (self-reported) |
| General Catalyst "creation" | From a $1.5 billion Creation fund, "roughly half of which is earmarked for AI-driven consolidation plays"; led a $74 million round for Titan, a holding company buying IT-services providers, seeing "the potential to streamline up to 30% of Titan's client workload" | 2025-08 | [Private Equity Wire, 2025-08-14, *secondary*](https://privateequitywire.com/general-catalyst-backs-ai-driven-it-services-platform-titan-with-74m-investment/); thesis at [General Catalyst](https://www.generalcatalyst.com/stories/the-future-of-services) |

**Forward-deployed engineering (FDE) as a demand signal:**
- Lightcast data: FDE postings up more than 1,000% January–August 2026 year on year and more than 4,600% against 2023, while tech postings overall grew 13%; median advertised FDE salary above $188,000 ([Fortune, 2026-09-03, *secondary*](https://fortune.com/2026/09/03/forward-deployed-engineers-fast-growing-six-figure-silicon-valley-job-integrate-ai-with-customers-tech-careers-palantir/)).
- a16z's thesis piece: OpenAI had 22 of 311 open roles in forward-deployed or solutions categories; it frames FDE as "trading margin for moat", noting ServiceNow and Workday IPO'd at 63.2% and 54.1% gross margin ([a16z, Joe Schmidt, 2025-06-04](https://a16z.com/services-led-growth/)). Documented.

**Inference:**
- Implementation is where the labs now say the money is, and they have moved in with billions, acquired the boutiques (Tomoro, Fractional AI, Faculty) and set partner tiers that a one-person firm cannot reach (10 certified individuals for the lowest Claude tier). Anthropic's venture is aimed by its own announcement at mid-sized companies, so it is not only the top of the implementation market that is being absorbed in 2026.
- FDE posting growth measures demand for *employees*: evidence of budget for implementation, not of demand for outside freelancers.

---

## 3. Freelance marketplaces: volumes and rates

### 3.1 Volumes

| Platform, figure | Value | Period | Source |
|---|---|---|---|
| Upwork total GSV | $914.1 million, −10.1% year on year; active clients 717,000, −10% | Q3 2026 | [Upwork 8-K, 2026-11-02](https://www.sec.gov/Archives/edgar/data/0001627475/000162747526000053/upwork3q26-pressrelease_3q.htm) |
| Upwork GSV from freelancers with AI skills | +55% year on year, "annualized run rate of nearly $450 million"; the metric is new, so earlier AI figures are not comparable | Q3 2026 | same |
| Upwork job posts with an AI word in the title | 24,070 of 303,185 (7.9%); AI automation 1,830; AI agent builder 1,268; chatbot/voice agent 1,023; AI consultant 445; AI developer 2,347 | 2026-08-01 to 10-31 | [UpHunt](https://uphunt.io/blog/upwork-ai-consultant-hourly-rate-2026-data) (a vendor that sells an Upwork auto-apply tool; see `SIL-08 → §2`) |
| Upwork automation jobs by tool | n8n rose from 1,319 (May 2025) to 2,155 (Aug 2025), then fell to 1,252 (Apr 2026); Zapier 2,236 → 1,785; Make 1,143 → 781; GoHighLevel 561 → 687 | May 2025 – Apr 2026 | [Ascend Automation Agency analysis](https://ascendautomationagency.github.io/upwork-analysis/upwork-analysis.html), "based on 53,786 job postings"; Unverified (an agency's own scrape, collection method not stated, columns do not add up) |
| Fiverr | Revenue $90.9 million, −15.8%; marketplace revenue −24.7%; annual active buyers 2.4 million, −25.8% from 3.3 million; CEO: "the landscape shifts from traditional search toward GEO" (a sharper "going to be dead very, very soon" on search appears only in an unofficial transcript relayed by FourWeekMBA: Unverified) | Q3 2026 (2026-10-29) | [Staffing Industry Analysts, *secondary*](https://www.staffingindustry.com/news/global-daily-news/fiverr-q3-revenue-falls-158-amid-downturn-in-marketplace-segment); Fiverr's own page 403 |
| Malt (EU) | Demand for AI agents 60× year on year; AI-engineer freelancer pool +229%; searches for AI agents 26×; agent-skill supply +2,420%, "less than half" demand growth; the same page also prints "5,8000%" for agent demand; about 1 million freelancers | 12 months to mid-2026 | [Consultancy.uk, 2026-07-20, *secondary*](https://www.consultancy.uk/news/44967/uk-struggling-to-keep-pace-with-demand-for-specialist-ai-agent-talent) |

**Inference:**
- AI work on Upwork is growing while the platform shrinks: AI-skilled GSV of roughly $112 million a quarter is about 12% of the total (arithmetic on the 8-K). The growth is real but sits inside a marketplace losing clients, partly to AI itself.
- What Malt's 60× measures, and from what base, is not stated (searches are given separately, at 26×); it is not paid volume.
- The no-code automation niche that the "AI automation agency" wave sold (n8n, Zapier, Make) shows, on the one series found, a peak in summer 2025 and a decline since. Unverified, but it is the only time series found, and it points against a still-rising gold rush.

### 3.2 Rates

| Source | Rate | Basis |
|---|---|---|
| Upwork posted budgets (UpHunt) | Median ranges: AI agent builder $15–35/h, AI automation and chatbot/voice $15–30/h, AI consultant and AI developer $20–40/h, against $10–25/h for non-AI jobs; 24.2% of AI-consultant ranges top out at $100+/h vs 6.6% of non-AI jobs | Client-set ranges, not paid rates ([UpHunt](https://uphunt.io/blog/upwork-ai-consultant-hourly-rate-2026-data)) |
| Clutch, AI development firms | Average project $120,594; typical project $10,000–49,999; most firms $25–49/h, US and some EU countries $50–99/h; typical timeline 10 months | Verified client reviews, page updated 2026-09-21 ([Clutch](https://clutch.co/developers/artificial-intelligence/pricing)) |
| Lemon.io (vendor) | "AI API Integrator" role $90–180/h; $40–250+/h across its four AI roles | Vendor press release, 2026-04-16 ([Fortune press-release page](https://fortune.com/press-releases/lemon-io-ai-engineering-roles-2026-2026-04-16/)); Unverified |
| freelancermap, DACH consultants | Median about €120/h net, middle half €100–135; "Berater mit und ohne KI-Einsatz liegen gleichauf bei 120 €" | Self-selected survey, sample size not disclosed on the page, 2026-07-16 ([freelancermap](https://www.freelancermap.de/blog/stundensatz-unternehmensberater-consultant-freelancer/)); the €103 all-freelancer average is in `SIL-08 → §3.2` |
| Fractional chief AI officer | $150–250/h, about $7,800–13,000 a month at 13 h/week | Platform benchmark (Go Fractional, page 403; figures from search summary) — Unverified |
| France, AI specialists | €750–1,500/day | Unverified (`SIL-08 → §3.2`) |

**Inference:**
- Two markets share the word "AI". On open marketplaces the posted median for agent, automation and chatbot work is $15–35 an hour: a small premium over non-AI posts ($10–25), but below an EU developer's normal rate. Above that sit consultancies (Clutch's $120,000 average project) and network-sold consultants (DACH €120/h, Liu's $20,000–50,000 proposals in `SIL-08 → §3.1`).
- The freelancermap finding that consultants who use AI charge the same as those who do not is the clearest EU sign that "AI" by itself is not yet a price lever for generalists; it is an efficiency lever.

---

## 4. SMBs: what they ask for, and what they pay

### 4.1 Adoption and the expertise gap

- **EU:** 20.0% of enterprises with 10+ employees used AI in 2025, up from 13.5%; **Romania 5.2%, the lowest listed** ([Eurostat, 2025-12-11](https://ec.europa.eu/eurostat/web/products-eurostat-news/w/ddn-20251211-2)). Small enterprises 17%, large 55% ([Statistics Explained, via search summary](https://ec.europa.eu/eurostat/statistics-explained/index.php/Use_of_artificial_intelligence_in_enterprises); Unverified, the size table was not loaded). "Lack of technical expertise" is the most-cited barrier, around 10.5% of firms with 50–249 employees ([Euronews, 2026-05-25, *secondary*, denominator not stated](https://euronews.com/next/2026/05/25/why-european-businesses-are-not-using-ai-tools)); among firms that considered AI and did not adopt it the share is reported as about 70% (Unverified: secondary analyses of Eurostat's `isoc_eb_ai`).
- **US:** Census BTOS put AI use at 19.8% of businesses as of May 2026; use rose among firms with 20+ employees but "did not change significantly among firms with fewer than 20" ([Census, 2026-05](https://census.gov/library/stories/2026/05/ai-use-businesses.html)). Documented.
- **Hiring concentration:** by November 2025 only 5.7% of firms had any AI-related posting on Indeed, and "almost 90% of all AI-related postings came from just 1% of companies" ([Indeed Hiring Lab, 2026-01-16](https://hiringlab.indeed.com/2026/01/16/ai-adoption-accelerating-still-concentrated-among-largest-firms/)). Documented.
- **Want help:** Goldman Sachs' 10,000 Small Businesses survey: 76% use AI, 14% have it "fully integrated" into core operations, 73% would benefit from more training and implementation resources ([CPA Practice Advisor, 2026-03-17, *secondary*](https://www.cpapracticeadvisor.com/2026/03/17/small-businesses-adopt-ai-but-need-training-and-support-to-fully-use-it/179886/)). No spending figure.

### 4.2 AI also replaces the outside help SMBs used to buy

PYMNTS Intelligence, 533 US SMBs, August 2026: frequent AI users estimate savings of 16% of revenue "by using the technology instead of paying for outside help"; among the 474 AI users, 12% decided against hiring a freelancer or contractor directly, and about 10% each against an online-platform freelancer, a staffing agency or a professional-services firm; 25% decided against hiring in at least one of five categories, which include full-time employees; 9.0% ended or did not renew an arrangement ([PYMNTS, October 2026](https://www.pymnts.com/report/study/ai-goes-to-work-how-smbs-grow-without-growing-payroll/)). Documented; owner estimates, not audited.

**Inference:** the SMB expertise gap shows as wanting training, not as a budget line for consultants. Meanwhile about 10–12% of AI-using SMBs, per category, report skipping a hire of outside help (25% across five categories including staff). The SMB services pocket is real but contested by the tools themselves.

### 4.3 What a productised SMB offer costs, by example

| Offer | Price found | Source |
|---|---|---|
| AI dental receptionist, UK | £150–800 a month plus £500–3,000 setup | [Lilach Bullock blog](https://www.lilachbullock.com/how-much-does-a-dental-ai-receptionist-cost/) — Unverified, blog |
| AI receptionist, flat-rate products | $49–199 a month | [WellnessLiving blog](https://www.wellnessliving.com/blog/virtual-receptionist-pricing-costs-models/) — Unverified, vendor |

**Inference:** productised voice and receptionist offers already sell as software at $49–800 a month, so an agency that builds them on Vapi or Synthflow competes with SaaS priced at its own monthly retainer. The services that hold a higher price are ones tied to a company's own systems and data (integration, evaluation, workflow change), which is also what Anthropic's Services Track names as "the real work" ([Anthropic](https://www.anthropic.com/news/services-track-partner-hub)).

---

## 5. Durable business or gold rush

### 5.1 What the agency side reports

- An unnamed founder on the GrowwStacks blog (2026-01-20) reports peaking at $80,000 a month from "15 active clients on retainer", keeping under 30% after $56,000 of contractor cost, and shutting down because "custom AI projects did not scale" and off-the-shelf tools made many services quick to set up; the author found Cursor faster than delegating to developers ([GrowwStacks](https://growwstacks.com/blog/why-im-shutting-down-my-80k-month-ai-agency/)). Unverified: self-reported, and the page markets the company's next offer.
- A Texas n8n consultant reports 50 projects and 20 regular clients in a year, targeting firms with $1 million+ revenue and 10+ staff; prices not visible ([Skool post, April 2025](https://www.skool.com/ai-automation-society/my-learnings-after-1-year-50-projects-20-regular-clients-with-n8n)). Unverified.
- Course-seller and community titles ("The AI Automation Gold Rush Has 18 Months Left", [Skool](https://www.skool.com/learn-ai/the-ai-automation-gold-rush-has-18-months-left)) are the main publishers of agency success figures. **Inference:** the loudest revenue claims come from people who sell the training to start an agency, which is the survivorship and incentive problem in its strongest form.
- Marketing-agency data (not AI agencies): 40% of US SMBs that outsource marketing discontinued or switched agency; 56% of that churn came within 6–12 months; 60% cited lack of ROI (500 SMB owners, April 2025; [vcita, 2025-07-15](https://www.vcita.com/press/smb-survey-highlights-marketing-agency-churn)). Around a third of 180+ agencies were asked for an "AI discount" ([Productive, 2025-11-21](https://productive.io/blog/agencies-in-the-ai-era/)). Documented; vendor surveys of their own users.

### 5.2 Failures and absorption

- **Builder.ai**, sold as AI app development, entered insolvency in 2025 after audited 2024 revenue was reportedly cut from $220 million to about $55 million and its "AI" was reported to rely on about 700 engineers ([Bloomberg, 2025-07-30, *secondary*](https://www.bloomberg.com/news/features/2025-07-30/startup-builder-ai-goes-from-1-5-billion-unicorn-to-bankruptcy)). Figures Unverified (sources differ).
- **Absorption:** Tomoro (to OpenAI), Fractional AI (to Ode), Faculty (to Accenture) — §1.1 and §2. Documented. **Inference:** the successful boutiques of 2024–2025 became the labs' and integrators' delivery arms in 2026; that is a good exit for them and a sign that the independent tier is consolidating.
- No closure rate for AI agencies exists in any source found (see method).

### 5.3 What the evidence says is durable

| Signal | Points to | Kind |
|---|---|---|
| Accenture AI bookings, labs' DeployCo and Ode, FDE postings | Enterprise implementation budgets are large and growing | Documented |
| Labs acquiring boutiques; partner tiers of 10+ certified staff | The top of that market is captured by firms with headcount | Documented; Inference |
| Upwork AI-skills GSV +55%, Malt 60× | Freelance AI demand grows, but in shrinking marketplaces and at low posted rates | Documented; Inference |
| n8n/Zapier/Make job counts down since mid-2025 | Generic no-code automation is past its peak on Upwork | Unverified |
| Indian IT price cuts of 25–30%; DACH consultants with or without AI at the same rate | Generic AI-assisted delivery is deflationary, not a premium | Documented *(secondary)* |
| PYMNTS: about 10–12% per category of outside help skipped (25% across five categories including staff); Ode aimed at mid-sized companies | SMB services demand is partly eaten by the tools; the mid-market is now a lab venture's stated target | Documented |
| a16z "trading margin for moat"; Distyl, Invisible | Services as the wedge for a product company (funded, not solo) | Documented; Inference |

**Inference, overall:** the durable part is implementation tied to a buyer's own systems, data and accountability: evaluation, integration, workflow redesign, regulated settings. It is durable for firms that can carry contracts, liability and a team, and the labs now compete there directly, at the mid-market as well as the top. The gold-rush part is generic agent, chatbot and automation building sold to SMBs on marketplaces and through course-taught agencies: low posted rates, falling tool-specific volume, agency churn (40% of outsourcing SMBs in marketing, the nearest data), and products that turn into $49–800-a-month SaaS.

---

## 6. Demand pockets for AI services, summarised

All judgements in the last two columns are **Inference**; fork 08 owns the fit to the maintainer.

| Pocket | Buyer | Price evidence | Who wins today | Solo / tiny-team precedent in this research |
|---|---|---|---|---|
| Enterprise AI implementation (FDE-style) | Large enterprises, PE portfolios | Accenture $5.9bn AI bookings (FY2025) | Integrators, labs' ventures, funded FDE start-ups | None solo; boutiques were acquired |
| Mid-market integration and evaluation | 50–1,000-staff firms | Clutch $10k–50k projects; Liu's $20k–50k proposals (`SIL-08`) | Agencies of 10–200; Ode with Anthropic targets mid-sized companies by its own announcement (Documented) | Network-sold consultants (Liu, `SIL-08 → §2`) |
| Fractional AI lead | SMB and mid-market leadership | $7.8k–13k a month (Unverified) | Individuals with a track record | Platform benchmarks only; no named income |
| Training and enablement | Teams adopting coding agents and copilots | £4,800 per 21-hour group (`SIL-08`) | Training firms, ambassadors with audience | ClaudeLog, NobleProg (`SIL-08 → §3.1`) |
| Marketplace agent/automation gigs | SMBs, start-ups | $15–35/h posted medians | High-volume, low-cost freelancers | Self-reported only |
| Productised SMB agents (voice, receptionist, lead-gen) | Clinics, trades, local services | $49–800 a month as SaaS; setup £500–3,000 | Vertical SaaS | Self-reported only; one agency pivoted to pay-per-appointment |

---

## Open questions

1. **Does a buyer in reach pay for integration work at a mid-market price?** Only proposals sent to named firms settle it; no survey measures SMB budget for outside AI help.
2. **Is the Upwork automation decline real?** A second, neutral time series of n8n/agent job counts (or Upwork's own category data) is needed; the only one found is an agency's scrape.
3. **Can a sole trader reach any lab partner channel?** The Claude Services Track's lowest tier needs 10 certified individuals; whether the directory or co-selling helps a one-person firm is untested (`SIL-08` open question 4).
4. **What is the EU rate for named AI-integration work, as opposed to generalist consulting?** Malt and freelancermap publish demand and general rates, not an AI-integration rate.
5. **How fast does Ode reach the 50–1,000-staff tier in practice?** Its target is announced; its capacity (about 100 engineers) and pricing are not, so whether it leaves room below a certain deal size is unknown.
6. **Romania and CEE:** with 5.2% AI adoption, is the local SMB market a gap to serve or a sign of no budget? No figure was found either way.

## Fork verdict

Demand for AI work sold as services is documented and large at the enterprise end: Accenture's AI bookings, the labs' new implementation ventures, and forward-deployed postings up "more than 1,000%" year on year all show companies committing budget to getting AI into production. Integrators and OpenAI and Anthropic are capturing that end in 2026: they bought the boutiques and set partner tiers no one-person firm meets. The mid-market is not a refuge. Anthropic's own announcement aims Ode at "mid-sized companies across sectors", so the pocket the first draft called most durable is now the stated target of a lab-backed venture. On freelance marketplaces AI demand grows (Upwork AI-skilled GSV +55%, Malt agent demand 60× on an unstated measure), but inside platforms losing clients and buyers, at posted medians of $15–35 an hour, a small premium over non-AI posts. Generic automation building shows signs of a passing rush: falling tool-specific job counts (unverified), 40% agency churn among outsourcing SMBs in the nearest (marketing) data, and about 10–12% of AI-using SMBs per category skipping a hire of outside help. What remains durable is integration, evaluation and training tied to a buyer's own systems, sold through a network at $10,000–50,000 a project; the only EU hourly figure, €100–135, is a generalist consultant rate, not a price for this work, and every solo precedent had an audience first (`SIL-08`). Confidence is moderate on the enterprise and lab picture (filings and primary announcements) and low on SMB and agency economics, where nearly every figure is self-reported by sellers of courses or tools and no failure rate exists.

## Review response

- **MF1, PYMNTS:** applied. §4.2 gives the per-category figures (12%; about 10% each) and says the 25% spans five categories including full-time staff; the §4.2 Inference, the §5.3 row and the verdict now say about 10–12% per category.
- **MF2, vcita:** applied. §5.1 reads 40% churned, 56% of that churn within 6–12 months, 60% lack of ROI, with sample and dates; the verdict uses 40% and labels it marketing-agency data.
- **MF3, Ode and the mid-market:** applied. §2 cites Anthropic's 2026-05-04 announcement (mid-sized companies, Partner Network membership, CFO quote) and dates the Fractional AI deal 2026-05-20/21 (Business Wire refused the fetch, so that date rests on the review); §2 Inference, §5.3 and §6 mark the target Documented; open question 5 replaced. **The verdict moved:** mid-market integration is no longer called the most durable open pocket; it is named as a lab venture's stated target.
- **SF1, Menlo:** applied: 2024 split, 495 respondents, field dates and the inference footnote, Documented (checked on the page).
- **SF2, MIT:** applied: Fortune's wording quoted, no 33% stated, the "support for buying implementation help" claim dropped.
- **SF3, Malt:** applied: measure and base unknown, searches 26×, the "5,8000%" figure noted, company count dropped.
- **SF4, freelancermap:** applied: the verdict calls €100–135 a generalist rate; §3.2 notes the undisclosed sample.
- **SF5, fork numbering:** applied: fit points to fork 08; fork 07 named as buyer-side demand.
- **SF6, Invisible:** applied: page wording used; growth wording and valuation dropped.
- **SF7, Productive 13%:** applied: dropped; "around a third" of 180+ agencies kept, dated.
- **SF8, Lemon.io:** applied: role named, full span given.
- **SF9, Fiverr:** applied: paraphrase removed, the GEO quote from SIA used, the stronger quote attributed and marked Unverified, active buyers −25.8% added (checked on the SIA page).
- **SF10, General Catalyst:** applied: figures moved to PE Wire (checked, `.com`, 2025-08-14), exact wording, row dated 2025-08.
- **NtH1, Upwork baseline:** applied in §3.2, its Inference and the verdict.
- **NtH2, GoHighLevel:** applied: 561 → 687 and the 53,786 sample.
- **NtH3, FDE figure:** applied: "more than 1,000%" as Fortune gives it.
- **NtH4, Census:** applied: Documented.
- **NtH5, Distyl:** applied: "post-money" dropped, dated 2025-09-22, "on track for 8x" added.
- **NtH6, Romania:** applied: "lowest listed".
