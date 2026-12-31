# Studio manager edition research — review brief

You review ONE research file in `docs/studio-manager-edition-research/`, written under [`_brief.md`](_brief.md) (read the brief first). Read-only on everything except your own output file, `docs/studio-manager-edition-research/reviews/<same file name>`. Do not commit. The working copy is `../devscene-chore_studio_manager_edition_research`; the Studio repository is read-only at `../devscenestudio` (both sibling directories of the DevScene checkout).

## Check, in this order

1. **Citations to a repository.** Spot-check at least 8 `path:line` / `path → ## heading` / symbol claims against the source. Flag any that are wrong, stale or misrepresent the text.
2. **Web claims.** Spot-check at least 8 web claims by fetching the cited URL (or searching when it fails). Flag wrong facts, dead or misattributed links, outdated information, and secondary sources presented as primary.
3. **Statement kinds.** Is each claim honestly labelled Documented / Inference / Unverified? Flag inferences dressed as facts.
4. **No invented case.** Flag any commercial claim (revenue, conversion, willingness to pay) with no source, and any option argued up or down beyond its evidence, including "this does not sell".
5. **Completeness.** What material vendor, precedent, legal point, risk or record is missing that would change the fork verdict? Search for it yourself before flagging it, and name what you found.
6. **Fit to the framing.** Flag drift from `_brief.md` → `## Settled framing`: the licence and past decisions are levers, not vetoes (R4.1, R4.2); no per-run pricing (R4.3); hosting is weighed; DevScene stays free.
7. **Verdict.** Does the evidence support the fork verdict?
8. **Brief compliance.** Fixed opening, `## Open questions`, `## Fork verdict`, length roughly 2,000–4,000 words.

## Output format (`docs/studio-manager-edition-research/reviews/<file>`)

```
# Review — <file>
verdict: PASS | FAIL        (FAIL if any Must Fix)

Checked: <counts of repository and web claims checked, date>. <What held, briefly.>

## Must Fix
1. **<title>.** <what is wrong, the evidence, what to change>

## Should Fix
…

## Nice to Have
…
```

Must Fix: a wrong fact the verdict leans on, a missing option that would change it, or a framing breach. Should Fix: a wrong or weak claim the verdict does not lean on, a mislabelled statement, a material gap. Nice to Have: clarity, length, cuts.
