# Review — 12-revenue-odds.md
verdict: FAIL

Checks run 2026-11-29, as briefed for this fork. Checks 1–2 were replaced by (a)–(d). Check (a) covered 34 cited anchors against forks 01, 03–11 and every piece of arithmetic shown. These hold, with the caveats SF6 lists: Valsorda (F08 §1.1, §2), Speedshop $3,000, six months, 41 businesses (F08 §1.1), €103 (F08 §3.2), Liu $20k–$50k "for example" (F08 §3.1), NobleProg £4,800 for 21 h, Husain and Shankar $4,500, Liu closing courses (F08 §5.2), the F08 §5.3 stops, enterprise over half of Claude Code revenue (F10 §2), Builder Methods $299 and 5,644 stars (F10 §5.4), OpenHands $500 and 94,533 stars, Terragon (F10 §5.3), F10 §9 stop 2, Sidekiq 140 × $500 and 33 × $50 (F03 §4.1), the PySimpleGUI quote and $150 (F03 §3.1, §4.2), $1,430 and 40% (F03 §3.1), the three .NET relicensings (F03 §2.2), Healthchecks 652 / $14,043 / nine years (F07 §3.3), F07 §8's $100, 10–15 + 3–5 days, 2–4 h a week, 6 months / 30 days, 96 run records (F06 §2.4), F06 §6.2 and §6.4, F01's "probably small to none", F09 §3's 2 / 2 / 596 / 16 days, OpenClaw "solo" Unverified, zero profit (F09 §1.4), F05 §3.4, §3.8, §3.9, F04 §3.3 and F11 §2.2. The arithmetic re-done also holds: 103 × 15 = 1,545; 103 × 39 = 4,017; 4,000 / 3,000 = 1.33; 18,000 / 1,430 = 12.59; 150 / 1,500 = 0.10; 18,000 / 299 = 60.2; 48,000 / 299 = 160.5; £4,800 × 4 = £19,200; 1,500 / 500 = 3; 4,000 / 500 = 8; 3 / 0.005 = 600; 3 / 0.001 = 3,000; 1,500 / 100 = 15; 4,000 / 100 = 40; 14,043 / 652 = 21.54. The complement (100 − C5's 60–80 = 20–40) holds too. Check (b) checked threshold order in every cell: it holds, except SF7.

## Must Fix

1. **The verdict misstates the file's own table.** Line 281 says the team tier, dashboard, connectors, licence-required payment and private delivery "each sits near 10–20% for any payer" at 24 months. §2 gives R5 4–12, R7 4–10 and R8 3–9 (lines 74, 78, 81). Only R4 (10–22) and R9 (10–20) fit. §5.1's own "around one in ten" (line 251) is the accurate reading. The same verdict says "without promotion, every route's odds fall to a third or less". R7 (a) falls only to about half: S0 1–3 against S1 2–6 at 12 m, and 1–5 against 4–10 at 24 m, so about 0.4–0.5 at midpoints. R1 (a) at 24 m is 18.5 / 55 = 0.34. **Change:** say "R4 and R9 near 10–20%, R5, R7 and R8 near 3–12%", and "to roughly a third, about half for R7". The synthesis will copy these sentences.
2. **The (d) threshold is credited to the maintainer with no source.** Line 22 calls €4,000 "The maintainer's suggested EU anchor". Neither `_brief.md` (R3.1–R3.8, the framing) nor issue #497 sets a figure, and no fork does either. A grep for "anchor", "€4,000" and "4,000 a month" across forks 01–11 finds nothing. The fork says it read nothing beyond the forks (line 7). **Change:** delete the clause, or cite where the maintainer said it. Keep the €103 × 39 and 1.3-retainer derivation.
3. **The odds are not tied to a stated total effort budget, though R3.6 and R3.8 require one, and the headline rests on it.**
   - The route budget of about 25 h a month (line 18) is for one route. S1 adds about 8 h a week, roughly 35 h a month (line 24).
   - C1–C5 never say whether each part gets its own 25 h. C5 under S1 could be about 35 + 3 × 25 ≈ 110 h a month before any paid delivery. That is two-thirds of a full-time month, and the verdict's 60–80% / 25–40% headline stands on it unstated.
   - Fork 08 §5.3's 20–25 h already *includes* "outreach, writing" (F08 line 197). R1 under S1 here is therefore about 60 h a month, 2.4 times the budget fork 08's month 3/9/12–15 stops were set for. Yet line 108 reuses those stops unchanged.
   - S1 has no stop rule of its own, even though the verdict calls "whether to spend about 8 hours a week on reach" the first real choice.

   **Change:** add a column or a line giving the total monthly hours for each route and each combination under S0 and S1. Say whether the F08 stops are rescaled. Give S1 a measurable reach target and a stop of its own, for example by month 3: qualified conversations, readers, outside adopters.

