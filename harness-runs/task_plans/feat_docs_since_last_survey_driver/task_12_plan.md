### Task 12 — Correct when the driver leaves the docs entry open in the flow document

**Goal:** Make `plugin/docs/AUTONOMOUS_FLOW.md` state the two cases in which the driver still hands the docs entry to the engine session, and what it does after another run's survey.

**Depends on:** Task 6. The behaviour to describe:

- After another run's section, the survey covers what changed since the last survey, or the whole branch when that survey's commit is not in the branch's history. Targets left open earlier join this run's section in the same commit.
- `Dd` stays open in two cases only: the committed list cannot be read, or the docs phase was found off.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] In the row *"Routing of the planning loop: next node, counter, cap, escalation payload"*, replace *"in three cases only: the committed list's section for this run does not parse, the list holds another run's section that this run's section does not come before, or the docs phase was found off"* with the two cases.
- [ ] In the same row, where the survey is described (*"the survey, one headless `docs-writer` session, or none when only paths that need no survey changed, and its target list committed"*), add in one clause the range after an earlier survey and the targets taken over.

**Verification:**

- `git grep -nE "in three cases only|does not come before" -- plugin/docs` prints nothing.
- No file under `plugin/instructions/` or `plugin/agents/` is changed.
