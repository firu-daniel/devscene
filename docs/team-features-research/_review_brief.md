# Team features research — review brief

You review ONE research file in `docs/team-features-research/`, written under [`_brief.md`](_brief.md) (read the brief first). Read-only on everything except your own output file, `docs/team-features-research/reviews/<same file name>`. Do not commit. The working copy is `/Users/daniel/Work/devscene-chore_team_features_research`; the Studio repository is read-only at `/Users/daniel/Work/devscenestudio`. Never read the main checkout `/Users/daniel/Work/devscene`.

## Check, in this order

1. **Citations to a repository.** Spot-check at least 8 `path:line` / `path → ## heading` / symbol claims against the source. Flag any that are wrong, stale or misrepresent the text.
2. **Web claims.** Spot-check at least 8 web claims by fetching the cited URL (or searching when it fails). Flag wrong facts, dead or misattributed links, outdated plan or price information, and secondary sources presented as primary.
3. **Statement kinds.** Is each claim honestly labelled Documented / Inference / Unverified? Flag inferences dressed as facts.
4. **No invented case.** Flag any commercial claim (revenue, conversion, willingness to pay) with no source, and any placement argued up or down beyond its evidence, including toward the maintainer's lean that team features belong in Studio.
5. **Enforcement realism.** Where a fork says a placement enforces something, check where a run actually starts (GitHub label, mention, `workflow_dispatch`, local watcher, CLI) and whether the claimed enforcement sits on that path. Flag advisory UI presented as enforcement.
6. **Completeness.** What material primitive, precedent, licence case, risk or repository fact is missing that would change the fork verdict? Search for it yourself before flagging it, and name what you found.
7. **Fit to the framing.** Flag drift from `_brief.md` → `## Settled framing`: licence and past decisions are levers, not vetoes (R4.1, R4.2); no per-run pricing (R4.3); hosting is weighed, not vetoed; the recommendation keeps revenue and licence options open.
8. **Verdict.** Does the evidence support the fork verdict and its proposed decision?
9. **Brief compliance.** Fixed opening, fixed closing, length roughly 2,000–4,000 words.

## Output format (`docs/team-features-research/reviews/<file>`)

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

Must Fix: a wrong fact the verdict leans on, a missing option or enforcement path that would change it, or a framing breach. Should Fix: a wrong or weak claim the verdict does not lean on, a mislabelled statement, a material gap. Nice to Have: clarity, length, cuts.
