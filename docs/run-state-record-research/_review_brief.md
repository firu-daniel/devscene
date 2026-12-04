# Run state record research — review brief

You review ONE research file in `docs/run-state-record-research/`, written under [`_brief.md`](_brief.md) (read the brief first, and issues #525 and #526: `gh issue view <n> --repo firu-daniel/devscene`). Read-only on everything except your own output file, `docs/run-state-record-research/reviews/<same file name>`. Do not commit, and do not run tests, drivers or wrappers. The working copy is `/Users/daniel/Work/devscene-chore_run_state_record_research`; never read the main checkout `/Users/daniel/Work/devscene`.

## Check, in this order

1. **Repository citations.** Spot-check at least 15 `path:line` / `path → ## heading` citations against the file on this branch, weighted toward the ones the proposed decision rests on. Flag wrong lines, misquoted literals (line forms, artifact kinds, function names), behaviour the code does not have, and claims cited to an issue's paraphrase when the code says otherwise.
2. **Web claims** (where the file has any; fork 04 mostly). Spot-check at least 8 by fetching the cited URL. Flag wrong names, outdated behaviour, and blogs presented as primary docs.
3. **Statement kinds.** Is each claim honestly labelled Documented / Inference / Unverified? Flag inferences dressed as facts.
4. **Settled framing.** Flag any place that proposes a database as the store of record, moves prose artifacts out of Markdown, depends on the run mode surviving #525, or puts DevScene meanings into GraphScene.
5. **Does it work.** Walk the proposal through the hard cases yourself: a fresh task-engine launch; a resume after a kill between a work commit and its push; a user-review round 2 re-seed that must keep round 1's `screened:` records; a remote job continued by a new job from the pushed branch; a graph-change park and its answer; two machines touching the same branch (a local user-review round while a remote job runs, or `remote-run.sh review` placing a file). Flag any case the proposal breaks or does not answer.
6. **Coverage.** Does the proposal fit all three engines (task, user-review, docs) and every reader of the record (shell scripts, the flow host, plugin prose, the GitHub progress comment, `branch-status`, tests)? Name the reader it misses.
7. **Completeness.** What existing code, contract or constraint is missing that would change the proposal? Search for it yourself before flagging it, and name what you found.
8. **Verdict and brief compliance.** Does the evidence support the fork verdict? Fixed opening, the closing sections the brief names, length roughly 2 000 – 4 000 words.

## Output format (`docs/run-state-record-research/reviews/<file>`)

```
# Review — <file>
verdict: PASS | FAIL        (FAIL if any Must Fix)
Checks run 2026-12-04: <counts of repository citations checked, fetches, searches, hard cases walked>
## Must Fix      (wrong facts, broken citations, a broken settled framing, a hard case the proposal breaks, an unsupported verdict)
## Should Fix    (weak grounding, mislabelled statement kinds, gaps, a reader or engine not covered)
## Nice to Have
Verified as stated: <the claims checked that hold>
```

Each finding: one line of claim, the evidence (`path:line`, URL, command + output), and the concrete change to make. Number findings MF1, SF1, NtH1…. Be terse. No praise.
