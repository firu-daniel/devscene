### 3. `_CAUSE_FIELDS` is a second copy of the survey dispatch's table

**Site:**
- `devscene-flow-host/src/devscene_flow_host/host/docs_documents_dispatch.py` → `_CAUSE_FIELDS: Final = {PHASE_DISABLED_OUTCOME: "reason", BLOCKER_OUTCOME: "blocker"}`
- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_dispatch.py` → the same line

**Problem.** `.claude/context/conventions.md` → `### Where a new responsibility goes` states: "Before adding a copy of anything, grep for it, and import the owner instead." The table says which return field carries the cause of a `phase_disabled` or `blocker` answer. The new module imports both of its keys, `PHASE_DISABLED_OUTCOME` and `BLOCKER_OUTCOME`, from `host/docs_survey_dispatch.py`, then repeats the table built from them. A renamed return field would have to be changed in both places. Both copies are equal today, hence Should Fix.

**Fix.**

1. In `host/docs_survey_dispatch.py`, rename `_CAUSE_FIELDS` to `CAUSE_FIELDS` and update its uses in that module.
2. In `host/docs_documents_dispatch.py`, delete `_CAUSE_FIELDS`, add `CAUSE_FIELDS` to the existing import from `host/docs_survey_dispatch.py`, and use it in `run` and `_answered`. Drop `PHASE_DISABLED_OUTCOME` and `BLOCKER_OUTCOME` from that import, since the table was their only use there.

**Verification:** the type check is clean. Behaviour does not change, so no test changes.
