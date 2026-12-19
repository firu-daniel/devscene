# Run phases on graphs research — review brief

You review ONE research file in `docs/run-phases-graph-research/`, written under [`_brief.md`](_brief.md) (read the brief and issue #504 first: `gh issue view 504 --repo firu-daniel/devscene`). Read-only on everything except your own output file, `docs/run-phases-graph-research/reviews/<same file name>`. Do not commit, and do not run tests, drivers or wrappers. The working copy is `../devscene-chore_run_phases_graph_research` (beside the main checkout); never read the main checkout.

## Check, in this order

1. **Repository citations.** Spot-check at least 15 `path:line` / `path → ## heading` citations against the file on this branch, weighted toward the ones the proposed decision rests on. Flag wrong lines, misquoted literals (field names, exit codes, status strings), behaviour the code does not have, and claims cited to an issue's paraphrase when the code says otherwise.
2. **Web claims** (where the file has any; fork 06 mostly). Spot-check at least 8 by fetching the cited URL. Flag wrong API names, outdated behaviour, and blogs presented as primary docs.
3. **Statement kinds.** Is each claim honestly labelled Documented / Inference / Unverified? Flag inferences dressed as facts.
4. **Settled decisions.** Flag any place that reopens a decision #504 records as "Decided 2026-12-01" instead of proposing within it, and any GraphScene feature shaped after a DevScene phase (it must be generic; DevScene meanings live in the flow host).
5. **Does it work.** Walk the proposed decision through the hard cases yourself: a session killed mid-node, a remote job ended at the time limit and continued by a new job from the pushed branch, a refused push, a commit landed but not pushed, a PAUSE between nodes, a node retried after a partial effect. Flag any case the proposal breaks or does not answer.
6. **Coverage.** Does the proposal fit every phase #504 lists (task, user-review and docs engines, Phases A–G and D), not only planning? Name the phase it misses.
7. **Completeness.** What existing code, contract or constraint is missing that would change the proposal? Search for it yourself before flagging it, and name what you found.
8. **Verdict and brief compliance.** Does the evidence support the fork verdict? Fixed opening, the closing sections the brief names, length roughly 2 000 – 4 000 words.

## Output format (`docs/run-phases-graph-research/reviews/<file>`)

```
# Review — <file>
verdict: PASS | FAIL        (FAIL if any Must Fix)
Checks run 2026-12-01: <counts of repository citations checked, fetches, searches, hard cases walked>
## Must Fix      (wrong facts, broken citations, a reopened decision, a hard case the proposal breaks, an unsupported verdict)
## Should Fix    (weak grounding, mislabelled statement kinds, gaps, a phase not covered)
## Nice to Have
Verified as stated: <the claims checked that hold>
```

Each finding: one line of claim, the evidence (`path:line`, URL, command + output), and the concrete change to make. Number findings MF1, SF1, NtH1…. Be terse. No praise.
