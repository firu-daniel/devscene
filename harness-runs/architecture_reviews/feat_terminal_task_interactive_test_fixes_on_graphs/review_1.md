# Architecture review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_2_plan.md` — a second rule for resolving a finding's pointer, which refuses a pointer the first one accepts and writes into the same list.** Rule source: `.claude/context/conventions.md` → `### Where a new responsibility goes`: *"A responsibility that already has a home does not get a second one"* and *"Before adding a copy of anything, grep for it, and import the owner instead"*.
   Resolving the pointer under a `### K. ` heading of an interactive-test index to a file in the round's folder already has a home: `devscene-flow-host/src/devscene_flow_host/host/test_findings.py` → `_pointed_file`, reached through `read_test_findings`. It resolves a target against the parent of the round's folder, *"then against the folder itself"*, so it accepts a bare `(finding_t2_2.md)`. `merged_index_text` then carries the pointer line into the merged index byte for byte. `devscene-flow-host/tests/test_test_findings.py` → `_MERGED` holds exactly that: `→ [finding_t2_2.md](finding_t2_2.md)` in a merged list.
   Task 2 adds `records/finding_files.py` for the same work without naming that module, and accepts only a path written in full from the repository root or from the folder's own name. The bare form has neither, and "no such path" is a `RecordError`. The commit wrapper's `ucl_detail_file` does not find the bare form either: it falls back to `finding_<K>.md`, so a recorded cause would be lost for the same entry. Confirmed by reading the two modules, the suite and the shell function, not by running them.
   **Raised against:** "written in full from the repository root or from that folder's own name"
   **Must hold:** One module owns how a finding's pointer resolves to its file, and every pointer that `merged_index_text` can put into a merged index resolves to the same file for the fixes' loop and for the commit wrapper's `ucl_detail_file`.
   **Class:** Broken contract
   **Failure:** If the running flow host reaches a merged-list entry whose pointer is `→ [finding_t2_2.md](finding_t2_2.md)`, which `merged_index_text` accepted and wrote, then `read_finding_file` raises a `RecordError`, no implementer is dispatched, and the run asks the user to repair a list the flow host wrote itself.
   **Fix:** in Task 2, make `records/finding_files.py` the one owner of the resolution, and add `host/test_findings.py` and `tests/test_test_findings.py` to the targets:
   - `_pointed_file` goes, and `read_test_findings` resolves through the new module (`host` may import `records`). Its refusals keep their exact messages.
   - The reader accepts all three forms: from the repository root, from the folder's own name, and relative to the folder itself.
   - `merged_index_text` writes a bare pointer in the `<folder name>/<file>` form, so that `ucl_detail_file` finds it too, and `_MERGED` and the module's "byte for byte" rule change with it.
   - `test_finding_files.py` gets a case for the bare form.

## Should Fix
1. **`task_6_plan.md` — no suite holds the new graph to the canonical loop block.** Carried over from round 0; the text is unchanged. `devscene-flow-host/tests/test_entry_loop_graph.py` holds the shipped loop graphs equal to their variant of `devscene-flow-host/tests/entry_loop_graph.py`, and Task 1 asks only for a comparison by hand. A later change to the block could leave this graph behind unnoticed. **Fix:** add `test_entry_loop_graph.py` to Task 6's targets, with one case for the new graph as the variant that closes no row.
2. **`task_18_plan.md` — the departure from the layer rule rests on a run artifact.** `.claude/context/conventions.md` → `## Documents of record` says that a rule read off `harness-runs/` describes a run, not this project, so the cited `task_19_plan.md` licenses nothing. The departure itself holds and is not a Must Fix: both named suites compare the plugin files with the lists in both directions, so a split leaves a registered guard red. `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule` also wants such a list changed in the same change as its citers. **Fix:** cite that section and the header of `cli/test/main-repo-resolution-corpus.test.mjs` (*"moves a carrier and its roster entry together, in one unit"*) in place of the earlier plan.

## Nice to Have
1. **`task_2_plan.md`, `task_3_plan.md` — the header of each new test file is not called out.** Carried over from round 0. `.claude/context/conventions.md` → `## The testing bar` has a Python test module open its docstring with *"The rule this file exists to enforce"* and name what it leaves uncovered.
2. **`task_5_plan.md` — the docstring of `records/unit_commits.py` is not among the work items.** Carried over from round 0. It says that only `round_unit_commits` keeps a `QA finding`, which `qa_fix_commits` makes false.
