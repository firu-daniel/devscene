# AI demand research — Demand side: what buyers ask for and pay for

**Who reads this:** the maintainer, deciding what (if anything) to build or sell; the fork 08 author, who sets this file against forks 01–06; the synthesis author. **It owns:** demand seen from the buyer's side: where companies, public bodies and individuals put money for AI, what they say they want and lack, and whether they want a product or a person. Each demand pocket is ranked by strength of evidence and tagged with who supplies it today and how well. **It does not own:** start-up revenue league tables (01), deeper enterprise survey work (02), consumer app revenue detail (03), named small-team precedents (04), agency and freelance economics (05), failure and squeeze analysis (06), or fit to the maintainer (08). This fork was written without reading forks 01–06.

## How this was researched

- **Date.** All web sources were retrieved on 2026-11-29. Every figure below carries its own date.
- **Route.** I used buyer-side sources only:
  - spend panels (Ramp);
  - buyer surveys (Menlo enterprise and consumer, Gartner service leaders, Eurostat, AMA, Clio, SMB surveys);
  - freelance-marketplace demand (Upwork, Malt, Fiverr);
  - job posts (Indeed Hiring Lab);
  - public procurement (TED through its public search API, Tussell for the UK, GSA for the US).
- **Own TED query.** I used `POST https://api.ted.europa.eu/v3/notices/search` with queries of the form `FT~("<phrase>") AND PD>=YYYY0101 AND PD<=YYYY1128`.
  - **Phrases.** "Artificial intelligence" in 21 phrasings covering BG, CS, DA/NO, DE, EL, EN, ES/PT, ET, FI, FR, HR, HU, IT, LT, LV, NL, PL, RO, SK, SL and SV, combined with `OR` so that each notice counts once.
  - **Matching.** The full-text search is stemmed and accent-folded. "inteligencia artificial" therefore also matches Portuguese notices: 42 of its 364 hits in 2026 have a Portuguese buyer.
  - **Titles.** I pulled the 256 notices matching the English phrase in 2026 and classified them by hand on the buyer's own title, the part after the `Country – <CPV label> –` prefix.
  - **What the counts are.** They are the API's own totals (Documented). Any reading of them is Inference. Notices are not spend: one procedure produces several notices (prior information, contract, award, modification), and I summed no values.
