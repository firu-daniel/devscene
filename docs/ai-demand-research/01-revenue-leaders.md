# AI demand research — Revenue leaders: which AI start-up categories earn the most

**Who reads this:** the maintainer, deciding what, if anything, is worth building or selling, and the authors of fork 08 and the synthesis. **It owns:** the published revenue of named AI start-ups by category (application categories, plus the infrastructure and training-data start-ups that sell to them), speed to revenue, revenue per employee and gross margins where stated, and a category table ranked by revenue evidence with valuation kept apart. **It does not own:** enterprise survey data on budgets, build vs buy and procurement (fork 02), consumer app revenue and churn (fork 03), solo and tiny-team precedents (fork 04), services and freelance demand (fork 05), the full record of shut-downs and squeezes (fork 06), buyer-side demand (fork 07), or fit and odds for the maintainer (fork 08).

## How this was researched

**Date and route.** One research agent on 2026-11-29, on branch `chore_ai_demand_research`, under [`_brief.md`](_brief.md). The file was revised the same day after [its review](reviews/01-revenue-leaders.md). Every web page was retrieved on **2026-11-29**. Each figure carries the date its source gives for the number.

**Sources.**
- Company posts and releases: Cursor, Cognition, Sierra, ElevenLabs, Glean, HeyGen, Legora, Harvey, Replit (via TechCrunch), Clio (via TechCrunch).
- The Menlo Ventures *State of Enterprise AI* report of November 2026, read in full as a PDF.
- Stripe letter data via TechCrunch, and the ICONIQ *State of AI 2026* page.
- Press: TechCrunch, Bloomberg, Fortune, Irish Times, SiliconANGLE.
- Sacra, an estimates house, only where no company figure exists. Every Sacra figure is marked Unverified.

**Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`:
- **Documented:** a source states it, and the URL is given. A company's own ARR claim is Documented as the company's claim. It is not audited.
- **Inference:** this fork's own conclusion.
- **Unverified:** only secondary sources say it, the figure comes from "people familiar", it is a third-party estimate, or sources disagree.

**Searches that found nothing usable:**
- A company-stated 2026 ARR for Abridge, Midjourney, Suno, Vapi, Hebbia or Decagon.
- Any sourced revenue figure for Midjourney beyond aggregators, so none is given.
- A company-stated revenue figure for Mercor.
- Cohort data on how many AI start-ups that reached $1M ARR went on to $10M or failed.

Some pages could not be read: the Gamma company post and its Business Wire release (HTTP 403), and Becker's scribe-share page (403 in review). The search budget ran out during the revision, so some checks rest on pages already cited and are marked Unverified.

---

## 1. What a published AI revenue figure is worth

Every number here is a run rate or "ARR" that a company announced or a reporter was told. Read each one with four discounts.

- **ARR is not one definition.** Lovable computes ARR as the prior month's revenue times 12 (Documented, Fortune, 2025-11-21: https://fortune.com/2025/11/21/lovables-ceo-ai-vibe-coding-enterprise-ambitions-annual-revenue/). Glean's $300M includes consumption billing that "by definition doesn't have a strictly recurring revenue base" (Documented, TechCrunch, 2026-05-28: https://techcrunch.com/2026/05/28/gleans-top-line-crosses-300m-as-ai-budget-cutting-becomes-its-major-selling-point/). Menlo's sizes are "shown as annualized run rate" (Documented, §2).
- **Filed revenue can sit well below the headline.** Fin (formerly Intercom) says on its website that it makes "more than $400 million in recurring revenue". Its most recently filed accounts show 2025 revenue of $283M and a loss of $25.2M (Documented, Irish Times, 2026-06-15: https://www.irishtimes.com/business/2026/06/15/salesforce-to-buy-fin-formerly-intercom-for-36bn/). This is the only filed figure found for a company in this fork. Part of the gap may be timing, a run rate at a later date against a full-year total (Inference).
- **Inflation is reported, not rare.** TechCrunch (2026-05-22) gathered named founders and investors on the practice. They describe contracted ARR (CARR) reported as ARR, a year-long free pilot counted as ARR, CARR running about 70% above ARR, and a $50M marketing figure against an internal $42M. The specific cases are anonymous, so they are Unverified (https://techcrunch.com/2026/05/22/how-vcs-and-founders-use-inflated-arr-to-kingmake-ai-startups/).
- **Named cases exist.** 11x listed customer logos that were not customers and did not separate trials from contracts in its ARR. 11x said it reported CARR to its board (Documented, TechCrunch, 2025-03-24: https://techcrunch.com/2025/03/24/a16z-and-benchmark-backed-11x-has-been-claiming-customers-it-doesnt-have). Builder.ai filed for Chapter 7 in June 2025 (Documented, Bloomberg Law: https://news.bloomberglaw.com/private-equity/builder-ai-files-for-bankruptcy-after-creditors-seize-accounts). Before that, its lenders saw 2024 sales cut from $220M to about $55M (Unverified, FT via DealStreetAsia: https://media.dealstreetasia.com/stories/what-triggered-builder-ai-collapse-443263).
- **Survivorship.** Companies announce ARR when it is good, and no company here has announced a fall. A category's revenue evidence is the sum of its winners' announcements. It says nothing about how many entrants earn nothing (Inference).

**Inference.** Treat company figures as upper bounds, "people familiar" figures as rumours, and Sacra figures as informed guesses. Rank categories by how many independent companies state nine-figure revenue, not by a single headline.

---

## 2. The market frame: where enterprise AI money went in 2026

Menlo's report is the only source found that sizes 2026 spend by category (Documented, November 2026: https://menlovc.com/wp-content/uploads/2026/11/menlo_ventures_enterprise_ai_report-2026-110326.pdf). The method is a Morning Consult survey of "nearly 400 U.S. enterprise decision-makers", fielded 8–26 September 2026, plus a bottom-up model. Figures are US-only annualized run rates. Menlo invests in Anthropic, Fireworks, Modal, Mercor, Lovable, Legora, OpenEvidence and Suno, among others it names. Read it as one well-placed view.

**Totals (Documented).**
- Deployment spend ("using AI") was $176.8B: infrastructure $99.5B, applications $77.3B.
- Development spend was $102.5B, of which training compute was $87.2B and "training data and services" $15.3B (Mercor named).
- Anthropic, OpenAI and Google take $122.7B (69%) of enterprise AI spend.
- AI-native vendors take 77% of application spend and 90% of infrastructure spend. With the labs excluded, start-ups take 61% of application spend.
- Fireworks and Modal "both … passed $1 billion in revenue run rate this year".

| Market, as Menlo labels it | Size | Growth | Who leads, per Menlo |
|---|---|---|---|
| Coding | $34.0B | 7.7x | Claude Code and Codex hold $24.0B (70%). Others hold $10.1B (Cursor, Cognition, Factory, Lovable) |
| Enterprise AI chatbots | $25.0B | 3.0x | Labs' own apps hold $15.5B (62%). Microsoft Copilot is named |
| Healthcare | $3.7B | 2.5x | OpenEvidence, Abridge |
| Customer support | $2.7B | 4.3x | Sierra, Decagon |
| Legal | $1.8B | 2.8x | Harvey, Legora, Eve |
| IT | $1.6B | 2.3x | Serval named. Incumbents hold 91% |
| Sales | $1.4B | 3.6x | Clay, Monaco |
| Marketing | $1.2B | 1.8x | Incumbent-led |
| HR | $0.9B | 2.5x | Incumbents hold 68% (Workday) |

Vertical AI as a whole is $10.1B. Menlo lists customer *success* (not support) among five incumbent-led categories worth $6.5B combined, with IT, data science, HR and marketing.

**Inference.**
- Coding is the largest application market, about nine times healthcare. The non-lab remainder of coding ($10.1B) is about equal to all of vertical AI ($10.1B).
- Infrastructure is the larger half of deployment spend, and AI-natives hold 90% of it. Ranking only application categories would miss two start-ups at a $1B+ run rate (§3).
- Below the two lab-held markets, every application category is $0.9B–$3.7B for all US enterprises.

---

## 3. Named start-ups by category, with the kind of each figure

Kinds of figure: **Co.** is the company's own statement. **Press** is a reporter's sources. **Est.** is a third-party estimate. Valuations are listed only where a URL gives one, and they play no part in the ranking.

| Category | Company | Revenue figure (date) | Kind | Source | Valuation (date, source) |
|---|---|---|---|---|---|
| Infrastructure (inference) | Fireworks; Modal | Each passed $1B revenue run rate (2026) | Investor-stated (Menlo, investor in both) | Menlo PDF above | — |
| Training data | Surge AI | Annual revenue "more than $1 billion", year not stated; bootstrapped, said to be profitable, no outside funding as of July 2025 | Press (Reuters, anonymous), Unverified | https://siliconangle.com/2025/07/01/data-labeling-startup-surge-ai-seeking-1b-first-capital-raise-reports-say/ | Sought $15B (Jul 2025), Unverified |
| Training data | Mercor | Named by Menlo in the $15.3B training-data market; no revenue figure checked | — | Menlo PDF | — |
| Coding | Cursor | >$1B annualized (2025-11-13) | Co. | https://cursor.com/blog/series-d | $29.3B (Nov 2025, same) |
| Coding | Cursor | $2B (Feb 2026), ~60% from large customers; $4B (early Jun 2026), 75% from businesses | Press, one anonymous source each, Unverified | https://techcrunch.com/2026/03/02/cursor-has-reportedly-surpassed-2b-in-annualized-revenue ; https://dealroom.co/news/134107-cursor-tops-4b-annualized-revenue/ | Bought by SpaceX for $60B in stock, closed 2026-08-14 (https://thenextweb.com/news/spacex-cursor-acquisition-completed-gpu-fleet) |
| Coding | Cognition (Devin + Windsurf) | Devin $1M (Sep 2024) → $73M (Jun 2025); Windsurf "more than doubled" ARR. ≥$100M only by inference | Co. | https://cognition.com/blog/funding-growth-and-the-next-frontier-of-ai-coding-agents (2025-09-08) | $10.2B (Sep 2025, same) |
| Coding | Cognition | $492M, "disclosed in a May 2026 fundraise"; ~$900M (Aug 2026) | Secondary, Unverified | https://cryptobriefing.com/cognition-900m-arr-800m-cash-burn/ (2026-08-28) | $26B (May 2026, same), Unverified |
| App builders | Lovable | $400M ARR (Feb 2026), 146 full-time staff; $500M (Jun 2026) | Co., confirmed to press | https://techcrunch.com/2026/03/11/lovable-says-it-added-100m-in-revenue-last-month-alone-with-just-146-employees/ ; https://techcrunch.com/2026/06/09/lovable-says-it-has-hit-500m-in-annualized-revenue-with-1-million-new-projects-a-week/ | $6.6B (Dec 2025, TechCrunch 2026-03-11) |
| App builders | Replit | $150M annualized (2025-09-10), from $2.8M a year earlier; ~$525M (Apr 2026) | Co. via press; then Est., Unverified | https://techcrunch.com/2025/09/10/replit-hits-3b-valuation-on-150m-annualized-revenue ; https://sacra.com/research/replit | $3B (Sep 2025, TechCrunch) |
| Support | Sierra | $100M (late 2025); $400M+ (2026-10-30), with $150M+ added in Q3 | Co. | https://sierra.ai/blog/100m-arr ; https://sierra.ai/blog/our-customers-ambition-is-accelerating-our-growth | >$15B (May 2026, https://techcrunch.com/2026/05/04/sierra-raises-950m-as-the-race-to-own-enterprise-ai-gets-serious) |
| Support | Fin (ex-Intercom) | >$400M recurring (website, 2026); filed 2025 revenue $283M; Fin agent ~$110M ARR (Apr 2026) | Co.; filed accounts; Est. (Dealroom), Unverified | Irish Times above; https://dealroom.co/charts/fin-intercom | Salesforce agreed to buy for $3.6bn, announced 2026-06-15, close expected by end of January 2027, price subject to adjustment (Irish Times) |
| Support | Decagon | ~$100M (Jul 2026) | Est./press, Unverified | https://sacra.com/c/decagon/ ; https://www.newcomer.co/p/decagon-hit-100-million-betting-against | — |
| Enterprise search | Glean | $300M ARR (2026-05-28), partly consumption | Co. (dated by TechCrunch) | https://glean.com/press/glean-surpasses-300m-arr-unrivaled-enterprise-context-fuels-ai-adoption ; TechCrunch above | $7.2B (Jun 2025, TechCrunch) |
| Answer search | Perplexity | >$750M annualized (Aug 2026) | Press, relayed, Unverified | https://aimagazine.com/news/perplexity-ai-answer-engine-tops-us-750m-run-rate | — |
| Legal | Harvey | $190M ARR (end 2025); "more than $100 million in ARR" added in Q2 2026 | Co. via press; Co. | https://www.artificiallawyer.com/2026/01/08/harvey-hits-190m-arr-building-memory-personalisation/ ; https://www.harvey.ai/blog/harvey-appoints-steve-zad-as-chief-revenue-officer | $15.5B (Harvey blog headline "Harvey Raises $550M at a $15.5B Valuation", same URL) |
| Legal | Legora | >$100M ARR, 1,000+ customers (2026-04-02); $200M+ (Sep 2026) | Co.; the $200M is relayed, Unverified | https://legora.com/newsroom/legal-teams-adoption-of-ai-propels-legora-past-100-million-in-annual-recurring-revenue ; https://sacra.com/c/legora/ | — |
| Legal (practice software, founded 2008, not AI-native) | Clio | $500M ARR (May 2026) | Co. via press | https://techcrunch.com/2026/05/13/clios-500m-milestone-arrives-just-as-anthropic-ups-the-ante | $5B (Nov 2025, same) |
| Legal (plaintiff) | EvenUp | "ARR doubling year-over-year" (Oct 2025), no dollar figure | Co. | https://www.businesswire.com/news/home/20251007138957/en/EvenUp-Raises-150M-Series-E-at-2B-Valuation-to-Redefine-Personal-Injury-Law-and-Level-the-Playing-Field-for-Injury-Victims | $2B (Oct 2025, same) |
| Medical | OpenEvidence | >$100M annualized in 2025 (CEO, Jan 2026); ~$300M (Jul 2026); funded by advertising | Co. (via HLTH); Est., Unverified | https://hlth.com/insights/news/openevidence-doubles-valuation-to-12bn-as-physician-adoption-accelerates-2026-01-22 ; https://sacra.com/c/openevidence/ | $12B (Jan 2026, HLTH) |
| Medical | Abridge | ~$100M ARR (May 2025); no 2026 figure found | Est., Unverified | https://sacra.com/c/abridge/ | — |
| Medical | Heidi Health; Freed | ~$50M (Mar 2026); ~$33M (Aug 2026), growth slowing to 22% | Est., Unverified | https://sacra.com/research/freed-vs-heidi-health/ | — |
| Voice | ElevenLabs | $350M ARR (end 2025); >$500M within the first four months of 2026; 530 staff | Co. | https://elevenlabs.io/blog/500m-arr-and-new-investors (2026-05-05) | — |
| Voice agents | Retell AI | ~$60M (Apr 2026) | Est., Unverified | https://sacra.com/research/retell-ai-60m-yr-up-650-yoy | — |
| Creative video | HeyGen | >$200M ARR, doubled in eight months (2026-06-25) | Co. | https://www.heygen.com/blog/heygen-surpasses-200m-arr | — |
| Creative video | Runway; Synthesia | ~$200M (Aug 2026); ~$146M (Sep 2025) | Est., Unverified | https://www.sacra.com/c/runway ; https://www.yipitdata.com/resources/blog/heygen-vs-synthesia-vs-runway-ai-video-platforms | — |
| Creative music | Suno | ~$147M ARR (Sep 2025) | Est., Unverified | https://sacra.com/research/147m-year-garageband-for-ai-music-production/ | — |
| Docs/slides | Gamma | Surpassed $100M ARR (Nov 2025, release headline); $102M (Oct 2025); raised $19M and stayed profitable | Co. (headline only); Est., Unverified | https://www.businesswire.com/news/home/20251110805751/en ; https://sacra.com/research/rip-ai-slides-2022-2026/ | $2.1B (Nov 2025, release headline) |
| General agents | Genspark; Manus | $250M annualized (Mar 2026); $127M (2025) | Est., Unverified | https://sacra.com/research/rip-ai-slides-2022-2026/ | — |
| Sales | Clay | $100M ARR milestone (late 2025/early 2026); ~$150M (May 2026) | Co. via press, weak; Est., Unverified | https://sacra.com/c/clay/ | — |
| Finance | Rogo | >$50M ARR (2026) | One outlet, Unverified | https://cryptobriefing.com/rogo-arr-triples-50m-surpasses-hebbia/ | — |

**Count (Inference).** Thirteen companies state revenue of $100M or more themselves, directly or through press: Cursor, Lovable, Replit, Sierra, Fin/Intercom, Glean, Harvey, Legora, Clio, ElevenLabs, HeyGen, OpenEvidence (2025) and Gamma (headline only). Cognition reaches $100M only by inference. Fireworks and Modal pass $1B on their investor's statement. Surge AI passes $1B only on anonymous press reporting. Finance and sales are the thinnest categories: no finance AI start-up found states a nine-figure ARR.

---

## 4. Categories ranked by revenue evidence

This is a judgement (Inference) over the rows above. It weighs the depth of company-stated revenue, Menlo's market size, and who already holds the category.

| Rank | Category | Strongest stated figure | Independents ≥$100M (stated) | US enterprise market 2026 (Menlo) | Who holds it | Evidence strength |
|---|---|---|---|---|---|---|
| 1 | Coding agents and IDEs | Cursor >$1B (Nov 2025) | 1 co.-stated, plus Cognition by inference | $34.0B, 70% labs | Labs. The largest independent was bought by SpaceX | Strong revenue, strongest lab pressure |
| 2 | AI infrastructure (inference platforms) | Fireworks, Modal >$1B each (2026) | 2, investor-stated | Part of $99.5B infrastructure, 90% AI-native | Labs sell their own inference; hyperscalers | Strong but one source, an investor in both |
| 3 | Training data and evaluation | Surge AI >$1B (press) | 1, Unverified | $15.3B (development spend) | Specialist vendors; lab-dependent buyers | Large, thinly sourced, few buyers |
| 4 | App builders ("vibe coding") | Lovable $500M (Jun 2026) | 2 (Lovable, Replit) | Part of coding | Labs and IDEs ship app generation | Strong, young; many individual and SMB buyers |
| 5 | Customer support agents | Sierra $400M+ (Oct 2026) | 2 (Sierra, Fin) | $2.7B | Fin agreed to a Salesforce sale | Strong at the top, concentrated |
| 6 | Voice platform | ElevenLabs >$500M (2026) | 1 | Not sized | ElevenLabs; voice-agent builders far smaller | Strong for one company |
| 7 | Legal | Clio $500M; Harvey $190M (end 2025) +$100M in Q2 2026 | 3 (Harvey, Legora; Clio not AI-native) | $1.8B | Anthropic's Claude for Legal (Feb and May 2026) is both supplier and competitor | Strong and broad |
| 8 | Enterprise search | Glean $300M (May 2026) | 1 | Inside $25.0B chatbots, 62% labs | Labs' enterprise chat apps | Strong for one company; absorption risk |
| 9 | Creative video | HeyGen >$200M (Jun 2026) | 1 | Not sized | Model vendors ship video models | Moderate |
| 10 | Medical | OpenEvidence >$100M (2025) | 1 | $3.7B (largest vertical) | Epic ships native AI charting (2026-02-05) | Moderate; long health-system sales |
| 11 | Answer search | Perplexity (press only) | 0 | — | Labs' assistants | Large, press-only |
| 12 | Slides, docs, writing | Gamma >$100M (Nov 2025) | 1 | — | Absorbed by labs, Microsoft, Canva (§6) | Shrinking category, one profitable survivor |
| 13 | Sales / GTM | Clay $100M (weak) | 0–1 | $1.4B | Mixed; the 11x case shows claim risk | Moderate to weak |
| 14 | Finance | Rogo >$50M (one outlet) | 0 | Not sized | Labs entering (paywalled headline "Rogo, Hebbia Revenue Rises as Claude Finance Threat Looms", Unverified: https://www.theinformation.com/newsletters/ai-agenda/rogo-hebbia-revenue-rises-claude-finance-threat-looms) | Weak |

**Inference.**
- Ranks 1, 4 and 5 rest on several company statements. Ranks 2 and 3 are large but rest on one investor or one anonymous press report each. Below rank 7, read the order as tiers.
- Training data and inference sell to model builders and AI companies, a narrow and lab-dependent buyer base. They rank high on revenue and low on breadth of buyers.
- On valuation multiples: Cursor sold at about 15x its press-reported $4B run rate. OpenEvidence's $12B (Jan 2026) against a Sacra-estimated $300M (Jul 2026) is about 40x, with mismatched dates. High multiples sit where revenue is least verified.

---

## 5. Speed to revenue, revenue per employee, gross margins

### Speed
- **Stripe, 2024 cohort.** The top 100 AI companies on Stripe reached $5M annualized revenue in a median 24 months, against 37 months for the top 100 SaaS companies of 2018 (Documented, TechCrunch, 2025-02-27: https://techcrunch.com/2025/02/27/stripe-ceo-says-ai-startups-are-growing-faster-than-saas-ever-did-and-calling-them-wrappers-misses-the-point).
- **Stripe, 2025 cohort.** Twice as many start-ups reached $10M ARR within three months of launch in 2025 as in 2024. Stripe gave no counts (Documented, TechCrunch, 2026-02-24: https://techcrunch.com/2026/02/24/more-startups-are-hitting-10m-arr-in-3-months-than-ever-before).
- **Company paths (Documented, sources in §3).** Legora went from $1M to $100M in "about 18 months". Sierra took six months to go from $100M to $200M, then five months to reach $400M. Devin went from $1M to $73M in nine months. Replit went from $2.8M to $150M in under a year.

**Inference.** These are the leaders' speeds. Stripe's "top 100" ranks those already on top, so it shows how fast winners grow, not the odds of becoming one.

### Revenue per employee

| Company | Figure | Basis |
|---|---|---|
| Lovable | $2.77M ARR per employee (Feb 2026) | Documented, TechCrunch 2026-03-11 ($400M / 146) |
| ElevenLabs | ~$0.94M | Inference from >$500M / 530 staff (company blog) |
| SaaS benchmark | $2M per Gartner, as TechCrunch cites it | Unverified, secondary |

No sourced headcount was found for Gamma, Sierra or Surge AI.

**Inference.** The leaders run at a multiple of SaaS revenue per head. Part of that is a cost shift: payroll moves into model and compute bills, which show up in gross margin.

### Gross margins
- **ICONIQ survey (about 300 executives, 2026).** Average gross margin on AI products was 45% in 2025, 53% projected for 2026 and 59% for 2027 (Documented: https://www.iconiq.com/growth/insights/state-of-ai-2026).
- **Secondary write-up of the same survey.** Application-layer products at 60% and infrastructure at 67% for 2027 (Unverified: https://saastr.com/the-builders-economy-10-metrics-from-iconiqs-newest-2026-state-of-ai-report). Classic software medians are above 80% (Unverified, Benchmarkit via https://www.cloudzero.com/blog/ai-gross-margin).
- **Cognition.** Enterprise gross margins are "close to 50%". About $800M of burn is planned, mainly for leasing NVIDIA servers, and Q2 2026 burn was about $200M (Unverified, secondary, cryptobriefing 2026-08-28). This replaces the earlier picture: Cognition's own "lifetime net burn under $20M" was as of September 2025, before the compute build-out.
- **Coding tools, 2025.** Windsurf's margins were "very negative" (Unverified, anonymous: https://techcrunch.com/2025/08/07/the-high-costs-and-thin-margins-threatening-ai-coding-startups/). Replit's gross margin swung between −14% and 36% (Unverified, Sacra: https://sacra.com/chat/h/810d91d8-78a4-43b5-9917-153465800474/).
- **Filed losses.** Fin/Intercom: a loss of $25.2M on $283M of 2025 revenue (Documented, Irish Times).

**Inference.** A dollar of AI coding ARR carries less gross profit than a SaaS dollar, and that profit is exposed to a supplier who also competes: the labs hold 70% of the coding market.

---

## 6. Survivorship and squeeze inside the leading categories

Fork 06 owns the full failure record. This section lists only the cases that change how the ranking reads.

| Case | What happened | Kind | Source |
|---|---|---|---|
| Labs in coding | Claude Code and Codex grew from about $1B to $24.0B, 70% of enterprise coding spend | Documented | Menlo |
| Cursor | Acquired by SpaceX (closed 2026-08-14) and folded into SpaceXAI | Documented (press) | §3 |
| Windsurf | Acquired by Cognition in 2025; the deal "more than doubled" Cognition's ARR | Documented | Cognition blog |
| Fin / Intercom | Agreed to be acquired by Salesforce for $3.6bn (announced 2026-06-15, close expected by end of January 2027) | Documented (press) | Irish Times |
| Legal | Anthropic launched Claude for Legal (Feb 2026) and expanded it (May 2026). Harvey and Legora build on Claude | Documented (press) | Clio TechCrunch piece |
| Medical scribes | Epic launched native AI charting on 2026-02-05. Freed's growth slowed to an estimated 22% | Documented (press); Unverified (Sacra) | https://medcitynews.com/2026/02/ambient-scribe-ai-startups-epic/ ; Sacra |
| Slides | Tome had 10M users but $3.5M ARR, then moved to enterprise and then CRM. Its shut-down date is not verified here. Sacra calls standalone slides "collapsing into a feature" | Unverified (Sacra) | https://sacra.com/research/rip-ai-slides-2022-2026/ |
| Writing | Jasper's ARR doubled to $80M in 2022, then it cut its 2023 forecast by at least 30% and laid off staff | Unverified ("sources familiar") | https://www.maginative.com/article/jasper-cuts-internal-valuation-as-ai-growth-slows/ |
| Sales agents; dev services | 11x claims disputed; Builder.ai bankrupt | Documented | §1 |

**Inference.**
- The most absorbed categories in 2023–2026 are horizontal writing and slides, coding (labs now the majority vendor) and general knowledge search.
- Menlo describes support agents winning by "embedding forward-deployed engineers or agent PMs" (Documented). That is support only.
- This fork's own reading is that legal and medical hold for similar reasons: workflow depth, integration and compliance (Inference, not Menlo).
- The exits so far go to larger owners: SpaceX for Cursor, a pending Salesforce sale for Fin. In medicine the platform ships its own tool (Epic).

---

## 7. What the revenue evidence says about team size and funding (Inference)

- **Most revenue leaders are large and venture-funded, but not all.** Lovable has 146 staff and ElevenLabs 530 (Documented). Gamma reached about $100M while raising $19M and staying profitable (Unverified, Sacra). Surge AI is reported to have passed $1B in revenue bootstrapped (Unverified, Reuters via SiliconANGLE).
- **What the counter-cases are.** Both sell a narrow, high-value product or service with few large buyers (Surge) or strong self-serve distribution (Gamma). Neither is a team of one to twenty, as far as any source checked shows.
- **The largest pools are lab-held.** Coding ($34.0B) and enterprise chatbots ($25.0B) are where the labs sell their own products. Below them, US enterprise categories are $0.9B–$3.7B each, so a new entrant's room is in niches.
- **Small-team evidence is elsewhere.** Forks 04 and 05 hold it. Fit and odds for the maintainer belong to fork 08.

---

## Open questions

- **How much of each headline is paid?** Fin's $283M filed against a >$400M claim is the only check found. SpaceX's post-acquisition filings could show Cursor's recognised revenue. This fork did not read them.
- **What is the distribution below the leaders?** There is no cohort data on how many AI start-ups per category passed $1M ARR, stalled or died. Without it, category revenue cannot be turned into odds for an entrant.
- **Are niches inside large categories reachable without venture capital?** Code review, deploy and SRE tools are examples (Menlo names Greptile, Harness, Blacksmith, Resolve). That needs buyer tests.
- **Is Surge AI's bootstrapped $1B real, and how many buyers stand behind it?** It rests on anonymous reporting. A primary source would change rank 3 and §7.
- **Where do independent gross margins go?** The labs are both supplier and competitor.
- **Does the US data carry to the EU?** Menlo is US-only. Legora and Lovable are the European leaders found.

## Fork verdict

Published revenue concentrates in two places. One is coding (Cursor's company-stated >$1B in November 2025, Cognition, Lovable, Replit). The other is the infrastructure and training-data layer that sells to model builders and AI companies: Fireworks and Modal each passed a $1B run rate per their investor Menlo, and Surge AI passed $1B per anonymous press reports. After those come support agents (Sierra $400M+, Fin), voice (ElevenLabs), legal (Harvey, Legora, Clio), enterprise search (Glean) and AI video (HeyGen).

Menlo's 2026 sizing agrees. Coding ($34.0B) and enterprise chatbots ($25.0B) are 76% of US enterprise AI application spend, and every vertical is $3.7B or less. Those two largest application pools are lab-held: Claude Code and Codex take 70% of coding. Cursor was bought by SpaceX, Fin has agreed to a pending Salesforce sale, Epic ships its own scribe, and slides and writing have largely folded into suites. Most leaders are venture-funded with headcounts in the hundreds. Gamma (profitable on a $19M raise) and Surge AI (reported bootstrapped) are the counter-cases, and neither is a tiny team. Gross margins average about 50% by survey.

I am fairly sure of the coding, app-builder and support ranks, which rest on several company statements. I am less sure of the infrastructure and data ranks, where one investor or one anonymous report carries each. Below rank 7, the order is tiers. Only one figure here is filed (Fin's $283M against a >$400M claim). ARR inflation is documented, and every number comes from a winner. This fork shows where buyers pay. It gives no evidence that a team of one to twenty can collect that revenue.

## Review response

- MF1 applied: Fin is "agreed to be acquired", announced 2026-06-15, close expected by end of January 2027, in §3, §6 and the verdict. The §6 Inference now says "pending".
- MF2 applied: Midjourney's figure is removed. Every valuation without a URL is deleted (Abridge, ElevenLabs, Decagon, Clay, Legora, Rogo). Lovable now cites $6.6B (Dec 2025) from TechCrunch, and Harvey cites $15.5B from its own blog. OpenEvidence's $12B cites HLTH, and Replit uses $3B from TechCrunch. The Rogo multiple is removed.
- MF3 applied: infrastructure (Fireworks, Modal) and training-data (Surge AI Unverified, Mercor named without revenue) rows are added to §3 and §4 as ranks 2 and 3. The verdict's first sentence and the venture-funding claim are revised.
- MF4 applied: the "about 50 staff" floor is removed from §5, §7 and the verdict. Gamma's $19M raise and profitability are reported as a counter-case.
- SF5 applied: Fin's filed $283M revenue and $25.2M loss are in §1 and §5. The ">400M" claim and Dealroom's ~$110M are in §3. "No audited figure" is removed from searches that found nothing.
- SF6 applied: the count is now 13 company-stated. Abridge is out. Fin, Clio (labelled non-AI-native) and Replit ($150M, Sept 2025) are in. Cognition is marked "by inference". The §4 column is corrected.
- SF7 applied: "about equal to".
- SF8 applied: Menlo's labels are used exactly ("customer support" $2.7B). The customer-success note is separate, and "incumbents lead" is dropped from the support rows.
- SF9 applied: the Menlo attribution is limited to support. The legal and medical reading is labelled Inference.
- SF10 applied: the sample is "about 300". The 60% and 67% are marked Unverified with the SaaStr URL.
- SF11 applied: the date is removed and marked "not verified here". No search budget was left to source it.
- SF12 applied: "sources conflict" is dropped. The $26B valuation, ~50% margin and burn are added as Unverified, and the burn is reconciled with the September 2025 net-burn line.
- SF13 applied: "fork 07" becomes "fork 08" for fit, the header lists fork 07 as the demand side, and the DevScene bullet is cut from §7.
- SF14 applied: Harvey's $190M is now "Co. via press".
- NtH15 applied: "about 18 months".
- NtH16 applied: the Epic date is 2026-02-05.
- NtH17 applied: Cursor's ~60% (Feb) and 75% (Jun) are each marked as one anonymous source.
- NtH18 applied: the undated 33% scribe share is dropped.
- NtH19 applied: Glean is dated through TechCrunch 2026-05-28.
