# Skeptic Review: feat_terminal_task_docs_phase_on_graphs

## Context

**Branch:** `feat_terminal_task_docs_phase_on_graphs`
**Date:** 2026-12-26
**Reviewed:** the whole branch diff against `origin/dev`, 40 files, read adversarially: the flow host's typed docs row with its guard, its state between two calls and its screening, together with the modules it stands on; the plugin's instructions; the shipped texts; and the maintainer documentation. The new suites were read by their headers, case names and shared helpers, not line by line. 38 run-artifact files excluded from the reviewed diff.

De-duplicated against the code review (two findings, both fixed) and the architecture review (no finding). Parity is off. The conventions documents of the three layers this branch does not touch (`docs-retrieval`, `graphscene`, `devscene-run-report`) were only searched for statements about this phase, and hold none.

Two touched layers have no finding:

- **`cli`**, against `.claude/context/cli.md`: clean. The four changed files are all under `cli/templates/`, so they change what an adopter receives and nothing in this tool. The change to `flow-walker.sh` is in its header comment only, and this repository's own copies of `flow-walker.sh` and `flow_progress/README.md` are byte-identical to their templates.
- **`plugin`**, against `.claude/context/plugin.md`: clean. With `Override H` gone from the task run's autonomous fork, no citation of it there is left and the fork's removed `<docs_root>` token is used nowhere in it; the user-review fork keeps its own. The ledger's owner table, the fork and the calling command all give `Dd` to the flow host and start the session at the first open entry after it.

**Conclusion:** one net-new finding, confirmed by a probe. A tick the user sets at `Dd` is documented to end the phase, but in some states the run sends out one more writer and leaves its document uncommitted. The new code is wired in and reached: the docs row is in the typed table, and the guard and the screening stand around it only in a typed run. The recorded assumptions of the task plans match the diff.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Have a tick the user sets at `Dd` end the documentation phase of a typed run _(layer: devscene-flow-host, general)_

---

## Must Fix

### 1. A tick the user sets at `Dd` does not end the documentation phase: another writer goes out and its document is left uncommitted
→ [finding_1.md](feat_terminal_task_docs_phase_on_graphs_skeptic_review/finding_1.md)
