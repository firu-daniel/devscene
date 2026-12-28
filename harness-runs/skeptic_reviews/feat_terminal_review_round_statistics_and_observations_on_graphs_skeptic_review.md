# Skeptic Review: feat_terminal_review_round_statistics_and_observations_on_graphs

## Context

Branch `feat_terminal_review_round_statistics_and_observations_on_graphs`, reviewed 2026-12-28 as the diff `origin/dev...HEAD`: 68 files across `devscene-flow-host`, `devscene-run-report`, `cli`, `plugin` and `general`. 47 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (3 findings) and architecture review (2 findings), all ticked; the parity phase is off. Read: the diffs of the flow host's source, of the plugin's commands and instructions, of `scripts/flow-walker.sh`, of `devscene-run-report/src/devscene_run_report/records/review_round_phases.py`, and of `docs/cli.md`, `docs/watcher.md` and `docs/flow-graph-walker.md`. Not reviewed: the test suites, and the diffs of `devscene-flow-host/README.md`, `docs/instruction-files.md`, `plugin/docs/` and the READMEs under `cli/templates/`, beyond their opening lines. No suite and no probe was run. By reading, the two typed rows are reached from the engine's table, the removed verb has no caller left, and the fixes of code review findings 1 and 2 are in the code as those findings ask. The change to `review_round_phases.py` is to its docstring alone, which now names `host/observations.py` as the one writer of an observation's lines. That is correct, since the session writes only a notes file the flow host takes over, and it keeps the rule of `.claude/context/devscene-run-report.md` that *"A reader's docstring names, for each line form it reads, the agent or instruction document that writes it"*. One net-new finding, a Should Fix: `docs/cli.md` promises that the session looks for STOP, PAUSE and the kill switch throughout the interactive tests and after the observations. After the observations it looks at most once, for STOP and the kill switch, when it first takes over from the flow host there; this branch moved away the last agent whose start made a further check. The incidental lead of the planning rounds, on where the open step's ledger header is decided, is settled: `host/terminal_observations.py` decides it and `commands/terminal_run.py` passes it on.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Say when the session looks for STOP, PAUSE and the kill switch _(layer: general)_

## Should Fix

### 1. Say when the session looks for STOP, PAUSE and the kill switch

→ [finding_1.md](feat_terminal_review_round_statistics_and_observations_on_graphs_skeptic_review/finding_1.md)
