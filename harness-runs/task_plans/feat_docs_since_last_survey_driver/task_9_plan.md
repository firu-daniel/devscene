### Task 9 — Document the docs row's new cases in the flow host's README

**Goal:** Make `devscene-flow-host/README.md` say what the docs row does with a list that holds another run's section, and the cases in which it still leaves `Dd` open.

**Depends on:** Task 6. The behaviour to describe:

- With another run's section in the committed list and none of this run's, the driver surveys what changed since the last section's surveyed commit, or the whole branch when that commit is not in the branch's history. It adds this run's section after the others and moves every target left open into it, in one commit; the earlier entry becomes `[-]` with the cause `moved to <run>`.
- With this run's section after another's, it continues at the first open target.
- A target taken over, and a document its review reported as missed, are written and reviewed over the whole branch; every other one over what changed since the earlier survey.
- `Dd` stays open in two cases only: the committed list cannot be read, which means this run's section or one before it does not parse, and the docs phase is found off.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] In the `host` module list, correct the sentence *"It hands off with `Dd` open when the committed list's section for this run does not parse, when the list holds only another run's section or has one before this run's, and when the docs phase is found off."* to the two cases, and add what the row does after another run's section.
- [ ] In the same list, extend the entries of `host/docs_target_edits.py` (moving open targets into a run's section, and telling which were taken over) and `host/docs_next_target.py` (each document's range).
- [ ] In **The phase table.**, correct *"for a list whose section for this run does not parse, that holds only another run's section or has one before this run's, or for a docs phase found off"* to the two cases.
- [ ] Where the README describes `records/survey_range.py` or `records/docs_targets.py`, add the since-last-survey range and `earlier_sections`; where it does not, add nothing.

**Verification:**

- `git grep -nE "only another run's section|has one before this run's" -- devscene-flow-host/README.md` prints nothing.
- Each statement added is checked against `devscene-flow-host/src/devscene_flow_host/host/docs_survey_step.py` and `host/docs_next_target.py` as they stand on the branch.
