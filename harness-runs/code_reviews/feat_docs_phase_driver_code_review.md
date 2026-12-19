# Code Review: feat_docs_phase_driver

## Context

**Branch:** `feat_docs_phase_driver`
**Date:** 2026-12-19
**Reviewed:** the whole branch diff against `origin/dev`, 62 files: the commit wrapper's `docs-document` artifact, the extended `task_docs_survey` graph, the four dispatch blocks, the flow host's new docs-phase modules with their suites, the run summary's docs line and the developer documents. 34 run-artifact files excluded from the reviewed diff.

The happy path, the resumes, the two-call limit on a refused commit and the limit of three revisions are implemented as the task prompt asks, and each has a whole-drive test. Four defects remain in cases the suites do not reach, each reproduced with a probe: a document changed during its review is rewritten with no limit, a skipped document written under another name stays on disk for a later commit, closing a target outside `docs.root` deletes or reverts that file, and a survey answer with a lone surrogate raises out of the survey's executor. This review ran no suite; the Run gates phase does. The Pass 0 sweep ran clean, with no hit, and every new exported symbol has a caller. No per-unit review file exists, so nothing was carried over. The planning round's one incidental finding is Finding 4.

- `cli`: the subject is still built by the library, staging names explicit paths, every `--path` refusal is tested, and the new generator comment matches the graph.
- `devscene-run-report`: only test cases were added, their expected values literal, with no import outside `devscene_flow_host.records`.
- `general`: both self-adopted scripts and the graph equal their templates byte for byte; the schema, `cli/src/config/model.ts` and `docs/config.md` describe the same scope.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 6** — Name the docs phase, not the target list, in the failed-push observation _(layer: devscene-flow-host)_
2. [x] **Finding 5** — Name the unreadable list among the cases that leave `Dd` open _(layer: plugin)_
3. [x] **Finding 4** — Make every survey text encodable before it is logged _(layer: devscene-flow-host)_
4. [x] **Finding 7** — Give the one-block prompt cutter one owner _(layer: devscene-flow-host)_
5. [x] **Finding 3** — Put back only a document under the docs root when a target is closed _(layer: devscene-flow-host)_
6. [x] **Finding 2** — Put back the file a refused answer names _(layer: devscene-flow-host)_
7. [x] **Finding 1** — Limit how often a document that keeps changing is written again _(layer: devscene-flow-host, general)_

## Must Fix

### 1. A document that changes during its review is written and reviewed again with no limit

→ [finding_1.md](feat_docs_phase_driver_code_review/finding_1.md)

### 2. A skipped document written under another name stays on disk and lands in a later commit

→ [finding_2.md](feat_docs_phase_driver_code_review/finding_2.md)

### 3. Closing a target outside the docs root deletes or reverts that file

→ [finding_3.md](feat_docs_phase_driver_code_review/finding_3.md)

### 4. A survey answer with a lone surrogate raises out of the survey's executor

→ [finding_4.md](feat_docs_phase_driver_code_review/finding_4.md)

## Should Fix

### 5. The flow document says `Dd` stays open in two cases only, and leaves out a third

→ [finding_5.md](feat_docs_phase_driver_code_review/finding_5.md)

### 6. A document commit that is not pushed is reported as a target-list commit

→ [finding_6.md](feat_docs_phase_driver_code_review/finding_6.md)

### 7. The one-block prompt cutter is copied from the survey's dispatch module

→ [finding_7.md](feat_docs_phase_driver_code_review/finding_7.md)
