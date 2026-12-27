### Task 22 — Update the maintainer notes on the instruction files

**Goal:** `docs/instruction-files.md` tells a maintainer who runs a round's documentation phase, where its rules live now, and what a change to one of them reaches.

**Depends on:** Tasks 1, 2, 15 to 17, 19 and 20 for what moved:

- The flow host's modules own the target list's format (`host/docs_target_list.py`), the paths that need no survey (`host/docs_survey.py`), the survey's commands (`records/survey_range.py`) and what a takeover writes (`host/docs_target_edits.py`), all under `devscene-flow-host/src/devscene_flow_host/`. `test_docs_survey_agreement.py` is gone.
- `docs_phase_instructions.md` holds the five dispatch blocks alone. It uses no binding. It no longer names `agent_return_contract.md`, and its entry in that module's list has to go here: Task 23 then removes the allowance in `cli/test/agent-return-schemas.test.mjs` that let the entry stay until now.
- `commit_calls.md` is gone, and so is `Override H`.
- In a typed round the flow host keeps the ledger for the gates and `R5d`, and the fixes fork from `R5s` to `R5`. Before `R5d` is resolved it puts back only what `runs_docs_changes` in `host/docs_phase_changes.py` names.

### Targets

- `docs/instruction-files.md`

**Work:**

- [ ] `## 1. Who cites each shared module`: the section on `commit_calls.md` goes. The list of `agent_return_contract.md` and every other list lose `docs_phase_instructions.md` where that file no longer points to the module, and lose or gain what else the plugin tasks changed. Re-derive each touched list by grep.
- [ ] `### Files that declare bindings`: the entry of `docs_phase_instructions.md` goes, since it uses no binding.
- [ ] `## 4. The ledger and the pause protocol`: the opening paragraph and the `graph-hash` bullet on who keeps which entries.
- [ ] `### The docs target list`: the owners above, what a change to each reaches, that the asking before a change of the user's covers a round too, and the clean-up at the end of a round's phase.
- [ ] `## 7. The user-review families` → `### The fixes loop` and `## 9. The improvement observations`: the documentation phase is the flow host's on both routes, with the modules a change reaches, `host/review_docs_run.py` and `host/engine_run.py` among them; which overrides exist here alone; and which parts the `observations` call hands over.

**Verification:**

- `git grep -nE "commit_calls|Override H|docs_survey_agreement|from .R5d. to" -- docs/instruction-files.md`: no hit.
- For each list this task touches, the grep that re-derives it over `plugin/` gives the files listed.
- Every module, test, heading and function named exists.
