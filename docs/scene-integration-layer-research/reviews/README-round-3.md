# Review — README.md (round 3 synthesis)
verdict: FAIL

Checked on 2026-11-29 in the working copy against `_brief.md` (R3.1–R3.8), `_review_brief.md`, issue #497, the twelve forks with their `## Review response` sections, and every file in `reviews/`. As instructed, checks 1–2 are replaced by (a)–(e); checks 5–8 follow. `reviews/README.md` (round 2) is left untouched.

**(a) Faithfulness. 47 claims were checked against the fork section cited. These hold:**
- **Fork 12's odds.** All 72 copied cells match `12 → §2` and `§4`: 12 routes × 5 columns, and 5 combinations × 4 columns. The complement, 25–45% under C5 and S1 and 60–80% under S0 with R1 and R11, matches `§4`. The confidence lines match `§5.2`. The conditioning, the "if pursued anyway" marks and the by-product mark match `### The frame`. The S0 / S1 budget and its split match `### One effort budget`. (a)–(d) are carried as fork 12's Assumptions, "not the maintainer's targets", so its MF2 does not resurface.
- **Forks 01–02.** 4,881 / 9,142 lines and one caller (01 §1); the adopt, build-later and out-of-scope rows (01 §5); Microsoft Agent Framework as the closest competitor (01 §7); 1 / 6 / 35 modules and about 300 lines (02).
- **Fork 03.** $1,430 cumulative, $150 a month, half of $333,000; nearly 40% from organisations (03 §3.1). Sidekiq: 140 × $500. PySimpleGUI's "handful of paid licenses" (03 §4.2). Neo4j's $597,000 (03 §2.3). "A small fraction of 1%", labelled as an Inference from an Unverified figure (03 §4.3).
- **Fork 04.** Entry points plus import-linter (04 §4.2). DMCA, trademark and invisible internal use (04 §2.2). "Ordinary, individual usage" (04 §4.6).
- **Fork 06.** B1–B6. Arize AX Pro at $50, LangSmith Plus at $39. The six ranked candidates and their weaknesses, and Onyx Business at $20 (06 §2.2, §6.3). n8n's €667 against OpenHands' $500 (06 §5.3). "A partial yes" (06 §5.1). The bridge as delivery vehicle (06 §6.2). The growth-feature list (06 §6.4).
- **Fork 07.** About 73%, 56% and 46%, with GitLab as the counter-case (07 §3.2). Healthchecks.io at $14,043 MRR; Plausible at $1M ARR, self-reported (07 §3.3). Art. 82(3) and (4). SOC 2 at $25,000–$50,000, Unverified (07 §4.3). Messages API products may bundle tokens; Claude Code products may not (07 §5). The dashboard's 10–15 + 3–5 days, 2–4 h a week, "about $100 a month flat" and the six-month / 30-day stop (07 §8).
- **Fork 08.** Valsorda's retainers and "four more major clients"; Speedshop at $3,000 a month and 41 businesses; NobleProg at £4,800 for 21 h; €103 an hour and the €103,000 ceiling. CRA Unverified and Lawyer. The month 3, 9 and 12–15 stops and "at any point" (08 §1.1, §3.1, §4.3, §5.1, §5.3).
- **Fork 09.** Conductor (Unverified), Mendral and DX at about $1B. 3.9× profit; "under three months"; `psycopg` LGPL-3.0-only (09 §1.2–§1.4, §3, §5).
- **Fork 10.** 68% and 39% (secondary); $2.5B, more than half of it enterprise. 1,300, about 270, 30% and 18% PRs. `obra/superpowers` at 329,422 stars. Vibe Kanban shut on 2026-04-10. Builder Methods at $299. OpenHands' 94,533 stars and about $24M (10 §2, §3, §5.2–§5.4, §7). The verdict quote.
- **Fork 11.** 12,794 / 2,218 clones. 300 at `39db386a` and 308 at the tip. *Thaler* certiorari denied on 2026-03-02. The release window. The licence fit by route. Walker: all three points hold (11 §1–§3, §4.3).

No number appears that no fork sourced. Nothing a review removed resurfaces: not "$200 a year", "10–20% for any payer", "the maintainer's suggested anchor", "not an agent builder" (resolved in §6) or "most direct precedents". The labels carry over, apart from Should Fix 4 and 5. The cells that were copied are exact, but the selection drops columns (Should Fix 1).

**(e) Method table.** The MF / SF / NtH counts match every file in `reviews/`. Fork 11's review has 5 NtH; its "Verified as stated" list is not findings. Every verdict is FAIL. The "Final state" column matches each `## Review response`: 01 (LlamaIndex nesting), 02 (in part), 03 (Nice 2 not applied), 04 (EUIPO), 07 (SF1 in part, SF8 as worded), 08 (verdict changed), 10 (plus R3.7) and 11 (SF14 in part). Round 2's 3 / 7 / 6 matches.

