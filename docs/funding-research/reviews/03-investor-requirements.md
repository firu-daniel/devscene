# Review — 03-investor-requirements.md
verdict: FAIL
Checks run 2026-12-18: about 45 pages opened (including archived GitHub pages for dated star counts), 12 searches, 5 repository citations.

## Must Fix

1. **§3.1, Herdr row: one traction figure is attached to two events.** The row puts "YC, August 2026; $6M seed … 2026-09-08" beside 25,000 stars and 340,000 downloads.
   - Evidence: both figures come from the 6 August post announcing YC ([post](https://herdr.dev/blog/herdr-is-joining-y-combinator/)). The [seed post](https://herdr.dev/blog/herdr-raised-a-seed/) gives no traction. The figures are therefore from after YC's decision and before the seed announcement.
   - Dated counts, from Wayback Machine copies of `github.com/ogulcancelik/herdr`: 429 (6 May), 3,066 (29 May), 6,961 (24 June), 13,995 (8 July), 20,573 (25 July), 22,327 (29 July). A third party gives 31,766 on 23 August (search excerpt, Unverified).
   - Fall 2026's on-time deadline was 27 July (search excerpts of secondary listings, Unverified). The application and decision dates are not published.
   - Change: split the row into YC and seed. For YC, write "25,000 at the announcement; at most about 22,000 by 29 July; count at application unknown". For the seed, write "no figure in the post". Add that growth from about 400 to 20,000 stars took under three months, which is part of what was funded.

2. **§5.3: "HashiCorp is the warning. Investors backed the shape and customers refused it."** The cited source does not support the first half.
   - Evidence: [TechCrunch](https://techcrunch.com/2014/12/09/hashicorp-announces-new-devops-management-tool-and-10m-in-funding) says the lead investor saw the popularity of the open-source pieces as a good sign. §5.2 reports this correctly, so §5.3 contradicts it.
   - The next sentence, that Studio "has the same problem", is an unlabelled inference and overreaches. Atlas failed because no one organisation in a customer would buy the whole stack ([Pragmatic Engineer](https://newsletter.pragmaticengineer.com/p/mitchell-hashimoto)). GraphScene, RagScene and TraceScene would ship as dependencies, not as separate purchases. The real dependency is Studio on DevScene.
   - Change: write "Investors backed the popularity of the parts; customers refused the combined product". Label the Studio comparison Inference and limit it to Studio requiring DevScene.

3. **§9: "Every funder here asks for that evidence" (a stranger returning) is false, and evidence on the other side is left out.**
   - The file itself reports YC at 40% "just an idea" and Seedcamp at "pre-product and pre-revenue". EF needs no idea ([FAQ](https://www.joinef.com/faqs/)).
   - [Credo](https://www.credoventures.com/) says it writes the first cheque "before product, before revenue, often before a deck". The file omits this for its best-fit fund.
   - The cited [Redpoint](https://www.redpoint.com/content-hub/written/so-how-many-stars-is-enough/) study says its author is "more than willing to make seed bets" before an open-source release, and that 2 of Redpoint's last 3 open-source seeds that year were pre-product. §3 omits this.
   - Change: replace the sentence with "Several state they do not need it; the recent deals found mostly had it, or a founder record". Add the Credo and Redpoint statements to §3 and §6. The verdict "competitive for none" can stand as Inference, but it then rests on the missing founder record as well as missing users, so say that.

## Should Fix

1. **§6, Credo: cheque size and the limit of the fit.** Its site states $1M–$5M cheques; the table gives only fund size. The SuperPlane precedent was two founders with a known earlier company, and Credo's partner cites that record ([Tech.eu](https://tech.eu/2026/06/24/superplane-secures-26m-to-turn-production-operations-into-an-ai-native-workflow-layer/)). Add both. State that "best fit" means region, stage and sector, not likelihood.
2. **§7, GapMinder: two stated criteria are missing.** Its [thesis](https://gapminder.vc/) asks for "complementary skills across team members" and "early signs of traction". The first counts against a solo founder. Add it.
3. **§7: the most relevant Romanian deal is missing.** GapMinder led a $2M pre-seed in Genezio, a Romanian developer platform, in April 2024, with Underline ([Business Forum](https://www.businessforum.ro/economy/20240405/genezio-raises-2-million-pre-seed-round-160)). Fork 02 already has it. Codeplain, the only deal cited, is Slovenian. Add Genezio and its serial founder.
4. **Antler: the amount is readable.** The file says no 2027 terms were readable and gives no cheque. The [site](https://eu.antler.co/) shows "€500K first investment decision" and the cited [post](https://www.antler.co/blog/introducing-antler-one) says "up to €500K initial investment at pre-seed". Add it, and keep only the equity share as not found.
5. **Visas are almost absent.** §2.4 says SFP "cannot sponsor visas" and drops the rest: it works with founders on visa types and says not to let this stop an application ([programme](https://solofounders.com/program)). EF says a visa may be needed for London and that it does not provide one ([FAQ](https://www.joinef.com/faqs/london/)). YC and speedrun offer help after acceptance. Add a visa column to §2.2 and a **Lawyer** mark.
6. **Missing case: Supermemory.** Solo founder, open source, an SFP company, about $3M in October 2025 ([post](https://supermemory.ai/blog/supermemory-raises-3-million-and-building-the-best-memory-engine-for-llms); TechCrunch says $2.6M). The post cites 50,000+ users and 10,000 stars for the earlier consumer app; an archived GitHub page shows 11,359 stars on 10 October 2025. It is closer to RagScene than Herdr is and shows a lower bar. It does not change the verdict.
7. **TraceScene's status differs between sections.** §4.3 labels "nothing for an investor to see as a company" as Inference. The fork verdict states "is not an investable product" flatly. Write "in this fork's judgement", and say no funded library that only records traces was found, if that was searched.
8. **§4.5: RagScene's second place is not argued.** The file found no 2026 round for plain open-source retrieval, but cites SuperPlane, Modiqo and Restate near GraphScene with nodes. The order holds only if distance from a first conversation outweighs category interest. State that criterion, and that the order reverses without it.

## Nice to Have

1. §8: add EF's XF2 Experienced Founders Program in London (7+ years' experience and an earlier startup; register interest only) ([apply](https://apply.joinef.com/)). It answers the "early careers" objection, if the founding condition is met.
2. §1: "5–10% at once" leaves out SFP's 2.5%, shown in §2.3.
3. §2.4: speedrun asks for about one day a week in its office, and says some founders commute ([FAQ](https://speedrun.a16z.com/faq)). "Twelve weeks in person" overstates it.
4. §3.1: mark the Dealroom and SaaS News rows secondary, as §2.5 does. Add that Paradev was in YC's Spring 2026 batch.
5. Length is about 4,800 words against a 4,500 ceiling.

Verified as stated:
- **Deadlines:** YC Spring 2027, 15 February 8pm PT, answer by 5 March; EF London, 10 January 2027; SFP "Apply by Feb. 2027", rolling; speedrun SR008 closed 1 November; Techstars London closed 18 November.
- **Terms:** YC, speedrun, Techstars, EF London, EWOR (both fellowships) and SFP, as in §2.3. The 72% arithmetic holds.
- **Eligibility:** YC, speedrun and Techstars accept solo founders in writing; SFP is for them; EF takes individuals. YC needs no company to apply, accepts applicants from anywhere, and invests only in US, Canada, Cayman or Singapore corporations, with a flip for others. No page opened excludes Romania.
- **Herdr:** one founder, Ankara, Fall 2026 batch, $6M led by Bessemer, AGPL to Apache-2.0 (licence commit 22 July 2026).
- **HashiCorp:** $10M Series A, five tools, Atlas's failure and its cause.
- **Others:** Credo's fund and its UiPath, ElevenLabs and SuperPlane roles; GapMinder's €0.5–5M, developer-tool preference and Codeplain lead; the Bloop quotation; slicer.dev; Paradev; Cognee; Pydantic; Astral; VoidZero's seed; Redpoint's medians; Extruct's 22 of 199; the TechAngels figures.
- **Repository citations:** the cited headings exist; the GraphScene audience, clean-IP, TraceScene scope and low-confidence team-feature statements match. For RagScene only the heading was checked.
- **F4:** apart from Must Fix 2, both sides are argued, the search limit is stated, and the conclusions are labelled Inference. Studio over DevScene as lead follows from F1.
- **Not checked:** Carta figures, OCV's equity range, the Sidley, Kingsley Napley, DLA Piper and Morgan Lewis notes, Point Nine, Runa and the GitHub Fund.
