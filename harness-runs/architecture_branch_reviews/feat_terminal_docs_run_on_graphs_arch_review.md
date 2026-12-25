# Architecture review — feat_terminal_docs_run_on_graphs

## Context

Branch `feat_terminal_docs_run_on_graphs`, reviewed 2026-12-25 against `origin/dev`: 79 changed files across the `devscene-flow-host`, `cli`, `devscene-run-report`, `plugin` and `general` layers, judged against each layer's conventions document. 34 run-artifact files excluded from the reviewed diff. The architecture holds: every new module sits in the layer its work belongs to, imports point down only, GraphScene is reached through its public surface, the main checkout is placed by the script and never by its caller, and the shipped scripts and graphs match this repository's own copies. No Must Fix. Three Should Fix findings remain, all in the flow host: a missing entry in its list of differences, a directory name with no single owner, and a small harness rule repeated in the `commands` layer. The sentences this branch makes false in `.claude/context/devscene-flow-host.md` and `.claude/context/plugin.md` are not findings: the plan leaves conventions documents to a supervised pass, and the run reports record already carries them as `corpus_staleness`.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — List the two new walker verbs among the differences _(layer: devscene-flow-host)_
2. [x] **Finding 2** — Give the scratch directory's name one owner _(layer: devscene-flow-host)_
3. [x] **Finding 3** — Move the heartbeat iteration rule into the host layer _(layer: devscene-flow-host)_

## Should Fix

### 1. The two new walker verbs have no entry in the flow host's list of differences

→ [finding_1.md](feat_terminal_docs_run_on_graphs_arch_review/finding_1.md)

### 2. The scratch directory's name is spelled again instead of having one owner

→ [finding_2.md](feat_terminal_docs_run_on_graphs_arch_review/finding_2.md)

### 3. The `commands` layer works out a document's heartbeat iteration itself

→ [finding_3.md](feat_terminal_docs_run_on_graphs_arch_review/finding_3.md)