## Must Fix

1. **§9 puts engineering and document work ahead of the first decision and the cheap revenue tests, and no fork gives a reason for that order.**
   - **What the plan does.** Steps 1–4 are #425's split, a licence decision with metadata, correcting PTL and Port, and an acquirability habit. Step 5 is the budget decision and step 6 the revenue tests.
   - **It contradicts itself.** Line 263 says "Step 5 is the first decision", yet step 2 is headed **Decide**. §1.2 (line 98) quotes fork 12: "The first decision is whether to spend about 35 hours a month on reach" (`12` verdict).
   - **R3.6 and fork 12 point the other way.** R3.6 puts revenue first. Fork 12's tests need no code: an offer page, a team list, a workshop, sponsor tiers, a prepay mock (`12 → §3`). Fork 10's first stop reads "before building paid code: publish one concrete, priced offer" (`10 → §9`).
   - **The forks give no reason to put step 1 first.** They justify the adopt rows only as paying off "either way" (`01` verdict; `06 → §6.4`). That is a reason to do them, not to do them first.
   - **Step 2's reasoning loops back on the order.** "Step 6 cannot report by then" rests on a release date that no fork gives. The maintainer schedules that release (`11 → §1`, "Next release"). The plan's own order then puts it ahead of step 6.
   - **Promotion has no step.** S1 is 35 of its 60 hours, R3.7 asks what promotion would take, and fork 12 calls reach the first decision. Yet no step names promotion or gives it an exit criterion. It appears only inside the month 3 and month 6 stops.
   - **Change:**
     - Make the budget decision (targets, hours, S0 or S1) step 1.
     - Start step 6's tests in month 0, with a separate S1 promotion step: articles, a monthly run report, a Show HN, outreach to about 10 teams a month (`12 → ### One effort budget`). Exit criterion: the month 3 and month 6 checks.
     - Tie the licence decision to the release that first ships the Python packages, and say the maintainer sets its date. Either hold that release until the month 3 check, or record "Apache for now". Fork 11 says future versions can still change later, only at more cost (`11 → §2.1`, `§2.3`).
     - Run #425's split and the document corrections in parallel, as DevScene's own upkeep outside the route hours, citing `01` verdict and `06 → §6.4` as the reason. Alternatively, keep the order and give a fork-sourced reason for it.

2. **§9 states no total effort budget, though R3.6 makes "workload and time invested" part of the question.**
   - **What §9 says.** It says only "Hours are fork 12's" and never restates them. Fork 12's 25 / 60 h cover route work and promotion only.
   - **Unbudgeted steps.** Steps 1–4 have no hours. Step 4 is "a habit, no budget". Step 7's mock and step 8's builds are not placed in any budget.
   - **Fork 12 does place the builds.** R9's build "eats the first months of route time", and C2's tier "takes route hours only after a client commits" (`12 → ### The frame`, `§4`).
   - **No stop covers the engineering.** Fork 06 says the free packages "are most of the workload and earn nothing either way" (`06 → §6.4`; §8 line 253). Yet no budget or stop covers steps 1–3.
   - **The totals can be derived from fork numbers.**
     - S1 to its month 12 stop is 60 h × 12 = 720 h. S0 to fork 08's month 15 stop is 25 h × 15 = 375 h.
     - Fork 08's own cap is about 200 h over nine months (`08 → §5.3`).
     - The dashboard's 13–20 days plus 2–4 h a week come out of route hours (`07 → §8`; `12 → R9`).
     - #425's split is unsized beyond about 300 moved lines (`02` Counts). The adopt rows are not sized at all (`01 → §5`).
   - **Change:** add one budget line or table to §9. Give the monthly and cumulative hours to each stop under S0 and S1. Say that builds in steps 7–8 come out of the 25 route hours. Say that steps 1–3 sit outside the budget, with no fork sizing them, so the maintainer's step 5 hours must cover both.

