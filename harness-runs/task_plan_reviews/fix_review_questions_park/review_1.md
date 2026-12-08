# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_3_plan.md` — a skeptic `PASS` that carries questions still flips `C2g`, `C2m` and `C2f` before the park, so a headless resume skips Phase C2 and the answer never reaches the skeptic**
   Task 3 edits `## Override G` only for the commit arm. Its `C2g` bullet work is "the same, with C2.3": the entry flips after C2.3's commit, and the commit made before a park flips nothing. Its sentence for the "recorded outcome" paragraph covers only "An index committed before a review-question park". On a `PASS` that carries questions, C2.1 writes no index and makes no commit, so neither change applies. The fork text Task 3 leaves in place still fires on that return. `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override G`, the `C2g` bullet: *"`C2g` — after the Phase C2 `skeptic-reviewer` index is committed, **or** when the reviewer returned an `outcome` of `PASS` with no net-new findings and wrote no file … `C2m` — … **or** immediately when `C2.1` returned PASS"*. **Zero-finding rounds**: *"flip the `*f` entry (`A1.5f` / `A2f` / `C2f`) **immediately**"*. The recorded-outcome paragraph also counts *"a clean pass with no file written (an `outcome` of `PASS` from … `skeptic-reviewer`)"* as a recorded outcome.
   On a headless run, all three entries are therefore `[x]` when the park ends the session. `autonomous_pause_and_ledger.md` §1.7 then resumes at the first `[ ]` entry, which is `E` or later. C2.1 is never re-entered, so Task 2's **A resumed session.** never runs its pending-answer test. The task prompt's Leads name this case: *"The skeptic's PASS with questions … the `C2g` / `C2m` flip rules must still hold."* Task 2 routes it in the core (*"`PASS` with questions writes no commit, then `<ask>`, then the re-dispatch"*), but no task makes the fork's ledger wait for it.
   **Raised against:** "**`C2g` bullet:** the same, with C2.3." and "An index committed before a review-question park is not that outcome: its entry stays `[ ]`, and resume re-enters the phase."
   **Must hold:** Task 3's `## Override G` work keeps `C2g`, `C2m` and `C2f` at `[ ]` when C2.1 (or a re-entry) returns `PASS` with a non-empty `skeptic-reviewer.questions`. A clean-pass flip fires only on a `PASS` that carries no questions, which includes the return of the answer re-dispatch. The `Bg` / `C2g` index-commit rule Task 3 already writes stays as it is.
   **Class:** Wrong build
   **Failure:** If the Task 3 implementer applies the `C2g` bullet and the recorded-outcome sentence as written, then on a headless run where C2.1 returns `PASS` with questions, the orchestrator flips `C2g`, `C2m` and `C2f` before the park ends the session. The resumed session's §1.7 jumps past Phase C2, so the skeptic is never re-dispatched with the user's answer, and the run reaches Phase E with the answered question dropped.
   **Fix:** In `task_3_plan.md`, extend the `## Override G` work bullet:
   - **`C2g` bullet:** its clean-`PASS` arm holds only when `skeptic-reviewer.questions` is absent or empty. A `PASS` that carries questions flips nothing until the answer re-dispatch returns, and that return is then read as C2.1's, as the core states.
   - **`C2m`:** add the same qualifier to "immediately when `C2.1` returned PASS".
   - **Recorded-outcome sentence:** the added sentence also covers a skeptic `PASS` that carries questions ("…nor is a skeptic `PASS` carrying questions: its entries stay `[ ]`…").
   - **Zero-finding rounds paragraph:** carry the same exclusion for `C2f`.
   - **Verification:** add a hand walk on the text. C2.1 returns `PASS` with questions, then the headless park, then the resume. §1.7 must land on `C2g`.

## Should Fix
1. **Story index `## Scope register`: derivation entry 5 reaches two lessons-ledger rules that have no row (disposition (i)). Repeated from round 0; still unresolved.** Re-walking entry 5's decision rule over `harness-runs/lessons.md` reaches two rules with no row:
   - *"A failed deterministic step (a commit, a ledger flip) parks so that answering it re-runs that step alone, with the park raised by that step and never fed to an agent as a ruling …"* states how a park's answer is delivered, and it bears on Task 2's commit before the park.
   - *"A resume decision checks the saved walk for a parked step before it reads the ledger as "all done" …"* concerns a park honoured on resume.

   Add a `no-change` row for each, with the reason it is honoured.
2. **Story index `## Scope register`: no entry reaches the `PASS`-arm ledger sites that Must Fix 1 changes (disposition (ii)).** None of entries 1–5 reaches three sites:
   - `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override G`, the **Zero-finding rounds** paragraph (*"flip the `*f` entry … **immediately**"*).
   - `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3`, the template lines `C2g.    Skeptic review resolved (index committed — or PASS with no net-new findings, no file written)`, `C2m.` (*"or not owed (C2.1 returned PASS …)"*) and `C2f.`.
   - The `*g` definition sentence already in row 28 (*"or the reviewer passed clean and wrote none"*). Its Task 5 change mentions only the committed review.

   Use this corrected, strictly wider entry 3:
   ```
   git grep -nE 'One halt sits outside|without consulting the (ask-vs-assume )?policy|Branch review generated|a review is committed|index is committed|index committed|passed clean|PASS with no net-new findings|C2\.1 returned PASS|Zero-finding rounds' -- plugin
   ```
   Give each new site a row: `change` owned by Task 3 for the fork paragraph, and `change` or `no-change` with a reason for the template lines. Task 5's §1.3 sentence should name the questions-carrying `PASS` beside the committed review.
3. **`task_2_plan.md` names the wrong test case.** Its last work bullet still says "Task 6 updates `cli/test/run-gates-park-answer.test.mjs` case (b) to pin this exact line". After round 1, Task 6 correctly names case (f). Correct the label so the two files agree.
4. **Story index `## Context` spells cross-task wire literals** (repeated from round 0). The "design follows the existing Phase G answered park" list names the `Park answer:` clause, `<park_answer_lookup>`, `Park answer consumed:` and the `live answer` line. These are contracts between tasks, which step 7 (a) places in the owning per-task files, and those files already restate them. Context is 394 words, within the cap. Trim the list to the design idea.

## Nice to Have
1. `task_2_plan.md`: the answer re-dispatch heartbeats `[B · review-plan · answers] → …` and `[C2 · skeptic-review · answers] → …` drop the `iter <i>` field that the core's existing heartbeats carry, for example `[C2 · skeptic-review · iter 0]`.
2. `task_3_plan.md`: `## Override G` → **Resume-from-ledger.** still names a clarification-resume as "the `<escalate>` park / planner Override 2(a)". A review-question resume now comes through `<ask>` and the core's **A resumed session.**
