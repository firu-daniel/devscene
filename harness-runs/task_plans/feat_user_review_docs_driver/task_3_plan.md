### Task 3 — Keep the docs row's park answers from every agent and describe the row in the flow document

**Goal:** Add the new flow's name where an engine session is told which driver parks it must never hand to an agent, and correct the flow document on who runs a round's docs phase.

Background: every park the run driver raises opens `Raised by: <flow> <node>`. The new flow is `user_review_docs_survey`, the graph Task 1 ships. Its parks ask about a failed call or a refused tick, so their answers are never an agent's input. The engine session's own docs phase does not change, so `plugin/instructions/docs_phase_instructions.md` and **Override H** of the fixes fork stay as they are.

### Targets

- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`
- `plugin/instructions/user_review_fixes_instructions_autonomous.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] `user_review_fix_plan_writing_instructions_autonomous.md`, the bullet **Never append a pair of any other `user_review_fix_planning` origin …**: add `user_review_docs_survey` to its list of origins, between `user_review_run_gates` and `user_review_branch_statistics`.
- [ ] `user_review_fixes_instructions_autonomous.md` → **On resume**, the sentence *"Never append a pair whose question opens …"*: add `` `Raised by: user_review_docs_survey` `` at the same place in its list.
- [ ] `AUTONOMOUS_FLOW.md`, the **Unattended hands-on-review entry point** row: after the Run gates graph and before the statistics graph, the driver walks `flows/user_review_docs_survey.graph.json`, which, with `phases.docs` on, surveys what changed since the branch's last docs survey, has each listed document written, reviewed and committed, and ticks `R5d`, a failure being logged and never parking the round. The statistics clause no longer waits on *"the docs entry `R5d` is resolved"* as something another party does. The closing sentence on where an engine session starts names `R4` while it is open, `RG` on `in-session`, and `R5d` only when the driver left it open: the committed target list cannot be read, or the docs phase was found off.
- [ ] Same file, **6. The closing phase (Phase D).**: the driver runs the whole docs phase on the script-driven path of **both** engines and ticks `Dd` or `R5d`. The cases in which the engine session runs it instead are two, not *"three"*, the two above.

**Verification:**

- `grep -rn "user_review_branch_statistics" plugin/instructions` shows `user_review_docs_survey` in every list of origins that holds it.
- No sentence of `AUTONOMOUS_FLOW.md` still says that a round's docs phase waits for an engine session, or that there are three cases.
- `git diff` shows no change to `docs_phase_instructions.md` or to Override H.
