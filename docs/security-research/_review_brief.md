# GuardScene research — review brief

You review ONE research file in `docs/security-research/`, written under [`_brief.md`](_brief.md). Read the brief first. You may write only your own output file, `docs/security-research/reviews/<same file name>`; everything else is read-only. Do not commit. Do not run tests, drivers, wrappers or scanners. Never print a secret, a token or a credential file's content. The working copy is `/Users/daniel/Work/devscene-chore_security_research`. Never read the main checkout.

## Check, in this order

1. **Repository citations.** Spot-check at least 12 `path:line` / `path → ## heading` citations against the file on this branch, weighted toward the ones the answer rests on. Flag wrong lines, misquoted literals (check ids, hook names, paths), and behaviour the code does not have. Fork 02 may have none; then say so.
2. **Web claims.** Spot-check at least 8 by fetching the cited URL (at least 4 for fork 01). Flag incidents with the wrong date or attribution, wrong API fields or scopes, misstated licences (check the tool's repository `LICENSE`), tools that are archived or renamed, outdated behaviour, and blogs or vendor marketing presented as primary evidence. For demand figures, flag numbers with no source or from a source with an obvious stake, unless the file labels them so.
3. **Statement kinds.** Is each claim honestly labelled Documented, Inference or Unverified? Flag inferences dressed as facts.
4. **Settled framing.** Flag any place that reopens a decision in `_brief.md` → `## Framing`: GuardScene neutral; no scene using another; breadth intended; the sandbox lean (flag stretched evidence either way); free and open source with hosting not closed off. Flag any GuardScene check that only makes sense with DevScene, and any proposal that changes DevScene on this branch.
5. **Does it work.** For each proposed check, ask: can it be done read-only, with the access stated? Does it give false positives a user will drown in? Does it need a token scope the user would not grant? Is an active check limited to targets the adopter owns? Is a wrapped tool's licence compatible with an open-source package that wraps it (calling a binary, as against linking or vendoring it)? Flag the checks that fail.
6. **Coverage.** What threat, incident class or widely used tool in the fork's part is missing and would change the answer? Search for it yourself before flagging it, and name what you found.
7. **Verdict and brief compliance.** Does the evidence support the fork verdict? Check the fixed opening, the closing sections the brief names, the "what the package would hold" entries each marked own or wrap, and a length of roughly 2 000 – 4 000 words.

## Output format (`docs/security-research/reviews/<file>`)

```
# Review — <file>
verdict: PASS | FAIL        (FAIL if any Must Fix)
Checks run 2026-12-21: <counts of repository citations checked, fetches, searches>
## Must Fix      (wrong facts, broken citations, a reopened decision, a check that cannot work as proposed, an unsupported verdict)
## Should Fix    (weak grounding, mislabelled statement kinds, coverage gaps)
## Nice to Have
Verified as stated: <the claims checked that hold>
```

Give each finding one line of claim, then the evidence (`path:line`, URL, or a command and its output), then the concrete change to make. Number the findings MF1, SF1, NtH1 and so on. Be terse. No praise.