3. **The no-promotion scenario S0 has no stop schedule, so the plan's fallback runs open-ended.**
   - **The gap.** Fork 12's S1 stop drops S1 to S0 at month 6 when reach fails, and §9 then ends with "Under S0 no fork sets a schedule … The maintainer sets one at step 5". The path where promotion fails therefore has no end, which R3.6 ("show where to stop") rules out.
   - **The sentence is also broken.** "fork 08's assumed outreach that S0 excludes" has no verb.
   - **A schedule can be derived from forks 08 and 12, so leaving it wholly to the maintainer is not right.** Fork 12 defines S0 as "fork 08 §5.3's 20–25 h budget with its outreach and writing removed" (`12 → ### One effort budget`).
     - **Outcome stops.** Fork 08's month 9 stop (no signed proposal) and month 12–15 stop (no second paying client or repeat retainer) are outcome stops, not reach stops (`08 → §5.3`). S0 spends at most fork 08's hours, so these apply as an upper bound.
     - **Month 3 reach check.** Fork 08's check (fewer than about ten qualified conversations: "change the channel once … or stop") can apply under S0 only as "move to S1 or stop", because S0 has no channel to change.
     - **Per-test stops.** Fork 12's per-test stops (workshop, retainer, team tier, connectors, dashboard; `12 → §3`) do not depend on the scenario, and neither does "at any point" (`08 → §5.3`).
     - **The clock.** Count from the start of route work. A drop from S1 at month 6 does not restart it.
   - **Change:**
     - Replace the S0 bullet with this derived schedule, labelled Inference: month 3 about ten conversations or move to S1 or stop; month 9 a signed proposal; month 12–15 a second paying client or a repeat retainer. Add the per-test stops.
     - Leave only the conversation count to the maintainer's network (`12` OQ3).
     - Fix the sentence.

## Should Fix

1. **The odds table drops threshold (b) and every S0 income cell, though step 5 asks the maintainer to choose S0 or S1.**
   - §1.1 shows 5 of fork 12's 16 columns. No (b) column is shown, and the only S0 column is 24 m (a).
   - The S0 / S1 choice rests on S0's (c) odds, which no cell gives. For 24 m (c), S0 against S1 runs: R1 2–7 against 14–26, R2 1–5 against 8–18, R3 ≤2 against 5–12 (`12 → §2`).
   - **Change:** add an "S0 24 m (c)" column. Add one line: "(b) sits between (a) and (c) in every row; see `12 → §2`". Alternatively, state the selection in the caption.
2. **§4.3's first "Against", "None of it exists (PTL → `### F5`)", runs against R3.1 and against fork 12's conditioning.**
   - R3.1 says to treat the team features as existing and working.
   - Fork 12 conditions R4 on the product being built (`12 → ### The frame`).
   - The build cost already has its own line in §4.3, so this counts it twice, and only for the paid route.
   - **Change:** drop the clause from "Against" and keep the cost in "Build cost".
3. **§1.2 lists moderate-confidence Inferences as "Settles".**
   - "Hosting anything that holds code or credentials is too heavy for one person" is fork 07's "Conclusion (Inference, moderate confidence)" (`07 → §7`), and fork 07's own wording is "not plausibly 'the one thing that earns'".
   - "Acquisition is a by-product" is moderate to high (`09` verdict).
   - **Change:** head the list "Strongly indicated", or add each fork's confidence.
4. **§7 drops a Narrowed status.** It says Port "the withdrawal, `## 1.` and `## 4.` hold". Fork 11 marks `## 4.` "**Narrowed** for a paid team tier, which fork 04 would route through API keys anyway", and §5 lists "Narrowed: … Port `## 2.` and `## 4.`" (`11 → §4.2`, `§5`). **Change:** move `## 4.` to Narrowed, with that reason.
5. **The licence sort is stated two ways.**
   - §4.3 says "Only EE or commercial licences charge internal team use (Inference, `04 → §2.1`)".
   - §4.5, citing the same section, adds BSL 1.1 and "PolyForm".
   - Fork 04's "can" list is BSL 1.1 with an individual grant, PolyForm Noncommercial, PolyForm Small Business above its threshold, EE and commercial. PolyForm Internal Use is on its "cannot" list, and ELv2 charges only key-gated code (`04 → §2.1`).
   - **Change:** in §4.3, say "of the forms that fit a module in this repository, only EE or commercial" (`11 → §3`). In §4.5, name PolyForm Noncommercial and Small Business, and add "ELv2 and FCL charge only key-gated features".
6. **§6's stop-rule row smooths over two cross-fork points.**
   - **Fork 10 is an outcome stop, not a month-3 match.** "10's window matches month 3" misreads it: fork 10 says stop paid-line work if no team starts a paid or committed pilot within about three months (`10 → §9`, stop 2). Fork 12 maps that stop to R4's test and fork 10's stop 3 to S1's adopter check (`12 → R4`, `### One effort budget`).
   - **Fork 06 sets a milestone that §9 drops.** Fork 06's own stop sets one: "the demand probe … or a fixed date after the first npm release carrying the flow host", after which the growth list is dropped (`06 → §6.4`).
   - **Fork 06 and fork 10 conflict over growth work, unresolved.** Fork 06 keeps all of GraphScene's adopt rows. Fork 10 stops "growth features for outside adopters" when no outside repository adopts (`10 → §9`, stop 3).
   - **Change:** restate the row this way. Add fork 06's milestone to §9's growth-feature stop. Add a row for the 06 / 10 conflict, resolved by Should Fix 7.
