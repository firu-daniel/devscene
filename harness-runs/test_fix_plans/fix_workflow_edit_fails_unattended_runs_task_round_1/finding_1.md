### 1. Remove absolute machine paths from the run-state-record research briefs

**Site:**
- `docs/run-state-record-research/_brief.md` — the sentence beginning `The working copy is the sibling checkout` (near line 5, navigation hint only).
- `docs/run-state-record-research/_review_brief.md` — the sentence `The working copy is ` … `never read the main checkout` at the end of the opening paragraph (near line 3, navigation hint only).

Both grep-verified in the current tree: `grep -rnF "$HOME" docs/run-state-record-research` hits exactly these two lines and no other file in that directory.

**Failing test:** none — gate 6a (`scripts/check-machine-paths.sh`, run by `scripts/run-gates.sh` as `6a no machine paths`)

**Class:** Wrong behaviour

**Failure:** If the running program `scripts/run-gates.sh` runs gate `6a no machine paths` over this tree, then it reports `FAIL  6a no machine paths (printed output, which is the finding, 2 s)` because `scripts/check-machine-paths.sh` prints the two lines of `docs/run-state-record-research/_brief.md` and `_review_brief.md` that name `<home>/Work/devscene-chore_run_state_record_research` and `<home>/Work/devscene`, and the test gate exits 1.

**Failure quoted from the log** (home directory rewritten to `<home>`):

```
  FAIL  6a no machine paths (printed output, which is the finding, 2 s)
        ./docs/run-state-record-research/_review_brief.md:3:You review ONE research file in `docs/run-state-record-research/`, written under [`_brief.md`](_brief.md) (read the brief first, and issues #525 and #526: `gh issue view <n> --repo firu-daniel/devscene`). Read-only on everything except your own output file, `docs/run-state-record-research/reviews/<same file name>`. Do not commit, and do not run tests, drivers or wrappers. The working copy is `<home>/Work/devscene-chore_run_state_record_research`; never read the main checkout `<home>/Work/devscene`.
        ./docs/run-state-record-research/_brief.md:5:The working copy is the sibling checkout `<home>/Work/devscene-chore_run_state_record_research`, on branch `chore_run_state_record_research`, cut from `dev` at `d9a6d914`. Read and write only there; never read the main checkout `<home>/Work/devscene` (it may sit on another branch). The layout follows `docs/run-phases-graph-research/` (read its `_brief.md` and `README.md` → `## How this was researched` for the shape, not for content).
...
run-gates: 1 failed, 31 passed
  - 6a no machine paths
FAIL: test (exit 1)
```

**Diagnosis.** New this round (round 1; no earlier logs). Gate 6a is read from its output: `scripts/check-machine-paths.sh` greps the working tree for the running user's `$HOME` and prints each hit, and any printed line fails the gate. The two briefs were committed by `e3d008e5 docs: Run state record research (#528)`, which reached this branch from `dev`; they are not part of this branch's own change, but they are tracked in this tree, so the gate fails here and the fix lands here. Each brief spells the research working copy and the main checkout as absolute paths under the home directory. The sibling research directory's brief, `docs/run-phases-graph-research/_brief.md` and `_review_brief.md`, already states the same instruction without a machine path — `` `../devscene-chore_run_phases_graph_research` (beside the main checkout) `` and `never read the main checkout` — which is the precedent to follow. No other file in the tree is named by the gate.

**Fix.**

- [ ] In `docs/run-state-record-research/_brief.md`, in the sentence starting `The working copy is the sibling checkout`, replace `` `<home>/Work/devscene-chore_run_state_record_research` `` with `` `../devscene-chore_run_state_record_research` (beside the main checkout) ``, and replace `` never read the main checkout `<home>/Work/devscene` (it may sit on another branch) `` with `never read the main checkout (it may sit on another branch)`. (`<home>` here stands for the literal home-directory prefix the file currently carries.)
- [ ] In `docs/run-state-record-research/_review_brief.md`, replace `` The working copy is `<home>/Work/devscene-chore_run_state_record_research`; never read the main checkout `<home>/Work/devscene`. `` with `` The working copy is `../devscene-chore_run_state_record_research` (beside the main checkout); never read the main checkout. ``
- [ ] Change nothing else in either file, and nothing under `scripts/check-machine-paths.sh` or `scripts/run-gates.sh`: the gate is correct and must not be narrowed or given an exclusion for this directory.
- [ ] Confirm with `grep -rnF` of the home directory (from a bare `printenv HOME`) over `docs/run-state-record-research/` that it prints nothing — a read of the tree, not a gate run.

- **Deviations from plan:** Evidence downgrade — the finding names no test file (`none — gate 6a`), so I did not run the gate script `scripts/check-machine-paths.sh`. It runs inside `scripts/run-gates.sh`, which `commands.test` invokes, so verification moves to the Run gates phase. The fix took the fix-site fallback. Before the edit, each site still held the home-directory paths, so the fix was implemented, not closed as already passing. After the edit, `grep -rnF` of the `printenv HOME` value over `docs/run-state-record-research/` printed nothing (exit 1). The tree guard `test/no-container-home-paths.test.mjs` (covers `**/*.md`) passed: `# pass 1`, `# fail 0`. `bash scripts/typecheck.sh` printed `PASS: typecheck`.
