# Review — 05-readiness-and-plan.md
verdict: FAIL
Checks run 2026-12-18: 23 live pages requested, 22 opened (the EF application page returned 403; not cited in the file), 0 searches. About 30 repository citations checked against forks 01–04, `SIL`, `SIL-12`, the RagScene, team-feature, manager-edition and demand syntheses, this repository's code, and Studio at `7a4b15b`. Line numbers are the file's.

## Must Fix

1. **The default outcome is the route the file attacks (l.82–87, 175–178, 252).**
   - Evidence: §10 gives [figure moved out] for two Studio pilots by day 40, and [figure moved out] for any written pilot by day **89**. So on the file's own numbers Branch B, "neither A nor C", fires in roughly [figure moved out] of cases or more (Inference). The plan is in practice "70 hours of calls, then build RagScene".
   - Branch B is then the weakest choice on every test the file applies: no funded round for plain retrieval (fork 03), "weakest fit" (fork 01), "easy to copy", a local rival already shipping, "earns nothing while it runs", [figure moved out] for 1,000 stars. It also moves the hours away from setup work, which has the best income odds in §10.
   - Change: state how likely each branch is. Make the default after a "no" at day 40 *continue setup outreach* to `SIL-12`'s own checks (month 3: about 20 conversations; month 6: a signed proposal). Launch RagScene only on a positive reason, such as an outside request or a prospect who wants retrieval alone. If B stays the default, argue for it against that alternative.

2. **The day-40 gate can give a false no, and two rules contradict (l.175–176 against l.186, 252).**
   - §8 says fewer than 5 conversations from 40 teams is a channel failure, "do not read it as no demand". §7's gate and the verdict send the same result to Branch B by 12 February. Five to nine conversations have no rule at all.
   - Ten *qualified* conversations from 40 named teams is 25%, from a sender with no audience, reference or case study. No reply rate is given. `SIL-12` S1 plans about 20 conversations by month **3**, with about 10 teams contacted a month *plus* articles, a Show HN and community answers. Fork 03 records over 200 cold emails from a founder who already had an 8,000-star project (`03 → ### 2.6`).
   - A team would also have to reply, talk, try and sign within 30 days of first contact.
   - Change: separate reach from demand. Count contacts, replies, qualified conversations and offers made. Judge demand only after a stated minimum of qualified conversations (the file's own 20, or say why 10 is enough). Below it, the result is "not tested": change channel and extend. State the assumed reply rate and size the list from it. Say that 70 hours, 40 teams and 12 February are budget choices (step hours added up; YC's date is three days later), not evidence thresholds.

3. **The setup-client odds are carried over without their conditions, and the plan does not meet them (l.20, 85, 226–227, 252).**
   - `SIL-12 → ### One effort budget`: 40–60% assumes 60 hours a month for 24 months, of which **35 a month is promotion** (an article every two weeks, a monthly public report, a Show HN, talks, cold outreach), with paid delivery outside the total. 90 days of that is about 105 hours of reach and 75 of route work.
   - This plan gives 35 hours to conversations, 30 to "one article and outreach" and 75 to a build. Either build branch takes those hours, so the "lower half" note must cover Branch A too, not only B. From month 6 the plan may drop to 25 hours.
   - The 25-hour fallback (l.160) gives no odds. `SIL-12` S0 is **10–22%** at 24 months, and excludes cold outreach by definition, while steps 1–5 are cold outreach.
   - Change: give both scenarios wherever the figure appears, the verdict included; add the 12-month figure (25–45%); state hours and promotion beside it; lower the figure for the plan as scheduled, or restore the promotion hours.

