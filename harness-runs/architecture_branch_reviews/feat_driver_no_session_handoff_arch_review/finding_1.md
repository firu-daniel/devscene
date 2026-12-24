### 1. Give the `switched_off` origin test one owner

**Site:** `devscene-flow-host/src/devscene_flow_host/host/docs_survey_run.py` → `raised_at_switched_off`, and `devscene-flow-host/src/devscene_flow_host/host/docs_phase_off.py` → `DocsPhaseOff.__init__`, `self._origin = f"{flow} {SWITCHED_OFF_NODE}{RAISED_BY_SUFFIX}"`, with `DocsPhaseOff._answers`.

**Grade:** Should Fix. Both copies agree today, so nothing fails.

**Problem.** This branch writes the same test twice: whether an answered pair was raised at the docs graph's `switched_off` node. `DocsPhaseOff._answers` uses its own spelling to choose the answers it acts on. `raised_at_switched_off` spells it again, and `run_docs_row` uses it to choose which pairs are not consumed, as `engine_run._held` does to choose which are held. The three must select the same pairs: if one copy changes alone, an answer can be archived before it is used, or held after it was. The owner is `host/docs_phase_off.py`, which defines `SWITCHED_OFF_NODE` and states the rule for what an answer is.

**Rule:** `.claude/context/conventions.md` → `### Where a new responsibility goes`: *"A responsibility that already has a home does not get a second one"* and *"Before adding a copy of anything, grep for it, and import the owner instead"*.

**Fix.**

- [ ] Move `raised_at_switched_off(pair: AnsweredPair, flow: str) -> bool` unchanged from `host/docs_survey_run.py` to `host/docs_phase_off.py`, importing `AnsweredPair` from `devscene_flow_host.records.clarifications`.
- [ ] In `DocsPhaseOff`, replace `self._origin` with `self._flow = flow`, and have `_answers` return `{pair.index for pair in pairs if raised_at_switched_off(pair, self._flow)}`.
- [ ] In `host/docs_survey_run.py`, import `raised_at_switched_off` from `host/docs_phase_off.py` and drop the `SWITCHED_OFF_NODE`, `RAISED_BY_SUFFIX` and `AnsweredPair` imports the module's code no longer uses.
- [ ] In `host/engine_run.py`, import it from `host/docs_phase_off.py`, keeping `run_docs_survey_row` from `host/docs_survey_run.py`, and change the module docstring's citation "`host/docs_survey_run.py` → `raised_at_switched_off`" to `host/docs_phase_off.py`.
- [ ] Name the function in the first bullet of `host/docs_phase_off.py`'s *"The rule:"*, as the one test of an answer's origin.

**Verification:** no behaviour changes, so no test's expected value changes; the configured typecheck passes.
