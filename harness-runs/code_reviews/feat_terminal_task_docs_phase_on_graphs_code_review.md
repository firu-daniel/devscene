# Code Review: feat_terminal_task_docs_phase_on_graphs

## Context

**Branch:** `feat_terminal_task_docs_phase_on_graphs`
**Date:** 2026-12-26
**Reviewed:** the whole branch diff against `origin/dev`, 40 files: the flow host's docs row for a run typed in a terminal, with its guard for the user's files, its state between two calls and its screening; the suites that ship with it; the shipped scripts and READMEs with their self-adopted copies; the plugin's instructions and flow documents; and the maintainer documentation. 34 run-artifact files excluded from the reviewed diff.

The accompanying suites are present for every new module. This review ran no suite and no probe; whether the tests pass is for the Run gates phase to establish. The test files were checked by their headers and case names, not line by line. The Pass 0 sweep exited `0` with no hit. The sweep document was read from `origin/dev`, since this run copy has no local `dev`. Every new exported symbol has a caller outside its own file. No plan task records an `**Assumption:**` line. The one incidental planning finding concerns the wording of a plan file and has no counterpart in the diff. No per-unit review files exist, so there was nothing to carry over. Parity is off. The two findings share one cause: the documentation phase can end with targets still open, and the texts for a typed run do not cover that.

- `devscene-flow-host`, no finding: imports point down only and use GraphScene's public surface; new modules sit in the layer their work belongs to and state their rule and what they leave out; commits go through the main checkout's wrapper; no graph file changed; the headless path keeps its executor, functions and consumed answers.
- `cli`, no finding: the `flow-walker.sh` template and its self-adopted copy are identical, and so are the two `flow_progress/README.md` copies; the shipped texts name `Dd` as the point of the hand-over, as the code does.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 2** — Say in `docs/cli.md` that the documentation phase can end with documents left open _(layer: general)_
2. [ ] **Finding 1** — Have the session's observations report the targets the docs phase never reached _(layer: plugin, general)_

---

## Must Fix

### 1. Documents the docs phase never reached are missing from what the session's observations read
→ [finding_1.md](feat_terminal_task_docs_phase_on_graphs_code_review/finding_1.md)

---

## Should Fix

### 2. `docs/cli.md` does not say that the documentation phase can end with documents left open
→ [finding_2.md](feat_terminal_task_docs_phase_on_graphs_code_review/finding_2.md)
