# Skeptic Review: feat_terminal_review_round_end_on_graphs

## Context

**Branch:** `feat_terminal_review_round_end_on_graphs`. **Date:** 2026-12-28. **Reviewed:** the branch diff against `origin/dev`, adversarially: the flow host's source, the plugin's flow files, the shipped scripts and state-directory texts, the reporting package's source, and the changes to `docs/cli.md`, `docs/flow-graph-walker.md`, `docs/watcher.md` and `docs/remote-execution.md`. Of the changed tests only the suites the findings touch and the reporting package's three command suites were read, and `docs/instruction-files.md` was only searched. 50 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (five findings) and architecture review (three findings). `phases.parity` is `false`, so there is no parity review and the parity check was skipped. The planning rounds left no incidental findings, and no task file records an assumption.

One behaviour defect was found, and a probe reproduced it: an answered held push at the start of a new round sends the run back to the round that already ended. The other two findings are texts the branch left out of date. The new functions are all reached from the typed route, and no live citation of the removed digest module, overrides or completion-check section was found in the paths searched. No test suite was run for this review.

**`cli` layer, clean:** the `run-summary.sh` row of `OUTER_LOOP_SCRIPTS` keeps its mode and `agentInvocable: true`, its new comment agrees with the settings profile and `cli/templates/scripts/README.md` that only the flow host runs the script, and a search of `cli/src`, `cli/templates` and `cli/test` found nothing that still offers the summary's removed `put-back` verb.

**`devscene-run-report` layer, clean:** `USAGE`, `_VERBS` and the README's command line name the same three verbs, no file in the package still imports the removed `render/put_back.py`, and `test_a_verb_the_command_lacks_is_refused_with_the_usage_line` covers the refusal of `put-back`.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 3** — Drop the removed `put-back` verb from a test-support docstring _(layer: devscene-flow-host)_
2. [x] **Finding 2** — Name all four closing files in the README's record entry _(layer: devscene-flow-host)_
3. [ ] **Finding 1** — Start the new round after a held push answered at its start _(layer: devscene-flow-host)_

---

## Must Fix

### 1. An answered held push at the start of a new round sends the run back to the round that already ended
→ [finding_1.md](feat_terminal_review_round_end_on_graphs_skeptic_review/finding_1.md)

---

## Should Fix

### 2. The README still says a typed round's closing-files record covers two files
→ [finding_2.md](feat_terminal_review_round_end_on_graphs_skeptic_review/finding_2.md)

### 3. A test-support docstring still lists `put-back` as a verb of `run-summary.sh`
→ [finding_3.md](feat_terminal_review_round_end_on_graphs_skeptic_review/finding_3.md)
