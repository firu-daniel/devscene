### Task 14 — Remove the summary command's put-back

**Goal:** `devscene-run-summary` has the three verbs the flow host calls, `write`, `write-round` and `write-docs`. `put-back`, which only the session of a typed round called, is gone with everything that served it.

**Depends on:** Task 4: the flow host finishes a typed round and puts a refused summary back itself (`devscene_flow_host/host/put_back.py`). The one instruction that calls the verb goes in Task 19, and the shell script's text in Task 15.

### Targets

- `devscene-run-report/src/devscene_run_report/render/put_back.py` (deleted)
- `devscene-run-report/src/devscene_run_report/commands/run_summary.py`
- `devscene-run-report/src/devscene_run_report/render/run_summary.py`, `devscene-run-report/src/devscene_run_report/records/review_round_phases.py`
- `devscene-run-report/README.md`
- `devscene-run-report/tests/test_put_back.py` (deleted), `devscene-run-report/tests/test_review_round_command.py`, `devscene-run-report/tests/test_run_summary_command.py`, `devscene-run-report/tests/test_docs_catalog_command.py`

**Work:**

- [ ] Remove the verb, its usage form, its output lines and its module. `put-back <branch>` is then a usage refusal like any unknown verb, exit `1`.
- [ ] Remove a helper the module alone used, in this package only. A name of `devscene_flow_host.records` stays.
- [ ] The docstrings that say the session of a round typed in a terminal writes or commits the summary say that the flow host does, on every route. `review_round_phases.py` names `devscene-flow-host`'s `host/clarification_digest.py` as the writer of a digest's keys instead of an instruction file.
- [ ] The README: the three verbs, their exits, and the flow host as the caller.
- [ ] Tests: the literal usage line, the refusal of `put-back`, and no case left for the removed behaviour.

**Verification:**

- `git grep -nE "put.back|clarification_digest_instructions" -- devscene-run-report`: the only hits are the refusal's case.
- The edited suites pass, and `lint` and `typecheck` of the package find no unused import or function.
