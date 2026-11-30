# Scene integration layer research — review brief

You review ONE research file in `docs/scene-integration-layer-research/`, written under [`_brief.md`](_brief.md) (read the brief and issue #497 first). Read-only on everything except your own output file, `docs/scene-integration-layer-research/reviews/<same file name>`. Do not commit. The working copy is the sibling checkout `../devscene-chore_scene_integration_layer_research` (beside the main checkout).

## Check, in this order

1. **Citations to this repository.** Spot-check at least 12 `path:line` / `path → ## heading` / symbol-name claims against the source. Flag any that are wrong, stale or misrepresent the text.
2. **Web claims.** Spot-check at least 8 web claims by fetching the cited URL (or searching when the URL fails). Flag wrong facts, dead or misattributed links, outdated information, and secondary sources presented as primary.
3. **Statement kinds.** Is each claim honestly labelled Documented / Inference / Unverified? Flag inferences dressed as facts.
4. **No invented case for monetisation.** Flag any commercial claim (revenue, conversion, willingness to pay, sponsorship income, piracy loss) with no source; any option argued up or down beyond its evidence; and any place where "no workable monetisation" or "all free, sponsor-funded" is dismissed without the same scrutiny the paid options get.
5. **Completeness.** What material option, precedent, risk or code path is missing that would change the fork verdict? Search for it yourself before flagging it, and name what you found.
6. **Fit to the framing.** Flag drift from the settled framing in `_brief.md` and, for round 3 forks, from the round 3 rulings, which win where they conflict (hosting and relicensing are weighed, not vetoed; the suite is judged as if built; revenue comes first).
7. **Verdict.** Does the evidence support the fork verdict?
8. **Brief compliance.** Fixed opening, `## Open questions`, `## Fork verdict`, length roughly 2 000 – 4 000 words.

## Output format (`docs/scene-integration-layer-research/reviews/<file>`)

```
# Review — <file>
verdict: PASS | FAIL        (FAIL if any Must Fix)
## Must Fix      (wrong facts, broken citations, unsupported verdict, invented commercial claims, a missing option that changes the verdict)
## Should Fix    (weak grounding, mislabelled statement kinds, gaps)
## Nice to Have
```

Each finding: one line of claim, the evidence (`path:line`, URL, command + output), and the concrete change to make. Be terse. No praise.
