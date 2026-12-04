### 1. Replace the absolute checkout paths in the run-state-record research briefs

**Site:**
- `docs/run-state-record-research/_brief.md`: the sentence beginning `The working copy is the sibling checkout` (line 5 is a navigation hint only).
- `docs/run-state-record-research/_review_brief.md`: the sentence `The working copy is` … `never read the main checkout` at the end of the opening paragraph (line 3 is a navigation hint only).

Both were grep-verified in the current tree.

**Failing test:** none — run-gates gate 6a no machine paths (`scripts/check-machine-paths.sh`, run by `scripts/run-gates.sh`)

**Class:** Broken contract

**Failure:** If the running program runs gate `6a no machine paths` over this tree, then it prints `FAIL  6a no machine paths` with two hits in `docs/run-state-record-research/`, and `commands.test` exits 1. This breaks the self-containment rule that `.claude/context/conventions.md` → `## The testing bar` mandates, which says nothing in the tree may name a location on the machine that wrote it.

**Failure quoted from the log** (home directory rewritten to `<home>`):

```
  FAIL  6a no machine paths (printed output, which is the finding, 3 s)
        ./docs/run-state-record-research/_review_brief.md:3:… The working copy is `<home>/Work/devscene-chore_run_state_record_research`; never read the main checkout `<home>/Work/devscene`.
        ./docs/run-state-record-research/_brief.md:5:The working copy is the sibling checkout `<home>/Work/devscene-chore_run_state_record_research`, on branch `chore_run_state_record_research`, cut from `dev` at `d9a6d914`. Read and write only there; never read the main checkout `<home>/Work/devscene` (it may sit on another branch). …
```

**Diagnosis:** Round 1, so there is no earlier log to classify this against. `scripts/check-machine-paths.sh` runs `grep -rn "$HOME" .` over the working tree and fails the gate on any output. Both briefs spell out two absolute paths: the research working copy (`<home>/Work/devscene-chore_run_state_record_research`) and the main checkout (`<home>/Work/devscene`). Both paths sit under the home directory of the machine that wrote them. The files came in with commit `e3d008e5` (`docs: Run state record research (#528)`), which is also on `origin/dev`, so the code this branch adds did not cause the failure. Still, the gate runs over the whole tree, and the fix belongs in these two files on this branch. The earlier sibling research set already uses the portable form in its briefs, which the gate accepts: `docs/run-phases-graph-research/_brief.md` and `_review_brief.md` say ``The working copy is the sibling checkout `../devscene-chore_run_phases_graph_research` (beside the main checkout)`` and ``never read the main checkout``, with no path.

**Fix:**
- [ ] In `docs/run-state-record-research/_brief.md`, change the sibling-checkout path to `` `../devscene-chore_run_state_record_research` (beside the main checkout) ``. Change ``never read the main checkout `<home>/Work/devscene` (it may sit on another branch)`` to `never read the main checkout (it may sit on another branch)`. Keep the branch name, the `d9a6d914` cut point and the rest of the paragraph as they are.
- [ ] In `docs/run-state-record-research/_review_brief.md`, change the same sentence to ``The working copy is `../devscene-chore_run_state_record_research` (beside the main checkout); never read the main checkout.``
- [ ] Do not add an exclusion to `scripts/check-machine-paths.sh` and do not weaken the gate. The finding is the content of the two docs.
- [ ] Afterwards, check that no other file under `docs/run-state-record-research/` (including `reviews/`) names an absolute home-directory path. Use a `grep` for `/Users/` and `/home/` over that directory. Rewrite any hit the same way.

**Deviations from plan:** The failing check is a gate script (`scripts/check-machine-paths.sh`, gate 6a), which a unit never runs; it is deferred to the Run gates phase, whose `commands.test` run reaches it through `scripts/run-gates.sh`. The fix rests on the fix-site fallback instead: before the edit, both sites still carried the absolute paths (read at `_brief.md` and `_review_brief.md`); after it, `grep -rnE "/Users/|/home/" docs/run-state-record-research/` printed nothing and exited 1. Its after-result is that grep, not the gate.