## Should Fix

1. **R1's (c) arithmetic implies (d), so the c–d gap is unexplained.** Line 105: one pilot a quarter "at the low end of Liu's example range clears" (c). $20,000 a quarter is about €6,700 a month, above (d)'s €4,000. Yet R1 S1 24 m gives c 18–32 against d 7–15. Liu's figures are an established consultant's illustrative build proposals (F08 §3.1, Review response Must 1), and F08 §3.3 prices no Scene package. **Change:** state the pilot price assumed (Inference). Express (c) and (d) as the number of clients a quarter needed at that price, and give the reason the c–d gap is the size it is.
2. **The confidence labels contradict each other.** §5.1 rates R1 at S1 24 m "Moderate on (a)" (line 240) and R9 "Low to moderate" (line 244). §5.2 says "Least: … the whole S1 column" (line 256) and "Also weak: R4 and R9" (line 257). **Change:** align them, for example "Low" for every S1 cell, with R1 (a) "low to moderate" if argued.
3. **The ranking criterion is inconsistent.** Line 249 says sponsorship "is ranked by (c)". But R3 (c 6–15) ranks above R2 (c 10–22), and R9 (c 1–4) ranks above R11 (c 1–4) with the same range. **Change:** state one criterion, for example (c) and then (a), and re-order R2 and R3.
4. **The survivorship bias is named but not applied, and the non-survivor base rates the forks hold go unused.**
   - §5.3 says survivors push R1, R2 and R9 upward (line 261), but no cell is said to have been lowered for it.
   - Unused: Vibe Kanban's shutdown, "the vast majority are free users and we couldn't find a business model" with 28,850 stars (F10 §5.3, line 131; F10 §9: "use without payment is a known failure mode"), which bears directly on R4 and R9.
   - Unused: "two orchestration products shut down in 2026" (F10 §9).
   - Unused: Toodles' "zero paid users" and core-js's ignored funding requests (F08 §1.3).
   - Unused: F10's finding that no solo maintainer sells a harness licence or team key (F10 verdict), which bears on R4 and R7.

   **Change:** cite these under R4, R7 and R9 as the counter-base-rate. Say explicitly whether the ranges already carry a survivorship discount, and how large it is.
5. **R4's paying share is carried as if sourced and then changes unit.**
   - Line 129 says "the paying share of users is a small fraction of 1% (F03 §4.3)". F03 §4.3 labels that Inference, resting on an Unverified PySimpleGUI figure ("600 of hundreds of thousands" users), and adds "This rests on thin evidence".
   - Line 131 then applies 0.1–0.5% to *adopting teams*. A per-user share applied to teams is not the same quantity, since one company buys for many users. F03 says companies, not individuals, pay.
   - **Change:** carry the label ("F03's Inference from an Unverified per-user figure"). Say that a per-team share is likely higher than a per-user one and that no fork sources it. Widen or justify the 600–3,000 range.
