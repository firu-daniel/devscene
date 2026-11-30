# AI demand research — what enterprises pay for

**Who reads this:** the maintainer deciding what, if anything, to build or sell to businesses; the fork 08 writer, who maps the demand pockets onto a one-person EU developer; the synthesis writer. **It owns:** survey and spend-panel evidence on what companies of every size pay for in AI; how the money splits between model labs, incumbents and start-ups; build against buy; pilot-to-production and abandonment rates; which use cases show returns and which stall; procurement blockers (security, compliance, the EU AI Act, data residency); and how small and medium businesses differ from large ones. **It does not own:** named start-up revenue rankings (fork 01), consumer and prosumer demand (fork 03), solo and tiny-team precedents (fork 04), services, agencies and freelance rates (fork 05), named failures and wrapper deaths (fork 06), buyer-side demand pockets (fork 07), or the fit to the maintainer (fork 08).

## How this was researched

- **Date and route.** 2026-11-29, web only. Every URL below was retrieved on that date. No file in this repository was used as evidence.
- **Sources, in order of weight.** (1) Payment panels: Ramp AI Index (85 000+ US businesses), JPMorganChase Institute (4.6 million US small businesses). (2) Surveys with a stated method: Menlo 2025 and 2026, a16z, McKinsey, Deloitte, Futurum, Madrona, Gartner, US Census BTOS, Eurostat. (3) Vendor-sponsored surveys (Protegrity/EMA), weak signals only.
- **Conflicts of interest.** Menlo invests in Anthropic and many companies it names; a16z discloses an OpenAI investment; Futurum, Gartner and McKinsey sell advice on what they measure. This is why panels are weighted above surveys; §1 tests Menlo against Ramp.
- **US skew.** Menlo, a16z, Ramp, JPMorganChase and Census are US-only; EU evidence is Eurostat, Deloitte, Futurum and the sovereignty surveys.
- **Survivorship.** Spend surveys sample spenders and vendor shares describe survivors; no source checked publishes vendor-level churn.
- **Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`. **Documented**: a source states it; URL given. **Inference**: my own conclusion, labelled. **Unverified**: only a secondary source says it, the figure is self-reported with no check, I could not open the primary, or sources disagree.
- **Primaries I could not open.** Gartner and S&P Global (HTTP 403), McKinsey (timed out; The Register used), MIT NANDA (not found; Fortune used). Their figures are marked secondary or Unverified.
- **Searches that found nothing.** Vendor-level churn or net revenue retention for enterprise AI applications (no panel or survey publishes it). A survey with a clean "share of European buyers who require an EU vendor" figure. Romania-specific enterprise AI spend. A survey quantifying SOC 2 / ISO 42001 as a purchase requirement (the review also looked; Vanta's [State of Trust](https://www.vanta.com/state-of-trust) gives no such figure on its open page, the full report is gated). The session's web-search budget ran out during the revision; later checks used WebFetch on known URLs only.

## 1. How much enterprises spend, and where

Menlo Ventures is the only source that sizes the enterprise market bottom-up by category, for two consecutive years. Its 2026 taxonomy changed (prior years restated; inference and infrastructure now counted differently), so the 2025 report's $37B and the 2026 report's restated $33B for 2025 differ. Use each year's figures within its own report.

| Item (all Menlo estimates) | 2025 (Menlo, Dec 2025) | 2026 (Menlo, Nov 2026, to Sept 2026) |
|---|---|---|
| Total enterprise AI deployment spend | $37B (up from $11.5B) | $176.8B (restated 2025: $33B; 5.4x) |
| Application layer | $19B | $77.3B |
| Coding | $4.0B | $34.0B, of which Claude Code and Codex $24.0B (70%) |
| Chatbots / workplace assistants (copilots) | $7.2B copilots | $25.0B, of which lab apps $15.5B (62%) |
| Healthcare (vertical) | ~$1.5B; ambient scribes $600M | $3.7B |
| Legal | $650M | $1.8B |
| Customer support | $630M (customer success) | $2.7B (4.3x) |
| IT | $700M | $1.6B (2.3x) |
| Sales | not separately given | $1.4B (3.6x) |
| Marketing | $660M | $1.2B (1.8x) |
| HR | ~5% of departmental | $0.9B (2.5x) |
| All vertical AI | $3.5B | $10.1B |
| Share of spend to Anthropic, OpenAI, Google combined | 50% (restated) | 69% ($122.7B) |

Sources: Documented, [Menlo 2025](https://menlovc.com/perspective/2025-the-state-of-generative-ai-in-the-enterprise/) (495 US enterprise decision-makers, fielded 7–25 Nov 2025); Documented, [Menlo 2026 PDF](https://menlovc.com/wp-content/uploads/2026/11/menlo_ventures_enterprise_ai_report-2026-110326.pdf) (nearly 400 US decision-makers, Morning Consult, 8–26 Sept 2026; dollar figures are "Menlo Ventures estimates built from a bottoms-up model", annualised run rate, scaled from respondents covering more than $4B of spend).

**Conflict check.** Menlo lists Anthropic first among its portfolio companies, and its figures most favourable to Anthropic (API share 40% → 55%, Claude Code plus Codex $24.0B, labs 69%) have no independent check in any source I found. The independent panel supports the direction only: Ramp, October 2026, shows 44.8% of US businesses on Ramp paying Anthropic and 40.6% paying OpenAI, with Anthropic at 58.7% of token spend in the week to 15 Nov 2026 ([Ramp AI Index](https://ramp.com/data/ai-index)). Ramp measures share of businesses and of token payments, not dollars by category, so it confirms lab dominance, not Menlo's sizes.

Further Documented points from Menlo 2026, same PDF:

- **Spend ran far over plan.** Average enterprise spend was 4.7x the prior year against a planned 1.9x; the median was 2.2x against a planned 1.8x. Menlo attributes the overrun to agents, whose spend scales with work rather than headcount; it reads the mean–median gap as a small group of power users.
- **Where the money comes from.** 55% of incremental AI spend came from new budgets, 22% from software budgets (13 points stayed with incumbents converting licences, 9 points, $12.6B, moved to AI-native vendors). Menlo found "limited evidence" of enterprises replacing core systems such as CRM or HRIS.

Other spend evidence:

- **Documented.** a16z's third CIO survey (100 Global 2000 executives, published 30 Jan 2026) puts average enterprise LLM spend at about $7M, expected to grow about 65% to about $11.6M in 2026; application spend came in near $6M against an expected $3.9M ([a16z](https://a16z.com/leaders-gainers-and-unexpected-winners-in-the-enterprise-ai-arms-race/)). Respondents were screened, not randomly sampled, and may over-represent advanced adopters (same page).
- **Documented.** Futurum's 2H 2026 CIO survey (1 636 global technology decision makers, release 10 Sept 2026): 46.9% report AI spend above plan, 5.6% below. ([Futurum](https://futurumgroup.com/press-release/46-9-of-enterprises-report-ai-spend-over-budget-in-2h-2026/)).
- **Unverified (primary 403; [iconnect007](https://iconnect007.com/article/151635/gartner-forecasts-worldwide-ai-spending-to-grow-495-in-2026/151632/ein), secondary reprint dated 17 Sept 2026).** Gartner's [September 2026 forecast](https://gartner.com/en/newsroom/press-releases/2026-09-16-gartner-forecasts-worldwide-ai-spending-to-grow-49-point-5-percent-in-2026) puts worldwide 2026 AI spending at about $2.7T, up 49.5%, with hyperscaler and service-provider servers the largest area. It says software vendors are "rapidly embedding agentic AI within their existing products" and enterprises use those features from incumbents, and that enterprises turn to service providers less for transformation and more for smaller projects using AI in existing software. The Gartner total counts hardware and consumer devices, so it is not comparable with Menlo's $177B.
- **Documented.** Ramp: AI was 5.43% of non-payroll business spend in October 2026; median AI spend among paying firms was $16.32 per employee per month, the top 10% of firms $800.84 ([Ramp AI Index](https://ramp.com/data/ai-index), October 2026 data).

**Inference.** Most 2026 growth is metered model and agent usage flowing to the labs. The application market outside coding and chatbots is about $18B in Menlo's estimate, spread across many categories of one or two billion dollars each. On services: among the minority of over-plan firms that reallocated budget (297 of 1 636), 60.9% cut external contractors; most over-plan firms asked for more budget (47.6%) or absorbed the overrun (43.3%) (Futurum).

## 2. How many businesses pay at all

| Source | Population | Measure | Figure | Date |
|---|---|---|---|---|
| [Ramp AI Index](https://ramp.com/data/ai-index) | 85 000+ US businesses on Ramp | paid an AI vendor in the month | 56.8% (Mid-market 66.7%, SMB 63.2%, Enterprise 59.0%, Micro-SMB 51.2%) | Oct 2026 |
| [Menlo 2026](https://menlovc.com/wp-content/uploads/2026/11/menlo_ventures_enterprise_ai_report-2026-110326.pdf) | ~400 US enterprises | paying for AI | 65% (from 55%) | Sept 2026 |
| [US Census BTOS](https://census.gov/library/stories/2026/05/ai-use-businesses.html) | US employer firms, survey | use AI in any business function | 19.8%; 37% at 250+ employees; no significant change under 20 employees | reference 3 May 2026, pub. 26 May 2026 |
| [JPMorganChase Institute](https://www.jpmorganchase.com/institute/all-topics/business-growth-and-entrepreneurship/understanding-ai-use-by-small-businesses) | 4.6M US small businesses, bank transactions | ever paid for an AI service | 17.7% (employer firms 26.1%) | end 2025, pub. 14 Apr 2026 |
| [Eurostat](https://ec.europa.eu/eurostat/web/products-eurostat-news/w/ddn-20251211-2) | EU enterprises, 10+ employees | use at least one AI technology | 20.0% EU; Romania 5.2%; Denmark 42.0% | 2025, pub. 11 Dec 2025 |

All rows Documented at the URL given.

- **Documented.** Ramp's sample is more tech-forward than the economy, and Ramp itself says free tools and personal accounts are not counted ([Ramp AI Index](https://ramp.com/data/ai-index)). The Census figure is a survey of use, not of payment, and its wording was broadened in November 2025 ([Census](https://census.gov/library/stories/2026/05/ai-use-businesses.html)).
- **Documented.** Small-business spend is low and falling per firm. JPMorganChase reports median monthly AI spend per small firm of about $28 in 2025 (about $78 in 2022); 63% of paying firms are in the lowest tier (up to $40 a month); 72.5% pay for one AI service only; generative AI is the dominant category ([JPMorganChase Institute](https://www.jpmorganchase.com/institute/all-topics/business-growth-and-entrepreneurship/understanding-ai-use-by-small-businesses)).

**Inference.** The sources differ by a factor of three because Ramp and Menlo count any payment to an AI vendor (one ChatGPT or Claude seat suffices), while Census and Eurostat ask about use in the business. Most companies that pay, pay a lab for seats or tokens. Romania's 5.2% makes the home market among the thinnest in the EU; a Romanian seller sells abroad from day one.

## 3. Who wins: labs, incumbents or start-ups

- **Documented.** Menlo 2025: start-ups held 63% of application-layer spend, up from 36%; incumbents held 56% of infrastructure ([Menlo 2025](https://menlovc.com/perspective/2025-the-state-of-generative-ai-in-the-enterprise/)).
- **Documented.** Menlo 2026: AI-native providers hold 77% of application spend; excluding the labs, start-ups still take 61%. But the labs' own apps total $40.0B of the $77.3B application market. Coding is 96% AI-native. Incumbents lead where they are the system of record: IT (ServiceNow, 91%), data science (Databricks and Snowflake, 88%), HR (Workday, 68%), and they gained share in nearly half of the categories Menlo tracks ([Menlo 2026](https://menlovc.com/wp-content/uploads/2026/11/menlo_ventures_enterprise_ai_report-2026-110326.pdf)).
- **Documented.** Outside the labs, the coding market still grew 2.9x to $10.1B (Cursor, Cognition, Factory, Lovable), and adjacent tools for code review, build and SRE are named as growing (same PDF).
- **Documented.** a16z (Jan 2026): 65% of Global 2000 enterprises prefer an incumbent's solution when one exists; incumbents win on trust, integration and procurement simplicity; start-ups are valued for speed and AI focus ([a16z](https://a16z.com/leaders-gainers-and-unexpected-winners-in-the-enterprise-ai-arms-race/)).
- **Documented.** Ramp (20 Apr 2026): AI-native adoption rose 5.3 points (sales execution) and 17 points (product analytics) year on year; Granola reached about 20% adoption among AI meeting-notes buyers; but incumbents hold more than 70% of spend in sales execution and product analytics and about 83% market share in business intelligence ([Ramp](https://ramp.com/leading-indicators/ai-native-software-climbing-ranks)).
- **Documented.** Madrona (13 Aug 2026, 150 senior buyers): Microsoft has 78% paid penetration; 77% of buyers re-evaluate AI vendors at least every six months ([Madrona](https://www.madrona.com/harnessing-enterprise-value-roi-of-ai/)).
- **Unverified (secondary).** Gartner (Sept 2026) says incumbents are embedding agentic AI into existing products and enterprises use those features (§1).

**Inference.** "Start-ups win" holds for logos and new categories, not for most dollars. The labs took the largest new category (coding agents) directly; incumbents held systems of record; venture-funded start-ups won the gap between. A six-month re-evaluation cycle means a won account is not a kept one.

## 4. Build against buy

- **Documented.** Menlo 2025: 76% of AI solutions purchased in 2025, against 53% in 2024 ([Menlo 2025](https://menlovc.com/perspective/2025-the-state-of-generative-ai-in-the-enterprise/)).
- **Documented (secondary press).** MIT NANDA's *GenAI Divide* (Aug 2025; 150 interviews, 350-employee survey, 300 deployments): buying from specialised vendors and partnering succeeded about 67% of the time, internal builds about one-third as often ([Fortune](https://fortune.com/2025/08/18/mit-report-95-percent-generative-ai-pilots-at-companies-failing-cfo/)). How "success" was defined is not stated in the coverage, so the ratio is **Unverified** as a measurement.
- **Documented (secondary press).** McKinsey State of AI 2026 (1 719 respondents; fieldwork May–June 2026): nearly a third of respondents said their organisation built software functionality in-house with agentic coding tools instead of buying a product ([The Register](https://theregister.com/ai-and-ml/2026/08/25/mckinsey-says-enterprise-ai-is-finally-on-the-road-to-roi/5292388), 25 Aug 2026).
- **Documented.** Menlo 2026: post-training adoption among builders rose only from 6% to 10%, and 91% of those who post-train use outside partners ([Menlo 2026](https://menlovc.com/wp-content/uploads/2026/11/menlo_ventures_enterprise_ai_report-2026-110326.pdf)).

**Inference.** Buy wins for AI applications, but 2026 added a competitor to small vendors: the buyer's own engineers with a coding agent. A narrow tool a team can rebuild in a week is exposed; one tied to data, integration or liability the buyer does not want to own is not. The McKinsey figure is one second-hand question and needs the primary.

## 5. Pilot to production, and abandonment

| Source | Date | Sample | Finding | Status |
|---|---|---|---|---|
| Menlo 2025 | Dec 2025 | 495 US | 47% of AI deals reach production vs 25% for traditional SaaS | Documented ([Menlo 2025](https://menlovc.com/perspective/2025-the-state-of-generative-ai-in-the-enterprise/)) |
| Deloitte State of AI 2026 | 21 Jan 2026 (fieldwork Aug–Sept 2025) | 3 235, 24 countries | 25% have moved 40% or more of pilots into production | Documented ([Deloitte](https://www.deloitte.com/us/en/about/press-room/state-of-ai-report-2026.html)) |
| Madrona | 13 Aug 2026 | 150 | 83% converted fewer than half of pilots in 12 months; over a third fewer than one in four; 1% above three quarters | Documented ([Madrona](https://www.madrona.com/harnessing-enterprise-value-roi-of-ai/)) |
| S&P Global Market Intelligence | survey published by Mar 2025 (CIO Dive, 14 Mar 2025) | 1 000+ NA and Europe | share of firms abandoning most AI initiatives before production rose 17% → 42%; average firm scrapped 46% of POCs | Unverified (primary not opened; [CIO Dive](https://www.ciodive.com/news/ai-project-failure-rates/742590/), secondary) |
| MIT NANDA | Aug 2025 | see §4 | ~95% of pilots "stall, delivering little to no measurable impact on P&L" | Unverified as a rate (method not public; [Fortune](https://fortune.com/2025/08/18/mit-report-95-percent-generative-ai-pilots-at-companies-failing-cfo/)) |
| Gartner | 25 Jun 2025 | forecast | over 40% of agentic AI projects cancelled by end 2027 | Unverified (forecast; primary 403; [SD Times](https://sdtimes.com/agentic-ai/gartner-more-than-40-of-agentic-ai-projects-will-be-canceled-in-next-few-years/), secondary) |
| McKinsey State of AI 2026 | Aug 2026 | 1 719 | 37% report any EBIT impact from AI, flat on 2025; 6% "high performers" (5%+ of EBIT), flat; 40% of $1B+ firms scaling agents (from 27%), smaller firms flat at 22% | Documented (secondary: [The Register](https://theregister.com/ai-and-ml/2026/08/25/mckinsey-says-enterprise-ai-is-finally-on-the-road-to-roi/5292388)); 22% figure Unverified (search summary of [McKinsey](https://www.mckinsey.com/capabilities/quantumblack/our-insights/the-state-of-ai)) |

- **Documented.** Madrona's ranked causes of pilot failure: integration complexity first, security/privacy/compliance second, ROI scrutiny third; "didn't work as promised" sixth. 52% of deals close within six months of the first meeting ([Madrona](https://www.madrona.com/harnessing-enterprise-value-roi-of-ai/)).

**Inference.** Purchased, packaged AI converts at roughly half (Menlo); internal experiments convert far less (NANDA, S&P, Madrona). Company-level financial impact is reported by about a third of firms and is not rising (McKinsey). The first-named bottleneck is integration, a services-shaped problem (fork 05).

## 6. Which use cases show returns, and which stall

| Use case | Spend evidence | Return evidence | Verdict (Inference) |
|---|---|---|---|
| Coding agents and assistants | $34.0B, 7.7x (Menlo 2026) | Menlo 2025: 50% of developers use AI coding daily, 15%+ velocity reported; Madrona: highest-value tech workflow | Believed and paid for; dollars go mostly to labs. |
| Workplace chatbots / copilots | $25.0B, 3.0x (Menlo 2026) | McKinsey 2026 (secondary): 80% of users say individual productivity improved; company EBIT impact flat at 37% | Paid for as seats; firm-level ROI unproven. Labs and Microsoft own it. |
| Customer support agents | $2.7B, 4.3x (Menlo 2026) | Gartner (4 Nov 2026 release title): just 4% of customer-service leaders achieved the expected ROI. Gartner (5 Nov 2026 release title): 21% reduced human headcount because of AI. | Expected returns mostly not met. Menlo's "customer success" and "customer support" are one $2.7B category (same figure and growth); it names Sierra and Decagon but counts the category among five that incumbents lead by spend. |
| Healthcare clinical tools, ambient scribes | $3.7B (Menlo 2026); scribes $600M in 2025 | Not measured in sources checked | Real spend; regulated; won by funded specialists. |
| Legal | $1.8B, 2.8x (Menlo 2026) | Not measured in sources checked | Real spend; Harvey and Legora dominate. |
| IT help desk | $1.6B, 2.3x | Not measured | Incumbent (ServiceNow 91%) holds it. |
| Sales / GTM | $1.4B, 3.6x; NANDA: over half of genAI budgets go to sales and marketing | NANDA: biggest returns came from back office instead (BPO, agency cost cuts) | Budget follows visibility, returns follow back office. |
| Marketing, HR | $1.2B (1.8x), $0.9B (2.5x) | Menlo: slower where work needs subjective judgement | Slowest-growing named categories. |
| Back-office automation (finance ops, document processing) | Menlo 2025: finance and operations 91% start-up share | NANDA: largest measured returns | Under-funded relative to returns; fragmented. |

Gartner rows: the two release titles are Documented at [4 Nov 2026](https://www.gartner.com/en/newsroom/press-releases/2026-11-04-gartner-survey-reveals-just-4-percent-of-customer-service-leaders-have-achieved-the-expected-roi-of-their-ai-initiatives) and [5 Nov 2026](https://www.gartner.com/en/newsroom/press-releases/2026-11-05-gartner-survey-finds-21-percent-of-service-and-support-leaders-have-reduced-human-agent-headcount-because-of-ai); the pages returned 403, so anything beyond the titles is Unverified. MIT NANDA rows are secondary ([Fortune](https://fortune.com/2025/08/18/mit-report-95-percent-generative-ai-pilots-at-companies-failing-cfo/)).

**Inference.** Spend and believed returns follow verifiable results (tests pass, a ticket is resolved); judgement work (marketing, HR) grows slowly. Customer support is the warning case: fast spend growth, almost no buyer reporting the expected return, which predicts churn once budgets tighten.

## 7. Procurement blockers

**Security and data.**

- **Unverified (vendor-sponsored, sample not stated).** Protegrity/EMA (reported 31 Jul 2026): 82.9% of organisations had AI projects delayed by security or compliance review; 81.6% deployed in reduced form; nearly 30% of delayed projects stayed delayed four months or more. Top worries: agent data leakage 62.5%, compliance 48.7%, prompt injection 44.1% ([IT Brief](https://itbrief.com.au/story/enterprise-ai-deployments-slowed-by-security-reviews), secondary). The sponsor sells data protection; the ranking is indicative only.
- **Documented.** a16z: about 80% of Global 2000 enterprises are now comfortable hosting models directly with model vendors, up from about 40% in March 2024 ([a16z](https://a16z.com/leaders-gainers-and-unexpected-winners-in-the-enterprise-ai-arms-race/)).
- **Documented.** Madrona: security, privacy and compliance is the second-ranked cause of pilot failure, after integration ([Madrona](https://www.madrona.com/harnessing-enterprise-value-roi-of-ai/)).

**Expertise and legal clarity, EU.**

- **Unverified (secondary analysis).** Eurostat `isoc_eb_ai`, version of 15 Jun 2026, reference year 2025; base is the 11.1% of EU firms (10+ employees) that considered AI and did not adopt it: lack of relevant expertise 70.3%, unclear legal consequences 53.6%, data-protection concerns 52.7%, "not useful" 17.8% ([BCCI analysis](https://ai.bcci.bg/en/news/why-companies-that-considered-ai-decided-against-it)). I did not open the Eurostat table itself.

**EU AI Act.**

- **Documented (law-firm note, 30 Jun 2026).** The Digital Omnibus on AI was formally adopted. High-risk obligations for Annex III stand-alone systems move from 2 August 2026 to 2 December 2027; Annex I (safety components under sectoral law) to 2 August 2028; machine-readable marking of AI-generated content applies from 2 December 2026; SME exemptions extend to small mid-caps ([Loyens & Loeff](https://www.loyensloeff.com/insights/news--events/news/eu-ai-act-key-amendments-adopted-under-digital-omnibus-package/)). Entry into force is not stated there.
- **No evidence found** that the AI Act is a ranked purchase blocker in any survey checked; it sits inside "legal uncertainty" and "compliance" answers.

**Sovereignty and data residency.**

- **Documented.** Deloitte 2026 (3 235, 24 countries): 83% call sovereign AI important to strategic planning; 77% factor vendor country of origin into vendor selection; nearly three in five build their AI stacks primarily with local vendors ([Deloitte](https://www.deloitte.com/us/en/about/press-room/state-of-ai-report-2026.html)). "Local" is not defined in the release.
- **Unverified (press, company-stated).** Mistral, the EU's main sovereign model vendor, stated ARR "over $400 million" in early 2026, with about 60% of revenue from Europe per Sacra ([TechCrunch](https://techcrunch.com/2026/07/04/what-is-mistral-ai-everything-to-know-about-the-openai-competitor/); [Sacra](https://sacra.com/research/mistral)). Small against Menlo's estimated $122.7B for the three US labs.
- **Documented.** Open-source models carried 19% of tokens but 4% of model spend in Sept 2026; Chinese models were 89% of open-source spend ([Menlo 2026](https://menlovc.com/wp-content/uploads/2026/11/menlo_ventures_enterprise_ai_report-2026-110326.pdf)).

**Inference.** Sovereignty is stated loudly and paid for quietly: European buyers say origin matters, then mostly buy US labs. Self-hosted demand exists (open-source token share is rising) but is priced at commodity rates. On a thin base (Madrona, Protegrity), a small vendor meets integration and security review before the AI Act, whose high-risk dates moved to December 2027 and later.

## 8. Small and medium businesses

- **Documented.** Ramp's size split (Oct 2026) shows the smallest firms adopt least: Micro-SMB 51.2% against Mid-market 66.7% ([Ramp](https://ramp.com/data/ai-index)). Census shows no significant change in AI use among firms under 20 employees between December 2025 and May 2026 ([Census](https://census.gov/library/stories/2026/05/ai-use-businesses.html)).
- **Documented.** JPMorganChase: a typical entry subscription costs about $20–30 a month; 30.8% of generative-AI users paid at least 12 times in 2025 ([JPMorganChase Institute](https://www.jpmorganchase.com/institute/all-topics/business-growth-and-entrepreneurship/understanding-ai-use-by-small-businesses)).

**Inference.** SMB demand is wide and shallow: about half pay something, the median payment is a chatbot seat, spend per firm is falling, and the premium goes to AI inside tools they already run. A standalone SMB AI product competes with a $20 lab subscription and the incumbent's bundled feature. The EU "lack of expertise" answer is demand for help, not tools (fork 05).

## 9. What the evidence implies for a small seller

All **Inference**, for fork 08 to test. Money follows agents in verifiable environments, and the labs took most of the largest one (coding). The gaps they leave sit around the agent (review, build, sandboxes, search; Menlo 2026), with funded competitors already named. A one-person vendor cannot staff forward-deployed engineers, so a product must carry its own integration; how much security review weighs rests on a thin base (Madrona's ranking, Protegrity/EMA). Buyers' own coding agents are a new substitute for thin tools (McKinsey, secondary). Sovereignty may win a deal but does not create one. Services are shifting to smaller projects (Gartner, secondary).

## Open questions

- **Retention.** No source publishes churn or net revenue retention for enterprise AI applications. Only vendor data or buyer interviews can answer what share of 2025 contracts renewed.
- **Developer-tool buyers.** Do engineering teams that already pay for Claude Code or Codex budget separately for orchestration, review or harness tooling around them, or do they expect the lab to ship it? Conversations with engineering leads at 20–200-person firms would settle it.
- **EU buyers.** Does "vendor country of origin" (Deloitte, 77%) ever move a deal to a small EU vendor over a US lab with EU residency?
- **Self-hosted media analysis.** None of the sources sizes enterprise demand for self-hosted video understanding (scenewise's category). Is there a named buyer segment with budget?
- **Security review cost.** What does a first enterprise security questionnaire cost a solo vendor (SOC 2, DPA, sub-processor list), and do mid-market buyers waive it for low-price tools? No survey found.
- **McKinsey primaries.** The "nearly a third build in-house with agentic tools" and the small-firm 22% agent figure need the McKinsey PDF itself.

## Fork verdict

Enterprise AI demand is real, measured in payments, and growing fast. Ramp shows 56.8% of US businesses paying an AI vendor in October 2026; Menlo estimates $177B of 2026 deployment spend; Futurum finds nearly half of enterprises over their AI budget. The money concentrated: Menlo estimates the three US labs took 69% and coding plus chatbots 76% of application spend, and Ramp independently confirms the two labs lead by share of paying businesses, though not Menlo's dollar sizes. Incumbents held systems of record and, per Gartner (secondary), are embedding agents into existing products; the start-ups winning the rest are mostly venture-funded teams with forward-deployed staff. Buyers believe in returns where results are verifiable (coding, support resolution, back office); company-level returns are otherwise flat and pilot conversion is low for anything not bought packaged. Small and EU businesses pay shallowly (about $28 a month median for US small firms; 5.2% AI use in Romania), mostly for lab seats or features inside existing software. That integration and security review, not the AI Act, are a small vendor's main friction is an Inference on a thin base (one ranking and one vendor-sponsored survey). I am fairly sure of the direction and less of the magnitudes, which are largely one venture firm's estimates; nothing here shows a demand pocket that suits a one-person team, and fork 08 owns that question.

## Review response

- MF1 applied: S&P row now "S&P Global Market Intelligence", "survey published by Mar 2025 (CIO Dive, 14 Mar 2025)"; "451 VotE" dropped; CIO Dive re-fetched and confirms date, source, 42%/17% and 46%.
- MF2 applied: §3 Ramp bullet reworded to year-on-year adoption among all buyers, Granola at 20% adoption among meeting-notes buyers, BI as ~83% market share.
- SF1 applied: §1 table header and verdict say "Menlo estimates"; a §1 "Conflict check" names the Anthropic investment, states the $24.0B, 55% and 69% figures have no independent check, and adds Ramp's 44.8% Anthropic / 40.6% OpenAI shares and token-spend share as the independent cross-check of direction only.
- SF2 applied: Gartner Sept 2026 forecast added to §1 as Unverified (primary 403; iconnect007 reprint fetched, which gives about $2.7T, +49.5%, dated 17 Sept); embedded-agent point added to §3 and services point to §9. The earlier January and May editions were not added: I could not fetch them.
- SF3 applied: SOC 2 / ISO 42001 moved to "Searches that found nothing" with the Vanta note; §9 and the verdict now call the security-review claim an Inference on a thin base; Protegrity relabelled Unverified.
- SF4 applied: Futurum stated as 60.9% of the 297 reallocating firms out of 1 636, with 47.6% asking for more budget and 43.3% absorbing; "first line cut" removed from §1 and §9.
- SF5 applied: §6 states that Menlo's "customer success" and "customer support" are one $2.7B category (same figure and growth in the PDF) and that Menlo counts it among the five categories incumbents lead by spend.
- SF6 applied: reader and fit fork changed to fork 08; fork 07 (buyer-side demand) added to "does not own"; §9 now points to fork 08.
- SF7 applied: §1 now says Menlo attributes the overrun to agents and reads the mean–median gap as power users.
- NtH1 applied: trimmed to about 4 000 words before this section (cut §2 industry bullet, §7 IBM and AKOS lines, §8 vendor-sponsored SMB surveys, §9 list, method bullets).
- NtH2 applied: JPMorganChase reworded to typical entry subscription about $20–30 and 30.8% of generative-AI users with at least 12 payments.
- NtH3 applied: Census row gives reference 3 May 2026 and publication 26 May 2026.
- NtH4 applied: NANDA quoted as "stall, delivering little to no measurable impact on P&L".
- NtH5 applied in part: Eurostat table version (15 Jun 2026) and the 11.1% base added from the review; I could not open the Eurostat table myself, so the line stays Unverified.
- NtH6 applied: Protegrity "nearly 30%" now a share of delayed projects.
- Verdict: direction unchanged; magnitudes now attributed to Menlo as estimates, with Ramp as the independent check, and the security-review friction downgraded to a thin-base Inference.
