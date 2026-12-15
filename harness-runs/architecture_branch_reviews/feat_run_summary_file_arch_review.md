# Architecture review — feat_run_summary_file

## Context

Branch `feat_run_summary_file`, reviewed 2026-12-15 against `origin/dev` (`git diff origin/dev...HEAD`), 79 files across `cli`, `plugin`, `devscene-flow-host` and `general`. 29 run-artifact files excluded from the reviewed diff. Each file was judged against the conventions document of its layer: `.claude/context/cli.md`, `.claude/context/plugin.md`, `.claude/context/devscene-flow-host.md` and `.claude/context/conventions.md`. The `graphscene` and `docs-retrieval` layers are untouched. Headline: the layering holds. In `devscene_flow_host`, imports point down only (`commands` → `host` → `records`), and `records` imports no `graphscene`. The commit wrapper's two artifact kinds sit in `cli/templates/scripts/lib/unit-commit-lib.sh`, and the self-adopted copies under `scripts/` are byte-identical to their templates. The new `run-summary.sh` has its `OUTER_LOOP_SCRIPTS` row and its permission-profile entry. The plugin core stays mode-free, and `plugin/instructions/run_reports.md` carries its own citer roster. The four findings are all in `devscene-flow-host`, and none is a Must Fix:
- two record readers duplicate a reader that already exists;
- one rule and its constants are stated in two places;
- `devscene-run-summary write` sits uneasily with the layer's *"only the code that feeds GraphScene"* scope.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Declare the ledger entry ids `E` and `Dd` in `records/ledger.py` _(layer: devscene-flow-host)_
2. [x] **Finding 2** — State the reporter/outcome table and the reporter constants once, in `records/run_reports.py` _(layer: devscene-flow-host)_
3. [ ] **Finding 3** — Read branch commits and their disposition records through `records/unit_commits.py`, not a second reader _(layer: devscene-flow-host)_
4. [ ] **Finding 4** — Move the run-summary `write` path out of the GraphScene host, or record the scope decision _(layer: devscene-flow-host)_

## Should Fix

### 1. Declare the ledger entry ids `E` and `Dd` in `records/ledger.py`
→ [finding_1.md](feat_run_summary_file_arch_review/finding_1.md)

### 2. State the reporter/outcome table and the reporter constants once, in `records/run_reports.py`
→ [finding_2.md](feat_run_summary_file_arch_review/finding_2.md)

### 3. Read branch commits and their disposition records through `records/unit_commits.py`, not a second reader
→ [finding_3.md](feat_run_summary_file_arch_review/finding_3.md)

### 4. Move the run-summary `write` path out of the GraphScene host, or record the scope decision
→ [finding_4.md](feat_run_summary_file_arch_review/finding_4.md)
