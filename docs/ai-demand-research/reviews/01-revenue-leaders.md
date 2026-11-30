# Review — 01-revenue-leaders.md
verdict: FAIL
Checks run 2026-11-29: 34 fetches (30 read, 4 refused with HTTP 403: hpcwire.com and fourweekmba.com Menlo write-ups, aimagazine.com Perplexity, beckershospitalreview.com scribe share). The Menlo PDF was read in full via local text extraction. 3 web searches ran; 3 more were refused because the session's search budget ran out, so the completeness leads below marked "not verified here" are from the reviewer's memory. 1 repository citation checked.

## Must Fix

1. **The Fin sale is stated as done. It is pending.** §6 says "sold to Salesforce for $3.6bn (Jun 2026)", and the verdict says Fin was "sold to larger companies in 2026". The cited Irish Times piece (https://www.irishtimes.com/business/2026/06/15/salesforce-to-buy-fin-formerly-intercom-for-36bn/) says the deal was announced 2026-06-15, "Salesforce expects to close the deal before the end of January", and the price is subject to adjustment. Change: "agreed to be acquired by Salesforce (announced 2026-06-15, close expected by end of January 2027)" in §3, §6 and the verdict. §6's Inference ("the exits so far are to incumbents (Salesforce buying Fin)") needs the same change.

2. **Commercial numbers with no source.** The brief says such numbers are "not written at all". Midjourney "~$500M revenue (2025)" is sourced as "from aggregators only", with no URL (§3, line 94). Several valuations have no URL either: Lovable "$13.3B reported", Harvey "$15.5B reported later", Legora "$5.6B–$8.8B", Abridge $5.3B, ElevenLabs $11B, Decagon $4.5B, Replit $9B, Clay $7.1B, OpenEvidence $12B, Rogo ~$2B and Gamma $2.1B (lines 77–98). The OpenEvidence $12B and the Rogo ~2B also feed the multiples Inference at line 129. Change: give a URL for each, or delete it. Harvey's $15.5B is on harvey.ai's own blog (a featured-post headline at https://www.harvey.ai/blog/harvey-appoints-steve-zad-as-chief-revenue-officer, "Harvey Raises $550M at a $15.5B Valuation"), so cite that and drop "Unverified". Lovable: the cited TechCrunch piece of 2026-03-11 gives $6.6B (Dec 2025). Use that unless a source for $13.3B is found.

3. **A missing category changes the verdict's first sentence.** Infrastructure start-ups are left out of the ranking. The fork's own Menlo PDF (line 180 of the extracted text) says Fireworks and Modal "both of which passed $1 billion in revenue run rate this year". It sizes infrastructure at $99.5B, larger than applications ($77.3B), and puts AI-natives at 90% of infrastructure spend. The file mentions Fireworks and Modal in one bullet (§2) and then ranks only application categories. That makes two start-ups at a $1B+ run rate larger than every application start-up except Cursor and Cognition. Data labelling and evaluation (Mercor, which Menlo names, and Surge AI) belongs in the same gap. Surge AI is widely reported as bootstrapped with more than $1B of 2024 revenue. That is not verified here (search budget out), and if it holds it contradicts §7's "Every nine-figure company in §3 raised venture capital". Change: add an "AI infrastructure / inference platforms" row, and a data-labelling row if sourced, to §3 and §4. Either rank them, or state explicitly why the fork excludes them. Then adjust the verdict's "Published revenue concentrates in coding" sentence and the "every revenue leader is venture-funded" claim.

4. **The verdict's "at least about 50 staff" floor has no source.** The only source cited for Gamma's ~50 staff, Sacra (https://sacra.com/research/rip-ai-slides-2022-2026/), does not give a staff count. It does state that Gamma raised only $19M and stayed profitable, which cuts against §7's "most of it at $100M or more per round". The floor is used in §5 (revenue per employee), in §7 and in the verdict. Change: source the headcount or remove the floor. Also report Gamma's small raise as the counter-case it is.

## Should Fix

5. **"No audited figure found" overlooks one in the fork's own source.** The Irish Times piece cites Intercom's filed accounts: 2025 revenue $283M, losses $25.2M. It also cites Fin's website claim of "more than $400 million in recurring revenue". That gives one filed revenue figure next to a marketing run-rate, which is the very check §1 and the Open questions ask for. Change: add it to §1 as an example and remove it from "Searches that found nothing". Add Fin/Intercom's company-stated >$400M to §3. Dealroom (https://dealroom.co/charts/fin-intercom) gives the Fin agent at ~$110M ARR (Apr 2026), from company disclosures plus Sacra.

6. **The §3 count of "11 companies with company-stated ARR ≥$100M" is wrong in both directions.** It includes Abridge "only through an estimate", which is not company-stated by the file's own definition. It omits several that qualify:
   - Fin/Intercom (above).
   - Clio, $500M ARR, which Clio announced itself (https://techcrunch.com/2026/05/13/clios-500m-milestone-arrives-just-as-anthropic-ups-the-ante, cited in §6 but missing from the legal rows).
   - Replit, >$150M annualized, company-announced in Sept 2025 (https://techcrunch.com/2025/09/10/replit-hits-3b-valuation-on-150m-annualized-revenue). This also contradicts the "no company figure" basis for its Sacra-only row.

   Cognition reaches ≥$100M only by inference ($73M Devin, then Windsurf "more than doubled"), so say so. Change: recount, and carry the corrections into the §4 "Independent companies ≥$100M" column. Legal then has 3 (with Clio, labelled as a 2008 practice-management firm, not an AI-native) and support has 2.

7. **The Menlo inference is wrong.** §2 says "the non-lab remainder ($10.1B) is larger than all of vertical AI combined". Menlo gives both as $10.1B (PDF text lines 241 and 266). Change: "about equal to".

8. **Support and customer success are conflated.** §2's row "Customer success / support $2.7B … Incumbents lead overall" merges two Menlo categories. Menlo gives "customer support, $2.7B market, up 4.3x" for Sierra and Decagon. It lists "customer success" among the five incumbent-led categories, worth $6.5B combined with IT, data science, HR and marketing. Change: quote Menlo's labels exactly. Drop "Incumbents lead overall" from the support rows in §2 and §4 unless Menlo's chart shows it for support.

9. **The fork's own reasoning is attributed to Menlo.** §6 says independents compound where "Menlo describes as needing embedded deployment work: support agents with forward-deployed engineers, and legal and medical with workflow and compliance depth". Menlo names forward-deployed engineers for support only (PDF text line 255). Nothing about legal or medical "compliance depth" is from Menlo. Change: limit the Menlo attribution to support and label the legal and medical part as Inference.

10. **ICONIQ figures are mislabelled.** The ICONIQ page (https://www.iconiq.com/growth/insights/state-of-ai-2026) says "about 300 executives", not ~305. It gives 45% / 53% / 59%, but no application-layer 60% and no infrastructure 67%. Those come from SaaStr's write-up, a secondary source, yet they are labelled Documented. Change: mark the 60% and 67% as Unverified (secondary), cite the SaaStr URL, and correct the sample size.

11. **The Tome shutdown date is not in the cited source.** The Sacra page gives Tome's 10M users and $3.5M ARR, but not the "2025-04-30" shut-down date. Change: cite a source for the date or remove it.

12. **Cognition figures are mislabelled.** Cryptobriefing (https://cryptobriefing.com/cognition-900m-arr-800m-cash-burn/) says the $492M was "disclosed in a May 2026 fundraise". It gives the figures in sequence, so they do not conflict. It also reports enterprise gross margins near 50%, about $800M of planned burn, and a $26B post-money valuation (May 2026). The file says "sources conflict", leaves the valuation as Unverified, and lists "a 2026 gross margin a coding company stated" as not found. Change: drop "sources conflict". Add the ~50% margin and the burn to §5 as Unverified (secondary). Reconcile the burn with the "lifetime net burn under $20M" line, which is a September 2025 figure.

13. **Fork ownership is misassigned, and §7 drifts into fit.** The header says fork 07 owns "fit to the maintainer", and §7 twice says "fork 07 owns fit / that judgement". Under `_brief.md`, fork 07 is the demand side and fork 08 (`08-fit-and-odds.md`) owns fit. §7's "A cheap reading for the maintainer" bullet, on DevScene's proximity to coding and support, is fit analysis. Change: replace "fork 07" with "fork 08" in these places, and either cut the DevScene bullet or reduce it to one line that points to fork 08.

14. **The Harvey $190M is attributed to the wrong source.** The file says "Co. (CEO post via press)". Artificial Lawyer (https://www.artificiallawyer.com/2026/01/08/harvey-hits-190m-arr-building-memory-personalisation/) reports it as a company milestone and does not attribute the figure to the CEO. Change: "Co. via press".

## Nice to Have

15. Legora: the release says "about 18 months" from $1M to $100M, not "under 18 months" (§5).
16. Epic: the MedCity piece was published Thursday 2026-02-05 and says the launch was "on Thursday". Use 2026-02-05, not 2026-02-04.
17. Cursor: the $2B press figure (TechCrunch, citing a single Bloomberg source) gives about 60% from large corporate customers. Dealroom's 75% is for the $4B figure and also rests on "a person familiar". Note that both rest on one anonymous source each.
18. The Becker's scribe-share URL returned 403 here and could not be checked. If it cannot be dated, drop the 33% figure.
19. The Glean press page carries no date. Cite the TechCrunch 2026-05-28 piece as the dating source in §3.

Verified as stated:
- Menlo PDF figures, all as written:
  - Method: nearly 400 US decision-makers, Morning Consult, 8–26 Sept 2026, annualized run rate.
  - Totals: $176.8B, of which applications $77.3B and infrastructure $99.5B. Labs take $122.7B (69%).
  - Coding: $34.0B, up 7.7x. Claude Code and Codex hold $24.0B (70%), from about $1B a year earlier; the rest is $10.1B, led by Cursor, Cognition, Factory and Lovable.
  - Chatbots: $25.0B, up 3.0x, labs' apps $15.5B (62%). Together with coding, 76% of application spend.
  - Categories: healthcare $3.7B (2.5x), legal $1.8B (2.8x), IT $1.6B (2.3x), sales $1.4B (3.6x), marketing $1.2B (1.8x), HR $0.9B (2.5x). Incumbent shares: ServiceNow 91%, Workday 68%.
  - Shares: AI-natives 77% of application spend, start-ups 61% excluding the labs. Vertical AI $10.1B.
  - Named tools: Greptile, Harness, Blacksmith, Resolve. Menlo's portfolio includes Anthropic, Lovable, Legora, OpenEvidence and Suno.
- Cursor: >$1B annualized at $29.3B (2025-11-13); $4B (early Jun 2026, Dealroom, one source); SpaceX acquisition for $60bn, closed 2026-08-14.
- Cognition: Devin $1M → $73M, Windsurf "more than doubled", net burn under $20M, $10.2B (2025-09-08).
- Lovable: $400M with 146 full-time staff (Feb 2026); $500M+ (2026-06-09); ARR computed as prior month × 12 (Fortune).
- Sierra: $400M+ (2026-10-30), $150M+ added in Q3, six months then five months per doubling.
- ElevenLabs: $350M at end 2025, >$500M in the first four months of 2026, 530 staff.
- Glean: $300M, consumption caveat, $7.2B.
- HeyGen: >$200M, doubled in eight months (2026-06-25).
- Legora: >$100M and 1,000+ customers (2026-04-02).
- Harvey: "more than $100 million in ARR" added in Q2 (2026-08-04).
- Fin/Intercom: Salesforce $3.6bn announcement (2026-06-15).
- TechCrunch ARR-inflation piece: CARR, free pilot, 70%, and $50M vs $42M are all anonymous, as labelled.
- 11x: fake logos, CARR response.
- Stripe: 24 vs 37 months (2024 vs 2018 cohorts); twice as many start-ups reached $10M in three months, no counts given.
- TechCrunch margins piece: Windsurf "very negative" from one anonymous source.
- Sacra (slides page): Tome 10M users and $3.5M ARR; Gamma $102M (Oct 2025); Genspark $250M; Manus $127M; "collapsing into a feature".
- Jasper: $80M in 2022, forecast cut of at least 30% per "sources familiar", layoffs.
- Clio and Anthropic: Claude for Legal launched Feb 2026 and expanded around 2026-05-12; Harvey and Legora rely on Claude.
- Epic: native charting launched, and the named scribe start-ups.
- Replit: ~$525M (Apr 2026) is a Sacra estimate, as labelled.
- Repository citation: `docs/paid-team-layer-research.md` → `## How this was researched` (line 19) defines the three statement kinds as cited.
- Structure: fixed opening, `## Open questions` and `## Fork verdict` are present; length is about 4,000 words, at the upper bound.