4. **The RagScene slice rests on a superseded open question (l.98, 97, 101, 176).**
   - "Runtime choice still open there" is out of date: issue #206 records the maintainer's ruling of **2026-12-16** that the runtime is **Python**. It supersedes R3.6 and `### 5.1`.
   - The Python backend needs Postgres. A stranger would need Docker or `pgembed`. Issue #205, the `pgembed` probe, is still open, and the plan never mentions it. The rival cited in l.98 needs no "API key, Docker, Python, or external database" (`docs/rag-extraction-research/02-distribution-shapes.md`). So "try it in one sitting" and "under 15 minutes, without help" are unproven for the chosen runtime.
   - The file estimates 75–150 hours and caps at 75, the bottom of its own range. Its stop rule then keeps retrieval inside DevScene: the likely result is 75 hours spent and nothing launched.
   - Work not listed: a nullable vector column, a store opened without a dimension, lazy model loading (`README.md → ### 5.3`), replacement of the config gate and harness imports, packaging, and R3.8's private-then-public route.
   - Change: cite #206 and #205; make the probe a precondition; list the work with hours per item; then either set the cap inside the estimate or cut the slice until it fits. If a TypeScript/PGlite or other throwaway slice is meant, name the ruling it breaks.

5. **The demo does not show what Branch A tests (l.62, 166–167, 175).**
   - Gate A needs two teams to "name the team view as a reason". Studio has a board, run detail and log tail for **one** repository (`src/renderer/routes.tsx`); no team, multi-repository, analytics or audit screen exists in `src/`. Step 3 budgets only a recording of today's screens.
   - Change: add a team-view mock to step 3, with hours. `SIL → ## 9.` step 5 already describes one, built from the 96 run records with a prepay link. Otherwise drop the claim that the gate tests Studio's team features.

6. **Personal and negotiating detail in a file for a public repository (l.10, 116–124, 164, 166, 175, 195).**
   - l.10 states planning assumptions about the maintainer. They cannot be withdrawn once pushed. (Detail removed before commit.)
   - The plan also asks for an income target, 40 named teams and written branch choices without saying where they go.
   - Change: delete the assumptions from l.10. Say that targets, team names, call notes and funder replies stay out of the repository. Ask the maintainer whether §5's pitches and §10's equity odds should be public, since they will be read beside any application.

## Should Fix

1. **Extraction-hold rule: the reason given does not hold (l.180).** The rule is correctly found (`SIL → ## 9.`: growth work, "publishing the extraction" and "RagScene beyond today's retrieval" included, "waits until a team asks"). "This fork asks what could be funded" does not justify breaking it: the brief puts revenue first, §1 point 6 says funding may not be worth pursuing, and forks 01 and 03 find plain retrieval hard to fund. Not justified as written. Keep the rule, or state a purpose that stands, such as a learning experiment with a fixed cost, and ask the maintainer to approve the exception.
2. **The offer sells DevScene setup, and F1 is not mentioned (l.85, 166).** F1 says DevScene is the proof, not the thing sold. Services are not the funded product, so this can be defended, but the file must say so. Also note the broader integration offer at the same odds (`docs/ai-demand-research/README.md → ### 8.1`, P3), which needs no buyer to adopt DevScene.
3. **The free case-study pilot was dropped.** `SIL-12 → ### R1` and `SIL → ## 9.` step 3 test with an offer page, a team list and **one free pilot for a case study**. The plan offers only paid pilots, while l.45 lists "no case study" as the gap. Add it, or say why not.
4. **Spiral and Sentient first (l.128–133, 143–144, 165).** The possible conflict with a paid Studio is stated, with ask and disclose. Missing:
   - **Which project the question names.** Fork 04 ranks GraphScene now and TraceScene later, and calls RagScene "weak" at Spiral. The plan launches RagScene and extracts GraphScene only if a funder says yes. Say the email is about GraphScene, and what a yes triggers.
   - **Time.** A 12-month self-directed grant project competes with paid pilots and Studio. Say which wins.
   - **Fork 04's handicap:** the tie to Claude Code, a closed model's tool, at a funder of open AI.
   - A disclosed plan to sell may be refused. That costs only an email, so asking first is reasonable; say so.
