# TraceScene research — review brief

You review ONE research file in `docs/tracescene-research/`, written under [`_brief.md`](_brief.md) (read the brief and issue #621 first: `gh issue view 621 --repo firu-daniel/devscene`). Read-only on everything except your own output file, `docs/tracescene-research/reviews/<same file name>`. Do not commit, and do not run tests, drivers or wrappers. The working copy is `../devscene-chore_tracescene_research` (beside the main checkout); never read the main checkout.

## Check, in this order

1. **Repository citations.** Spot-check at least 15 `path:line` / `path → ## heading` citations against the file on this branch, weighted toward the ones the proposed answer rests on. Flag wrong lines, misquoted literals (paths, verbs, artifact kinds, field names), behaviour the code does not have, and claims cited to an issue's or an earlier research file's paraphrase when the code says otherwise.
2. **Web claims** (where the file has any; fork 03 mostly). Spot-check at least 8 by fetching the cited URL. Flag wrong API or attribute names, a stability status misstated, outdated behaviour, and blogs presented as primary docs.
3. **Statement kinds.** Is each claim honestly labelled Documented / Inference / Unverified? Flag inferences dressed as facts.
4. **Settled framing.** Flag any place that reopens a decision in `_brief.md` → `## Framing` (the flow host as the graph host, one bridge per scene, TraceScene never depending on the flow host, the summary writer leaving the flow host, #497's findings; hosting is open — flag a proposal that closes off adopter-self-hosted or maintainer-hosted deployment without evidence), any GraphScene emission shaped after a DevScene meaning, any scene package (`tracescene`, `graphscene`, `ragscene`) that imports or reads another scene's shapes, and any TraceScene part that only makes sense with DevScene.
5. **Does it work.** Walk the proposed answer through the hard cases yourself: a run that parks mid-phase, a PAUSE between nodes, a stop on the time budget, a session killed mid-node, a remote job ended at the time limit and continued by a new job from the pushed branch, a refused push, a run that fails, a second write of the summary for the same run, an adopter with TraceScene and no DevScene. Flag any case the proposal breaks or does not answer.
6. **Coverage.** Does the answer fit every engine the run driver has or will have (task, user-review, docs) and both launch routes (local watcher, remote job), not only the task engine? Name what it misses.
7. **Completeness.** What existing code, contract or constraint is missing that would change the answer? Search for it yourself before flagging it, and name what you found.
8. **Verdict and brief compliance.** Does the evidence support the fork verdict? Fixed opening, the closing sections the brief names, follow-up branches each with a one-sentence goal, length roughly 2 000 – 4 000 words.

## Output format (`docs/tracescene-research/reviews/<file>`)

```
# Review — <file>
verdict: PASS | FAIL        (FAIL if any Must Fix)
Checks run 2026-12-15: <counts of repository citations checked, fetches, searches, hard cases walked>
## Must Fix      (wrong facts, broken citations, a reopened decision, a hard case the proposal breaks, an unsupported verdict)
## Should Fix    (weak grounding, mislabelled statement kinds, gaps, an engine or route not covered)
## Nice to Have
Verified as stated: <the claims checked that hold>
```

Each finding: one line of claim, the evidence (`path:line`, URL, command + output), and the concrete change to make. Number findings MF1, SF1, NtH1…. Be terse. No praise.