7. **Step 1 bundles work for DevScene's own runs with work only outside adopters need, and so escapes the growth-feature stop.**
   - Fork 01 gives the function-node executor as removing "the largest first-hour friction for a non-agent adopter" (`01 → §5`).
   - Extraction for adopter integration is a growth feature by fork 10 stop 3's test.
   - The SQLite store, the event callback, the Windows lock and Mermaid serve DevScene, TraceScene and Studio (`01` verdict).
   - **Change:** split step 1. Keep the DevScene-serving rows. Move the function-node executor and the publication of the extraction under §9's "until a team asks" stop.
8. **Sponsorship and no monetisation are each missing their strongest point.**
   - **Sponsorship (§4.6).** The framing names "visible forks are themselves promotion", and §4.6 never weighs it. Fork 03 has the evidence: unrenamed forks show "forked from", with the effect unmeasured, and renamed forks compete for attention (Inference, `03 → §3.3`).
   - **No monetisation (§4.8).** Its "For" omits the hours it frees: 25 h a month under S0 and 60 h under S1 (`12 → ### One effort budget`). Under R3.6 that is its main benefit, and §4.2's "Hours cap it" gets the matching treatment.
   - **Change:** add one clause to each.
9. **Length.** 6,160 words by `wc -w`, against the ~4,000–5,000 target. These cuts total about 1,300–1,600 words, which leaves about 4,600–4,850:
   - **Method section.** Merge the method table with the closing "Fork files and reviews" table: one table with links. Cut line 24's round 2 sentence to one clause. About 150 words.
   - **"Maintainer rulings" (199 words).** Replace with a pointer to `_brief.md` → `## Round 3 rulings` and the "Still standing" sentence. About 150.
   - **§1.1.** Cut the three frame bullets to one sentence, since the conditioning and budget are in fork 12. Delete the "Source" sentence's confidence clause, which §1.2 repeats. About 100.
   - **§1.2 "Settles".** Each bullet restates §2–§5; keep the "Does not settle" list and fork 12's reading. About 100.
   - **§4.** Remove the odds repeated from §1.1: R1's 40–60 / 14–26 in §4.2, R11's 45–65 in §4.6. Cut §4.1's survey and builder numbers to one sentence with the fork 10 quote. Drop §4.4's large-vendor percentages, which a solo route does not use. About 300.
   - **§5.** It overlaps §4.5 and §2. Keep "Cannot", "Can", "Window" and the AI-authorship Inference in about 120 words. About 180.
   - **§7.** It becomes step 3's worklist: point to `11 → §5` and keep only the changed statuses. About 150.
   - **§8.** Four of its seven risks repeat §4. Keep platform risk, effort without return, trademark and bias. About 70.
   - **§10.** Merge group 13 into the forks' own open questions, and cut the "who settles" trailers, which repeat §9. About 100.

## Nice to Have

1. In §1.1, R12's cells sit under "(a)" columns, but its threshold is "any sale" (`12 → §2`). Add a footnote.
2. §4.3 omits fork 11's note that PTL's own risk, "a free core doing all a team needs, weighs more under R3.6" (`11 → §4.1`). Add it as one clause in "Against".
3. §5 cites `09 → §4` for "weighs most on R4, R7 and R8". Fork 09 names "the relicensing and EE routes", so R8 is the synthesis's own extension. Label it Inference, or drop R8.
4. §4.4 gives R10 no build cost. Say "not costed; not attempted (`12 → R10`)" to match round 2's MF1.
5. Step 6 says "a pilot". Forks 08 and 12 say "one free pilot for a case study" (`08 → §5.3`; `12 → R1`). Keep "free"; it is what makes the test cheap.

**Checks 5–8.**
- **Completeness:** the omissions are SF6–SF8 and NtH2. No other option, precedent or code path that would change the answer is missing: the forks' route set R1–R13 and C1–C5 is carried in full.
- **Fit to the framing:**
  - Hosting and relicensing are weighed, not vetoed.
  - The suite is judged as built in §3, with SF2 the exception.
  - Revenue-first fails on order (MF1).
  - R3.7 is applied throughout, and 2 stars is never read as tested demand.
  - Job search and showcase appear only as reversed rulings.
  - The maintainer is never given a pronoun.
- **Verdict:** §1 follows from fork 12 and the forks, apart from MF1–MF3 in §9 and SF3.
- **Brief compliance:** the fixed opening is present, and `## 10. Open questions` is present. There is no `## Fork verdict`, which is defensible because §1 plays that role. Length is SF9.