- **Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`:
  - **Documented:** a source states it, with a URL given.
  - **Inference:** my own conclusion.
  - **Unverified:** only a secondary source states it, the figure is self-reported with no check, or sources disagree.

  Vendor-commissioned surveys count as Documented for what the survey says, and the vendor interest is flagged. A survey records what respondents claim, not what they pay.
- **Conflicts of interest.** Menlo Ventures invests in Anthropic and in several companies it names, and marks them with an asterisk in its report PDFs. Ramp, Upwork, Malt and Fiverr sell into the markets they measure.
- **Searches that found nothing usable:**
  - an "Ask HN" thread on paid AI tools;
  - a KLAS figure for the share of ambient scribes deployed;
  - spend on EU AI Act consultants;
  - an independent survey of AI receptionist adoption;
  - a broadcaster survey with an AI-tagging budget line.

  These pages returned HTTP 403 and are cited through secondary press or search summaries, marked Unverified: Upwork (both pages), Gartner, Clio, Fiverr Q3 2026.

  SAM.gov (which needs an API key), Google Trends and app-store reviews were not examined. Their signals are absent here, not negative.

## 1. Where paid money goes

### Enterprise (US-centred)

Menlo's 2026 report rests on a survey of nearly 400 US enterprise decision-makers, fielded by Morning Consult on 8–26 September 2026, plus a bottom-up model. Figures are annualised run rates (Documented, [Menlo 2026 State of Enterprise AI, 2026-11-03](https://menlovc.com/wp-content/uploads/2026/11/menlo_ventures_enterprise_ai_report-2026-110326.pdf)).

| Category (application layer) | Run rate, Sept 2026 | Growth vs 2025 | Who captures it |
|---|---|---|---|
| Coding | $34.0B | 7.7x | Claude Code and Codex $24.0B (70%); 96% AI-native |
| Enterprise chatbots / workplace assistants | $25.0B | 3.0x | Labs' own apps $15.5B (62%) |
| Healthcare (vertical) | $3.7B | 2.5x | OpenEvidence, ambient scribes (Abridge) |
| Customer success / support | $2.7B | 4.3x | Sierra, Decagon; incumbents lead overall |
| Legal (vertical) | $1.8B | 2.8x | Harvey, Legora |
| IT | $1.6B | 2.3x | Serval named as AI-native example; incumbents 91% (ServiceNow) |
| Sales | $1.4B | 3.6x | Clay, Monaco |
| Marketing | $1.2B | 1.8x | Incumbents lead |
| HR | $0.9B | 2.5x | Incumbents 68% (Workday) |
| Total application layer | $77.3B | 4.1x (from $19B) | Labs $40.0B; AI-natives 77% |

Further points from the same report (Documented):

- Coding and chatbots make up 76% of application spend.
- The three labs take 69% of the $176.8B spent on deploying AI.
- New budgets funded 55% of the incremental spend. Of the 22% that came from software budgets, 9 points ($12.6B) moved to AI-native vendors.
- Average spend reached 4.7x the 2025 level against a planned 1.9x. The median reached 2.2x against a planned 1.8x.
- Enterprise adoption rose from 55% to 65%.

*Inference:* enterprise money goes first to coding agents and general assistants, and the labs sell both directly. Outside those two, each function is a $1–4B market. Incumbents keep the functions where AI must sit inside a system of record.

### Business spend panels

Ramp's card and bill-pay data records payments by US businesses on Ramp; it is not a survey. In August 2026, 43.8% of them paid Anthropic and 39.8% paid OpenAI, and new adoption is "decelerating". The effective token price fell 41%, from a March 2026 peak of $1.15 to $0.68 per million. 6.4% of AI-spending businesses use open-source models, which is 3.6% of all businesses. Per-employee spend in the top 1% of firms fell 9.7% from July to August 2026. That is one month for a small group, and Ramp itself flags it as volatile (Documented, [Ramp AI Index, September 2026](https://ramp.com/data/ai-index-sept-2026)). Free use is invisible to Ramp.

### European enterprises

Eurostat, 2025, enterprises with 10 or more employees (Documented, [Eurostat Statistics Explained, extracted December 2025](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Use_of_artificial_intelligence_in_enterprises)):

- 19.95% use AI: 17% of small firms, 30.36% of medium and 55.03% of large.
- Romania is lowest at 5.21%; Denmark is highest at 42.03%.
- Top technologies are text mining (11.75%), generating images, video or audio (9.55%) and language generation (8.76%).
- Top purposes are marketing or sales (34.70%) and business administration (31.05%).
- Among firms that considered AI, the reasons for not using it are lack of expertise (70.89%), unclear legal consequences (52.52%) and data protection (48.83%). Only 20.68% said it was not useful.

*Inference:* for European small firms the stated block is know-how and legal certainty, not a missing product.

### SMBs (US surveys, all vendor-commissioned)

- **Thryv** (561 owners, April 2026). 66% use AI, 53% spend at least $100 a month on AI tools, and 70% say they need more training (Documented, vendor survey, [CPA Practice Advisor, 2026-07-14](https://www.cpapracticeadvisor.com/2026/07/14/ai-adoption-continues-to-rise-but-70-say-they-need-more-training/186565/)).
- **Adobe Express / Talker Research** (1,000 owners, 29 April–3 May 2026). The tasks owners most want to hand off are bookkeeping and finance (25%), marketing (21%) and social media (18%). 41% name cost as the main barrier to outsourcing creative work (fetched by WebFetch; Documented, vendor survey, [Adobe, 2026-06-22](https://www.adobe.com/express/learn/blog/survey-small-business-owners-wear-many-hats)).

### Consumers

Menlo's consumer survey covers 5,067 US adults (Documented, [Menlo 2026 State of Consumer AI, 2026-09-15](https://menlovc.com/wp-content/uploads/2026/09/menlo_ventures_consumer_ai_report-2026.pdf)):

- Global consumer spend is an estimated $40B, up from $12B, while US adult use rose only from 61% to 64%.
- 55% of AI users pay for at least one product. The typical payer spends $20–49 a month, and the 14% who spend $100 or more a month bring 60% of spend.
- 96% use a general assistant. Reach: ChatGPT 60%, Gemini 58%, Claude 20%. 75% also use a specialised tool.
- Health questions rose from 14% to 25% of users, but 63% prefer a human for diagnosis.
- Accuracy (45%) and trust (40%) now rank ahead of ease of use (32%).

Against 2025's global "3% pay" estimate, the direction is Documented; the size of the jump is Unverified, because the definitions differ.

### Public buyers

**TED: own query.** The counts are Documented; every reading of them is Inference.

- **Notices mentioning AI.** De-duplicated across the 21 phrases, 1,844 notices in 1 January–28 November 2025 and 2,602 in the same span of 2026 mention "artificial intelligence", a rise of 41%. All TED notices in the 2026 span number 828,126.
- **Share.** The AI share, 0.31%, is a lower bound: notices that use only "AI", "KI" or "IA" are missed.
- **Coverage.** TED is not EU-only. Norway (EEA) is the buyer on 74 of the 256 English-phrase notices, and Iceland, Switzerland and North Macedonia also appear.
- **A full-text mention is not an AI purchase.** Only 73 of the 256 English-phrase notices name AI (or ML, chatbots, generative AI, a model) in the buyer's own title. The rest mention it only in the body, for example "Supporting moth monitoring under the Nature Restoration Regulation" or "EPJ Nursing and care for Vardø municipality". I know of no AI-specific CPV code, so the CPV label cannot flag an AI purchase (Inference). My earlier reading that "about half" of AI tenders were consultancy came from generic CPV labels such as "IT services: consulting…", and is withdrawn.

The 73 AI-titled notices are about 51 distinct procedures. Ireland is the buyer on 20 of the 73. Classified by hand:

| What the buyer procures | Procedures | Examples (own titles) |
|---|---|---|
| An AI application or AI-delivered service | 18 | multilingual chatbots (BE), "AI-chatbot" (NL), a generative assistant for DFØ (NO), "Procurement of ki-tool Claude" (NO), AI ECG analysis (MT), AI cardiac ultrasound (IE) |
| Expert, consultancy, training or framework services | 13 | "Enterprise AI Adoption and Capability Development Services" (IE), DPO and AI consultancy (IE), AI literacy training (IE) |
| Research, studies, observatories, campaigns | 9 | firm-level case studies on AI use, AI Observatory, "AI for All" campaign (MT) |
| Compute and infrastructure | 7 | GPU framework (IE), HPC&AI (GR), AI inference hardware (DE), AI Gigafactories (LU) |
| Incidental (AI in the title, not bought) | 4 | eBook collections on AI, lab consumables for an AI project |

*Inference:* among notices that are about AI, an application or AI-delivered service is procured slightly more often than advice or training. The numbers are small, and no values are measured.

**Romania.** In a sample of 100 of the 185 Romanian-phrase notices for 2026, most are hardware and lab equipment for EU-funded research projects, medical devices with AI modules, and digitalisation builds. Software packages and development make up about 29 by CPV label. *Inference:* Romanian public AI demand is mostly grant-funded equipment and system builds, mostly not purchases of AI software.

**UK.** Tussell counts 435 AI contracts worth £699m in 2025 ([Tussell, 2026-02-23](https://www.tussell.com/insights/public-sector-ai-market-analysis-2026)). Its live tracker is reported as showing £1.18bn across 521 contracts. The two disagree (Unverified).

**US.** GSA's OneGov route buys lab products centrally. Its 27-month ChatGPT offer, with a 50% discount on token-based usage, is "expected to take effect Oct. 1, 2026" ([GSA, 2026-09-10](https://www.gsa.gov/about-gsa/newsroom/news-releases/gsa-expands-onegov-ai-offerings-with-discounted-openais-chatgpt-09102026)). With the Norwegian Claude notice, public buyers buy lab products directly.

## 2. Stated demand: what buyers say they want and do not get

**Customer service: money is flowing, results are not.**

- Service leaders' AI spend rose 38% while their budgets rose 2%.
- 4% of service organisations have achieved the ROI they expected, and 24% report any positive ROI.
- 7% have rehired after cuts, and 11% plan to.
- AI-forward firms invest about 1.8x more in data and knowledge management than in AI use cases.

All Gartner via press, Unverified ([CMSWire](https://www.cmswire.com/customer-experience/just-4-of-customer-service-leaders-hit-their-expected-automation-returns/), [DestinationCRM](https://www.destinationcrm.com/Articles/CRM-Insights/Insight/Customer-Service-AI-Spending-Surges-Amid-Budget-Stagnation-176758.aspx)). Gartner also reports that 87% of customers say a human must be available (search summary of [Gartner, 2026-08-04](https://www.gartner.com/en/newsroom/press-releases/2026-08-04-gartner-survey-finds-87-percent-of-customers-say-companies-using-genai-for-customer-service-must-provide-access-to-a-human-agent0), Unverified). Klarna resumed hiring human agents in May 2025 after its CEO said cost had been "a too predominant evaluation factor" (secondary, [Entrepreneur](https://www.entrepreneur.com/business-news/klarna-ceo-reverses-course-by-hiring-more-humans-not-ai/491396)).

*Inference:* buyers want resolution quality and a human fallback, and most have not got them from what they bought.

**Systems that learn the workflow.** MIT NANDA (2025) found 5% of integrated pilots extracting millions in value. It blames systems that "do not retain feedback, adapt to context, or improve over time", and says that buyers who succeed purchase "like BPO customers". Workers at over 90% of firms use personal AI tools, while only 40% of firms bought an official subscription (secondary, [The Register, 2025-08-18](https://www.theregister.com/2025/08/18/generative_ai_zero_return_95_percent)). The sample is small and the report is widely criticised (Unverified as a market rate).

**Trust and human escalation.**

- Consumers who do not use AI cite distrust (70%), privacy (76%) and a preference for a person (83%).
- 36% of consumers back away from content they know is AI-generated, against 14% drawn to it (Documented, Menlo consumer 2026).
- Physicians want validation (88%), privacy (86%) and training (92%) ([AMA, 2026-03-12](https://ama-assn.org/press-center/ama-press-releases/ama-ai-usage-among-doctors-doubles-confidence-technology-grows), search summary, Unverified).

**Sovereignty and compliance (EU).**

- **Stated.** 62% of European organisations say they seek sovereign solutions (Accenture, July–August 2025; secondary, [Barchart](https://www.barchart.com/story/news/35855716/europe-seeking-greater-ai-sovereignty-accenture-report-finds), Unverified). 18% of European employers feel ready for the AI Act (Littler 2025, Unverified).
- **Paid.** Much smaller:
  - open-source models take 4% of enterprise model spend against 19% of tokens (Menlo 2026);
  - 3.6% of Ramp businesses use open-source models;
  - Malt reports demand for Azure OpenAI up 500%, "as companies seek the procurement ease and compliance-ready environments of established providers" (Documented, [Malt Tech Trends 2026 mini report](https://pages.malt.com/hubfs/Malt-Tech-Trends-2026/Malt-Tech-Trends-2026-Mini-Report-EN.pdf)).

*Inference:* the paid sovereignty need is met mostly by hyperscaler EU regions, not by self-hosted stacks.

**Finance back office.** Two surveys disagree. SAP Concur's sponsored IFOL report says 77% of organisations enter invoices manually. A Kickstand survey (August 2026) has 31% calling their accounts payable "fully automated" (both secondary, Unverified). *Inference:* the pain is widely stated but measured inconsistently, by incumbents who sell into it.

## 3. Demand for people, not products

Outside coding, a strong buyer-side signal is demand for a person who can make AI work.

- **Malt (Europe).** The report covers about 950,000 freelancers and over 90,000 companies (Documented, Malt mini report):
  - AI-agent demand "multiplied by 60 vs 2024", and searches rose 26x (the base year for searches is not stated).
  - n8n grew 14x, to about Java's project volume. Malt credits its open-source, on-premise option for winning SMBs.
  - Demand for AI-regulation expertise rose 380%, and FinOps 72%.
  - Fractional tech leadership is the fastest-growing category (+23%).
  - Demand for AI-skilled freelancers more than doubled in firms under 1,000 staff, against +25% in larger ones.
  - Projects split 45% LLM integration, 30% RAG, 15% agents and 7% MLOps.
  - 22% of non-tech briefs require AI skills.
- **Upwork (US, calendar 2025).** AI-named skills grew 109%, against 23% for other skills. The fastest were AI video (+329%), AI integration (+178%), data annotation (+154%) and chatbot development (+71%). These are growth rates, not volumes ([Upwork press release, 2026-02-04](https://www.upwork.com/press/releases/upworks-in-demand-skills-2026-demand-for-top-ai-skills-more-than-doubles-as-ai-is-embedded-into-everyday-work); 403, read through press summaries, Unverified). In mid-2026, "AI UGC" and AI video ads led AI search growth (Unverified, [search summary](https://www.upwork.com/research/upwork-monthly-hiring-insights-july-2026)).
- **Fiverr.** AI-related demand grew in Video and Animation (+278%) and Programming and Tech (+94%), against Data at +3%. "Claude Code specialists" rose 938% in six months ([press release via Finviz](https://finviz.com/news/360535/businesses-race-to-hire-claude-code-specialists-as-demand-surges-938), Unverified).

  Annual active buyers fell 25.8%, to 2.4M at 30 September 2026, and marketplace revenue fell 24.7% ([Fiverr Q3 2026](https://www.fiverr.com/news/q3-2026-earnings), 403, search summary, Unverified). The CEO links this to AI automating simple tasks (secondary). *Inference:* the fall is consistent with AI emptying simple-task categories. It is also consistent with Fiverr's own shift upmarket toward services, and this fork cannot separate the two.
- **Jobs.** About 8.3% of US standardised job titles on Indeed reference AI, against 2.6% in early 2022. Forward-deployed engineer postings in India grew about 19x in a year ([Indeed Hiring Lab](https://www.hiringlab.org/2026/01/22/january-labor-market-update-jobs-mentioning-ai-are-growing-amid-broader-hiring-weakness), secondary summaries, Unverified). Menlo names forward-deployed engineers and "agent PMs" as how Sierra and Decagon win, and says 91% of builders that post-train use outside partners (Documented).
- **Public buyers.** About 13 of the 51 AI-titled TED procedures buy expert, consultancy or training services, a minority against the 18 that buy an application or service (Section 1). Public tenders show that this demand exists but do not show that it dominates.
- **Barriers.** Eurostat (70.89%) and Thryv (70%) both put lack of expertise or training first.

*Inference:* the demand for help is broad, recent and partly a gold rush. Malt's 60x and Upwork's 329% are growth rates from small bases.

## 4. Ranked demand pockets

The rank goes by strength of paid evidence. The service-quality calls are Inference:

- **Served:** buyers pay, and report that it works.
- **Under-served:** buyers pay or state a need, but outcomes or reach fall short.

| # | Pocket | Strongest paid evidence | Buyer wants | Supply today | Service |
|---|---|---|---|---|---|
| 1 | Coding agents, AI app building | $34.0B (Menlo 2026) | Product | Labs (70%), Cursor, Cognition, Factory, Lovable | Served |
| 2 | Workplace assistants | $25.0B (Menlo 2026); 43.8% / 39.8% of Ramp businesses pay Anthropic / OpenAI | Product | Labs, Microsoft; public buyers buy direct (GSA, TED Norway) | Served |
| 3 | Consumer assistants and subscriptions | $40B; 55% of US users pay (Menlo 2026) | Product | Labs | Served |
| 4 | Clinical documentation | $3.7B healthcare (Menlo); 62.6% of Epic hospitals had an ambient tool by June 2025 ([AJMC](https://www.ajmc.com/view/ambient-ai-tool-adoption-in-us-hospitals-and-associated-factors)) | Product inside the EHR | DAX, Abridge and one other hold >80% of Epic installs; Epic launched AI Charting on 2026-02-04, with health systems piloting it ([STAT](https://www.statnews.com/2026/02/04/epic-ai-charting-ambient-scribe-abridge-microsoft/)) | Served; platform entering |
| 5 | Customer support automation | $2.7B (Menlo); spend +38% against budgets +2% (Gartner via press, Unverified) | Product plus forward-deployed people, human fallback | Sierra, Decagon, CX incumbents | Under-served on outcomes (4% expected ROI, Gartner via press, Unverified) |
| 6 | Implementation, integration, training | Malt agents 60x, n8n 14x; Upwork integration +178% (Unverified); about 70% lack expertise (Eurostat, Thryv) | A person or agency | Freelancers, agencies, consultancies, labs' FDEs | Under-served by stated need |
| 7 | Legal | $1.8B (Menlo); 71–75% of solo and small firms use AI, mostly general tools ([Clio 2025](https://www.clio.com/about/press/legal-trends-solo-small-law-firms-2025/), Unverified) | Product | Harvey, Legora; general assistants | Served at the top |
| 8 | AI video for marketing | Upwork AI video +329% (Unverified); Fiverr Video +278% (Unverified); 9.55% of EU firms generate media | A person using tools | Freelancers; funded tools | Served by tools; audience backlash (36%) |
| 9 | IT, HR, data in systems of record | IT $1.6B, HR $0.9B; incumbents 91% / 68% | Feature in the existing system | ServiceNow, Workday, Databricks | Served by incumbents |
| 10 | Sales research, CRM | $1.4B, 3.6x (Menlo) | Product | Clay, Monaco, CRM incumbents | Served |
| 11 | SMB back office | 25% want to hand off bookkeeping (Adobe) | Product in accounting tools, plus a person | Intuit, Xero, Concur, AP vendors | Under-served by stated pain; weak paid evidence |
| 12 | AI Act compliance, governance, FinOps | Malt AI-regulation +380%, FinOps +72% | A person | Law firms, Big Four, freelancers | Under-served by stated need; no spend figure |
| 13 | Public-sector AI | UK £699m / 435 contracts in 2025 (Tussell); TED notices mentioning AI +41% (counts, not spend) | Applications, lab licences, compute, some advice | Labs via central deals, integrators | Supplier size not measured |
| 14 | EU sovereign / self-hosted AI | Stated 62% (Unverified); paid: open source 4% of spend | Compliance-ready contracts | Azure OpenAI, hyperscaler EU regions, Mistral | Stated far above paid |
| 15 | SMB phone answering | Vendor surveys only (Vida, CallRail) | Product | Many vendors, Zoom, RingCentral | Unknown |
| 16 | Media archive and video metadata | Vendor surveys: 85% plan archive overhauls; 86% of 28 leaders cite metadata reformatting | Integrated product plus clean-up | MAM incumbents, Veritone, Moments Lab | Under-served by stated pain ([NewscastStudio](https://www.newscaststudio.com/2026/03/31/analysis-artificial-intelligence-finds-its-place-in-broadcast-workflows/)) |

## 5. Demand stated, but no product wins

These are Inference unless a source is named. Customer service (pocket 5) belongs here too: the gap there is in outcomes, not a missing product.

- **Systems that learn the buyer's context (MIT NANDA, secondary).** Buying "like BPO customers" favours a supplier accountable for business metrics; the visible winners are funded firms with forward-deployed engineers (Menlo).
- **Household-priced consumer AI.** Menlo says "almost nothing in consumer AI is priced or designed around the household yet", while 34% of payers have a family member or friend paying (Documented). This is one investor's observation, not proof of demand.
- **EU sovereignty as a self-hosted product.** Widely stated, little paid (pocket 14).
- **Small professional firms.** They use AI widely, but through general tools (Clio). No source shows whether they would pay for a vertical tool.

## 6. Counter-signals

- **Survivorship.** Spend tables show the winners' run rates, and Menlo invests in several of the winners it names.
  - Counterweights are Gartner's forecast that over 40% of agentic AI projects will be cancelled by the end of 2027 ([Gartner, 2025-06-25](https://www.gartner.com/en/newsroom/press-releases/2025-06-25-gartner-predicts-over-40-percent-of-agentic-ai-projects-will-be-canceled-by-end-of-2027), 403, Unverified) and MIT NANDA's 5% figure.
  - Both are methodologically weak.
- **Falling unit prices.**
  - The effective token price fell 41% from its March 2026 peak (Ramp).
  - Open-source token prices fell 3.3x (Menlo).
  - *Inference:* demand measured in tokens grows faster than demand measured in money.
- **Absorption.**
  - Epic is entering pocket 4.
  - The labs hold 70% of coding and 62% of assistant spend.
  - Incumbents gained share in nearly half of Menlo's categories in 2026 (Documented).
- **Services categories can empty.**
  - Fiverr's buyer fall (Unverified) fits AI taking over simple tasks, though other causes are possible (Section 3).
  - *Inference:* services demand moves to whatever AI cannot yet do alone.

## Open questions

1. **Does stated need for implementation help (pocket 6) pay enough to sustain a person?** This fork has growth rates, not volumes or day rates. Fork 05 may hold rates. The real test is bidding on actual briefs.
2. **Which customer-service failures can a small supplier fix?** Candidates are knowledge-base clean-up, escalation design and evaluation, as against work that needs a funded vendor's team. Settling this needs interviews with service leaders who report negative ROI.
3. **Is EU sovereignty a purchase or a checkbox?** It would take buyers who state it and then pay more, or wait longer, for self-hosting over an Azure EU contract. No source measures that trade-off.
4. **Who wins the 51 AI-titled TED procedures?** The award notices name suppliers, but I did not parse them for supplier size.
5. **Do small professional firms pay for vertical tools, and does media-archive demand (pocket 16) have a budget line?** No source answers either. Reviews, forums and search trends, not mined here, could move pockets 8, 11 and 15.

## Fork verdict

Seen from the buyer's side, paid AI demand in late 2026 is large and very concentrated. Coding agents ($34.0B) and general assistants ($25.0B) take 76% of US enterprise application spend, consumers spend about $40B, and the labs capture most of all three directly (Menlo, conflicted but primary). Outside those, the paid pockets are $1–4B each. Incumbents keep the ones where AI must sit in a system of record, and funded AI-natives win support, legal, healthcare and sales, while Epic is entering clinical documentation. Beyond products, there is demand for people who make AI work: integration, agents, n8n automation, AI video, compliance and training. It shows in Malt, in Upwork and Fiverr (both Unverified), and in Eurostat and the SMB surveys. Public tenders show it only as a minority, about 13 of 51 AI-titled TED procedures. That demand is measured in growth rates from small bases, and Fiverr's falling buyer count is consistent with such categories emptying, though it is not proof. The clearest demand stated but unmet is customer service, where spend rises while 4% of leaders report the ROI they expected (Gartner via press, Unverified). EU sovereignty is stated far above what is paid. I am fairly sure of the concentration. I am only moderately sure of the "people, not products" signal, now that the TED support for it has shrunk. I am least sure of the SMB, media and phone pockets, which rest on vendor surveys.

## Review response

- **MF1** Applied. I re-bucketed the notices by hand on their own titles. 73 of 256 notices name AI in the title, about 51 procedures. The result is 18 applications or services, 13 expert and training services, 9 studies, 7 compute and 4 incidental. I withdrew "about half" and stated that a full-text mention is not an AI purchase. I rewrote Section 3 and the verdict, and the verdict's confidence in the "people, not products" signal dropped from fairly sure to moderately sure.
- **SF1** Applied. I state the stemming and the ES+PT merge (42 Portuguese hits), extended the query to 21 phrases including CS (100 in 2026), SV, DA/NO, HU, EL, SK, LT, ET, SL, BG, LV and HR, and de-duplicated with `OR` (1,844 → 2,602, +41%). I call the base "TED notices", note Norway and other non-EU buyers, and give 0.31% as a lower bound.
- **SF2** Applied. Pocket 13 now reads "notices mentioning AI (counts, not spend)", and the method section says notices are not spend.
- **SF3** Applied. The base now reads "about 950,000 freelancers and over 90,000 companies".
- **SF4** Applied. The Ramp drop is now "July to August 2026, one month", with Ramp's volatility note, and I removed it from the falling-prices counter-signal.
- **SF5** Applied. The Fiverr figures are Unverified, the causal link is Inference, Fiverr's upmarket shift is named as an alternative, and the verdict says "consistent with".
- **SF6** Applied. "Gartner via press, Unverified" now appears in pocket 5 and in the verdict.
- **SF7** Applied. The Romanian reading is stated as a sample of 100 of 185, with about 29 software notices, and "mostly not" purchases of AI software.
- **NtH1** Applied. GSA now reads "expected to take effect", with the 50% discount (checked by curl).
- **NtH2** Applied. Epic "launched AI Charting… with health systems piloting it" (checked by curl against STAT).
- **NtH3** Applied in part. The extracted Malt text does state "multiplied by 60 vs 2024" (quadrant page), so that stays. The base year for the 26x search growth is not stated, and the file now says so.
- **NtH4** Applied. I trimmed Section 1 and other passages, and the file is now about 4,000 words.
- **NtH5** Applied. The IT row names Serval as the AI-native example alongside ServiceNow at 91%.
- **Unchecked sources (review list)** Applied. Upwork, Clio and Fiverr, which returned 403, are now marked Unverified. Adobe stays Documented because WebFetch retrieved it on 2026-11-29.