5. **Solo Founders Program left out without a reason.** Its [page](https://solofounders.com/program) reads "Apply by Feb. 2027": solo founders only, $100,000; fork 03 gives 2.5%, the smallest share in its table. It falls inside the 90 days and beside YC. It needs San Francisco and gives no visa sponsorship. Add a row with a decision. Also give Emergent Ventures (open, cash, in fork 04's "now" list) a row.
6. **Solo-founder precedent is overstated (l.41, 75, 239).** "The two funded solo founders with no earlier company" omits Supermemory from fork 03: one founder, about 11,000 stars and 50,000 users, through SFP. Modiqo has one *named* founder and no figures. Fork 03 also says Herdr's star count when it applied is unknown, so l.41 reads a later figure back. Reword, and add both to the disagreement table.
7. **Wrong comparison with fork 12 (l.219, 229).** The plan is C2, services then a team tier on request, and `SIL-12 → ## 4.` already gives that tier **5–12%** at 24 months, the same figure. The file compares with R4 alone (6–15%) and explains a gap that does not exist. Cite C2. Note that R4 assumes the product is built.
8. **Equity odds do not show their arithmetic (l.221–222).** Two paying teams cannot be likelier than one (5–12%); times [figure moved out] that gives at most about [figure moved out]. Reaching the top needs a library route with no stated odds. Show the sum or lower the top.
9. **Branch A's 75 hours look too small (l.57, 175).** Two teams must first install DevScene, then use Studio in three separate weeks, all by day 85. Studio's live data needs its unfinished Day 2 work and a harness `devscene runs … --json` contract, which Studio's estimate excludes and which does not exist in `cli/src`. "About 32.5 owner-days in all" is v1 only: range 23–42, about 36 with the spike (`10-recommendation.md → ### 7`). Give the basis for "250–400 more".
10. **The disagreement table is incomplete.** Correct as far as it goes; the Paradev reading was confirmed (the licence file reads MIT). Add:
    - GraphScene: fork 04's first choice for a grant now; fork 03 "poor" alone.
    - TraceScene: fork 01 "clearest buyer need"; fork 03 not investable; fork 04 best topic for Spiral.
    - Order: fork 04 "extraction comes before most applications"; this file waits.
    - Studio's distance: fork 03 "medium"; corrected at l.34 but not listed.

## Nice to Have

1. l.31: "See a demo" is true only of the browser development build. The desktop build contains no fixtures and shows no run. Say so.
2. l.85 "best single route": sponsorship is higher for a first payer (45–65%). R1 leads on amount.
3. l.149: YC is due three days after the gate and the form takes 8–15 hours. Draft it earlier or drop the condition.
4. Days 41–85 carry 105 hours, about 70 a month, above the 60 budget.
5. l.154: the Codex open source fund is for projects that use Codex CLI. Keep only Codex for Open Source, or state the gap.
6. l.248: fork 04 §8 partly answers this: NLnet allows reference to LLM-assisted planning if disclosed, but the policy bars "LLM generation of ideas" in the proposal.

**On the customer route:** it is attacked harder than adoption (six points against four) and fairly. What is not attacked is the pair actually recommended: a cold-sold setup pilot, and Branch B as the fallback.

**Would I change the recommendation?** Yes, in one place. Keep customers first, no team-feature build and no automation nodes. Replace "if no commitment by 12 February, launch RagScene" with "extend setup outreach to the month 3 and month 6 checks; launch a library only on a request or another stated reason".

Verified as stated: YC 15 February 2027, 8pm PT, answer by 5 March; NLnet 3 January 12:00 CET, odd-month deadlines, budget "expected" to run out in the first half of 2027, generative AI barred in proposals; Spiral $100K, 12 months, "non-commercial", by email, no deadline; Sentient two tracks, rolling, no equity on grants; Catalyst 31 December 2026, no companies; Emergent Ventures refuses AI-written applications; O'Shaughnessy's venture redirect; Credo's cheque size; the credit forms live, thresholds unmet. GraphScene 0.1.0, 5,306 and 10,822 lines, two dependencies, no example folder; retrieval 2,064 and 2,670 lines; TraceScene without code; Studio's preload stubs, fixture-only data and browser mode; team features research only. Day 40 = Friday 12 February and day 89 = 2 April; step hours total 178. Tolgee, Vibe Kanban, TensorZero and SuperPlane match the forks; R1, R4 and R11 cells are copied correctly.