6. **Caveats were dropped where anchors were carried.**
   - €103 is a self-selected survey of German-speaking freelancers, mostly in software, consulting and IT, with no AI rate (F08 §3.2).
   - Speedshop sells Rails performance expertise, not setup of Puma, so it is "expertise around a tool" (F08 §1.1 inference). R2 uses it as the own-tool retainer anchor (line 113).
   - F06 §4's gating evidence comes from hosted or large vendors and "shows what customers accept paying for, not that a solo maintainer's module would sell" (F06 line 131). R4's "strongest of any paid feature" (line 129) omits that.
   - F07 §8's $100 is "for comparison only … not a forecast" (F07 line 248), yet it is R9's price (line 166).
   - OpenHands' $500 tier sits on about $24M raised (F10 §7, line 176).

   **Change:** carry each caveat in a clause where the number is used.
7. **The grouped "b–d" cells break horizon monotonicity for (d).** At S1, R5 is "≤4" at 12 m and d "≤1" at 24 m (line 75). R8 is ≤2 against ≤1 (line 82), and R10 ≤3 against ≤1 (line 88). As written, d at 24 m can sit below d at 12 m. **Change:** split b, c and d into separate cells in every column, as the 24 m cells already are.
8. **What a cell is conditioned on is never stated.** Is each cell P(threshold | the route is attempted at the stated budget), or P(threshold) unconditionally? R6, R8, R10 and R12 get positive odds while their tests say "None", so they are not attempted. R4 and R9 assume a build that is outside the budget (line 129). **Change:** add one line to `### The frame every estimate uses` saying what each cell is conditioned on. Mark the routes that are not attempted as "if pursued anyway".
9. **R3.7 calls for judging what promotion would take, and this is only half done.**
   - R4 computes 600–3,000 adopting teams for (c) (line 131). R9 computes 15 payers but no adopter count, and R11 needs 12.6 times the mean. None of them says how many adopters or sponsors S1 must yield to get there, or whether 24 months of S1 plausibly does.
   - **Change:** for each audience-gated route (R3, R4, R9, R11), state the audience the threshold needs and the S1 reach it implies. That makes the S0–S1 gap auditable rather than only "the most judgemental number".
10. **R2's reasoning does not match its cells.** Line 112 says one Speedshop-sized retainer clears (c), "so (c) sits close to (a)". But (c) is about half of (a) in every S1 cell: 6–14 against 12–25, and 10–22 against 22–40. **Change:** either raise (c), or explain why about half of the first retainers would not still be running in the last three months.
11. **C2's tier-only figure sits in the wrong row.** "Tier revenue by month 24, alone: 8–18" is in the (c) row's "Why" cell (line 212). Line 227 compares it with R4 alone's 10–22, which is R4's (a). **Change:** move it out of the (c) row and label it as threshold (a).
12. **The file does not comply with the brief on length.** It runs 5,291 words (`wc -w`), against the brief's 2,000–4,000. The verdict runs 12 sentences, against 3–8. **Change:** trim the verdict to 8 sentences or fewer. Compress §3's per-route "Leans on" lines where they repeat §2's sources.

## Nice to Have

1. Line 11: F09 §3's 596 downloads include CI restores. Carry that.
2. Line 129 cites spend controls to F06 §2.4; they are in F06 §4. The OpenHands price (line 130, "F10 §7") is tabled in F10 §5.1.
3. Line 108: F08's month 12–15 stop also has "or no repeat retainer". Add it.
4. R5 (line 141) has no time box or stop. Add one, for example "drop if no two prospects name the same tracker by month 9".
5. The "Folded" paragraph (line 48) omits the self-run agent builder, F06 §5.3: "adds no new self-run paid line" but "could … raise what the governance line charges". Fold it into R4 explicitly.
6. R7 cites F11 OQ4 for "decide before the next npm release" (line 155). OQ4 concerns `graphscene/` and `devscene-flow-host/` future versions, not the core. Cite it as such, or as F11's verdict.
7. Line 229's "S0 with every route tried" exceeds any single-person budget. Say "R1 and R11 under S0", which is what the 65–85% actually derives from.
