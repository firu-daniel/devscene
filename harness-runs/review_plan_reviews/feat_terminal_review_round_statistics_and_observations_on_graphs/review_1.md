# Review plan meta-review — iteration 1

## Should Fix
1. **A held digest does not always mean that a session left the step** — refers to review finding #2. File: `finding_2.md`.
   The finding says the digest tells a session's leftover from a headless one's, and that at the `ledger-flip` rows the helper *"names nothing, and the ledger lands as it is on disk"*. A digest can outlive its commit. `GuardedClosingFunctions._note` drops it only when a later typed step runs, and a headless drive never does.

   Probe: `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/meta_review_1.py`, with the fixes of Findings 1 and 2 patched in memory. It showed:
   - Finding 2's repair works at every kill point, with and without an observations file at `HEAD`, and in the order where a headless run did `R5s`. Each case killed at the ticked `R5s` or `R5o` ends with one block at `HEAD`.
   - Finding 1's repair makes both routes agree, in the case the finding asks for.
   - After the observations have landed, the record still holds a digest that is not `HEAD`'s in two situations: a headless run took over at the commit of `R5o`, or the typed call of Finding 1 committed the file.
   - At `ledger-flip-R5o` on a branch with no observations file at `HEAD`, the helper names `R5o`. The round still ends with `R5o` at `HEAD` and nothing uncommitted.

   So in a later, headless-only round, an uncommitted tick of `R5o` would be reopened although no session left it. This last step was confirmed by reading, not run: nothing under `devscene-flow-host/src` or `cli/templates/scripts` clears the record between rounds. It is no Must Fix: the step is done again and nothing is lost.
   **Fix:** in `finding_2.md`, either have the helper's caller drop a digest once its entry is resolved in `HEAD`'s ledger, with a case for it, or limit the two claims to what holds and name the leftover digest under *"What cannot be told apart"* in the docstring of `host/closing_files.py`.
2. **The Context gives no result for the `general` layer** — refers to Structure. File: the index.
   The Context has a clean-pass line for `cli`, `plugin` and `devscene-run-report`. The diff also changes `docs/cli.md`, `docs/flow-graph-walker.md`, `docs/instruction-files.md`, `docs/watcher.md` and `scripts/flow-walker.sh`, which belong to `general`. That layer appears only in the tags of Findings 1 and 2, for one item each in `docs/cli.md`. A search of the changed documents for added line coordinates found none, and no missed defect was found.
   **Fix:** add a `general` line to the index's Context that says what was checked in those documents.
