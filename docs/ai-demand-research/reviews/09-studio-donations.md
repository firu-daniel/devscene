# Review — 09-studio-donations.md
verdict: PASS
Checks run 2026-11-30: 25 WebFetch (22 distinct URLs cited by the file, plus 3 to resolve Unverified rows), 1 WebSearch, 13 repository citations (7 in this repository, 6 in `devscenestudio`).

## Must Fix

None.

## Should Fix

1. **SIL R11 cells quoted without their scenario.** §6 "Illustrative yield" and `## Fork verdict` give "45–65% for a first sponsor; 1–3% for about €1,500" with no scenario. Those are the **S1** cells (60 route hours a month, 35 of them promotion). The **S0** cells are 10–25% and ≤1% (`docs/scene-integration-layer-research/README.md:53`, header at `:42`; `README.md:236` says "under S1"). §8.4 says monetising "is not the focus" (`README.md:230`), so S0 may be the more likely row. Change: quote both rows, and say which one the "raises the chance of a first sponsor" sentence moves.
2. **GitHub one-time sponsorships are documented, not unchecked.** The cited page says sponsors "can choose between one-time and monthly payment amounts", and it lists Romania (https://docs.github.com/en/sponsors/getting-started-with-github-sponsors/about-github-sponsors). Change: mark the §5 row Documented, and drop the one-time part from the 4th open question.
3. **Thunderbird "What's New" appeal has no source.** Neither the 2022 report nor the 2023–24 report (https://blog.thunderbird.net/2024/10/thunderbird-annual-report-2023-2024/) mentions a What's New page appeal. §1's inference that "both asks are contextual" leans on it. Change: source it, or drop it and rest the static-versus-contextual point on the year-end appeal and the Wikipedia banners alone.
4. **The Thunderbird "later years" row can be partly upgraded and partly corrected.** The 2023–24 report documents $8.6M for 2023, "over 300,000" contributors, more than 515,000 transactions (about 26% recurring), an average of $16.90 and a median of $11.12. The 2024 figure of $10.3M from 539,000 transactions and 335,000 donors is still a search summary only, so it stays Unverified. §1's inference "gifts of about $10" does not hold for Thunderbird: the averages are $16.90 (2023) and about $21 (2022, staff reply on the 2022 report). Change: split the row, and correct the gift size.
5. **The "no conversion rate found" claim is not fully tested.** Thunderbird publishes donor counts (300,000+ in 2023). Set against its published user count, that gives a donors ÷ users ratio for a contextual in-app appeal at scale. Its user count was not checked in this review. Change: compute the ratio with a cited user count and label it Inference, or say why it does not transfer. As it stands, the 1–3% giving rate in §6 is an Assumption with no anchor at all.
6. **The ladder rejection is argued from judgement, but its table cell is written as fact.** "Confirmshaming" is cited to no source, and the term normally means guilt-laden wording on the decline option, which the ladder does not have. Nothing measured shows that a Donate step on a rating scale costs goodwill. The §6 cell "**High**: equates paying with satisfaction; confirmshaming" carries no label. Change: label it Inference or judgement, cite a definition (for example deceptive.design) or drop the term, and note that a ladder against a split widget could be A/B-tested.
7. **The case against an overall score leans on Audacity without its confound.** The 2021 backlash came alongside the Muse Group takeover and the plan to use Google and Yandex analytics. The vote counts are as stated (https://github.com/audacity/audacity/pull/835: 246 thumbs-up, 3,315 thumbs-down, closed unmerged). But the reaction was not only to opt-in telemetry as such. Change: name the confound in §4 B, and lower the weight `## Fork verdict` gives "the Audacity reaction" as grounds for confidence.
8. **§6 "Expected yield" for 2a cites Thunderbird for "the moment of success".** Thunderbird's appeal ran at year end, not after a success, so it supports "contextual" but not "after success". Change: drop Thunderbird from that cell, or reword it.
9. **Line 62 says "data Studio already shows on Details".** That contradicts line 8, which says the screens are not built. The planned Details screen lists status, timings, analytics, actions and a log tail (`devscenestudio/research/architecture-research/_brief.md:15`). Plan size, review rounds and user-review findings are not on that list. Change: write "would show", and cite the brief.

## Nice to Have

1. **Cite core-js directly.** The core-js row describes "a `postinstall` message", but SIL-08 → §1.3 does not mention one. The primary post does: "I added a message in `core-js` installation" (https://sources.debian.org/src/node-core-js/3.33.2-1/docs/2023-02-14-so-whats-next.md). Cite it directly.
2. **What the link button already has, and what it lacks.** Existing assets: this repository already has `.github/FUNDING.yml` (`github: firu-daniel`) and a root `funding.json`. The Studio repository has no `FUNDING.yml`. Studio's main process denies every window open and every navigation today (`devscenestudio/src/main/main.ts:21-22`). The planned route is an `openExternal` allowlist (`devscenestudio/research/product-startup-research/07-additional-criteria.md:228`). Change: say the link reuses the existing Sponsors handle, and count the allowlist in the build cost.
3. **The verdict is 12 sentences against a brief of 3–8.** It also says "from the third Done run", while §2 says "never on the first completed run". And "the thumbs may stay on every Done run" sits beside "show the row at most three times" without saying which part is capped. Change: shorten the verdict, and say the cap governs the support line only.
4. **Audacity wording.** "Optional and disabled by default" comes from a maintainer comment in the PR thread, not from the PR description. Attribute it that way.
5. **Apple citation.** "Paid, incentivized, filtered, or fake" sits in the Section 3 preamble, not in a numbered guideline. Cite it that way.

Verified as stated:
- **GitHub Sponsors:** 0% from personal accounts; up to 6% from organisations (3% card plus 3% GitHub), with the card part avoidable by invoice; Romania listed as a supported region.
- **GitHub tax page:** "responsible for evaluating and paying their own taxes"; a W-8BEN is required; GitHub does not withhold.
- **Thunderbird 2022 report:** $6,442,704; the "first-of-its-kind, in-app donation appeal at the end of year"; "approximately 300,000 daily users"; "more than 99.9%"; the staff reply "43% … $5 – $20".
- **Wikipedia FY2023–24 report:** $170.5M; over 17.4M donations; banners 35%; email 18.6%; 76% fewer complaints about banner persistence against two years earlier; the $10.58 vs $10.05 mismatch is real.
- **Signal:** the post is dated 2023-11-16; the "fully supported by small donors" goal holds; it links to giving in the app; it mentions no reminders.
- **Obsidian Catalyst:** $25 / $50 / $100, with early access, channels and badges.
- **npm:** the `fund` option shows the message at the end of each `npm install`.
- **VS Code manifest:** the `sponsor` field is a URL; the page does not say where it is shown.
- **StandardJS recap:** dated 2019-08-28; two sponsors withdrew; both quotes hold; maintainers were supportive, users less so.
- **Google Play in-app review guidance:** all quoted rules hold, including "Do you like the app?", the quota, and no button trigger.
- **Apple:** 5.6.1 "we will disallow custom review prompts"; 3.2.2(x) bars forcing a rating to unlock a feature.
- **YouTube:** dated 2009-09-22; "overwhelming majority"; "pretty much all or nothing".
- **Netflix:** dated 2017-04-05; "astounding 200% increase in ratings activity".
- **NN/g:** covers Likert and semantic-differential scales only; recommends optional text fields; no comparison of thumbs, stars or NPS.
- **Homebrew:** collects install and command events; shows a notice before the first event; opt-out with `brew analytics off`.
- **VS Code telemetry:** a single off setting that does not cover extensions.
- **Stripe RO pricing:** EEA 1.5% + 1.00 lei, UK 2.5%, international 3.15%, +2% for currency conversion; Payment Links at no extra charge.
- **Liberapay:** no platform cut; Stripe about 3%, PayPal 5.1%; one-time donations "aren't properly supported yet"; Romania not listed.
- **Open Source Collective:** 10% host fee; Wise and PayPal payouts; the "not structured to process business income intended for individual benefit" quote holds.
- **fiscalitatea.ro (2017-01-04, secondary):** art. 62 lists sponsorship or patronage (item l) and "moștenire ori donație" (item p) as non-taxable. It is correctly labelled Unverified.
- **Audacity PR #835:** 3,315 thumbs-down against 246 thumbs-up; closed.
- **Thunderbird 2023:** $8.6M (2023–24 report).
- **Repository citations:**
  - `README.md` → `### 8.4` (decision; R11 the only route left).
  - SIL → `### 4.6`: 300 €5 sponsors.
  - SIL-03 → `### 3.2`: Porzio's gated screencasts.
  - SIL-04 → `### 5.1`, line 173: the CRA "not monetised" wording and the recital mirror (Unverified).
  - SIL-08 → `### 1.3`: core-js, about $400, 250 million downloads.
  - Studio briefs: board columns, Details contents, repo dropdown, doctor icons, "donations link", no Claude session.
  - Aptabase: EU hosting, no device IDs (`07-additional-criteria.md:202`).
  - Studio's renderer is a fixture skeleton.
  - The Studio repository is public (`gh repo view` → PUBLIC).
- **Arithmetic:** 200 × 1–3% × €5 = €10–30; €1,500 ÷ €5 = 300 sponsors; 300 ÷ 2% = 15,000 users.
