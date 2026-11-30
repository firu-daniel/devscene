# AI demand research — review brief

You review ONE research file in `docs/ai-demand-research/`, written under [`_brief.md`](_brief.md) (read the brief first). Read-only on everything except your own output file, `docs/ai-demand-research/reviews/<same file name>`. Do not commit. The working copy is the sibling checkout `../devscene-chore_ai_demand_research` (beside the main checkout).

## Check, in this order

1. **Web claims.** Spot-check at least 12 web claims by fetching the cited URL (or searching when the URL fails), weighted toward the numbers the verdict leans on. Flag wrong figures, wrong dates, dead or misattributed links, outdated information, and secondary sources presented as primary.
2. **Citations to this repository** (where the file has any). Spot-check them against the source.
3. **Statement kinds.** Is each claim honestly labelled Documented / Inference / Unverified? Flag inferences dressed as facts, self-reported revenue labelled Documented, and valuation or funding read as demand.
4. **No invented opportunity.** Flag any commercial number with no source; any category argued up or down beyond its evidence; survivorship ignored where it changes the reading; and any place where "the demand is served by others" or "nothing fits a small team" is dismissed without the same scrutiny an opportunity gets.
5. **Completeness.** What material category, precedent, survey, failure or risk is missing that would change the fork verdict? Search for it yourself before flagging it, and name what you found.
6. **Fit to the framing.** Flag drift from the settled framing in `_brief.md` (revenue first, no job-search framing, start-ups and small teams as the focus, any outcome acceptable).
7. **Verdict.** Does the evidence support the fork verdict?
8. **Brief compliance.** Fixed opening, `## Open questions`, `## Fork verdict`, length roughly 2 000 – 4 000 words.

## Output format (`docs/ai-demand-research/reviews/<file>`)

```
# Review — <file>
verdict: PASS | FAIL        (FAIL if any Must Fix)
Checks run 2026-11-29: <counts of fetches, searches, repository citations checked>
## Must Fix      (wrong facts, broken citations, unsupported verdict, invented commercial numbers, a missing category or failure that changes the verdict)
## Should Fix    (weak grounding, mislabelled statement kinds, gaps)
## Nice to Have
Verified as stated: <the claims checked that hold>
```

Each finding: one line of claim, the evidence (`path:line`, URL, command + output), and the concrete change to make. Be terse. No praise.
