### 1. Spell the round engine command with its plugin prefix in the watcher guide

**Site:** `docs/watcher.md` — the list item opening "**A round whose driver could not start is an engine session's.**", at "one engine session of `/branch-start-user-review-fix-autonomous` runs the round" (line 328 as a hint).

**Failing test:** none — gate 6d, plugin command spellings carry the prefix (`scripts/check-command-spelling.sh`)

**Class:** Broken contract

**Failure:** If gate 6d scans `docs/watcher.md`, then it exits 1 with "check-command-spelling: docs/watcher.md:328 — bare command spelling; write /devscene:<name>".

**From the log:**

```
  FAIL  6d plugin command spellings carry the prefix (exit 1, 6 s)
        check-command-spelling: docs/watcher.md:328 — bare command spelling; write /devscene:<name>
```

**Diagnosis:** The check requires every plugin command in prose to be written `/devscene:<name>`. This sentence uses the bare form, and no entry in the script's `EXEMPTIONS` covers it. The exempt entries for `docs/watcher.md` cover only the rows of its inbox-file table, which record the watcher's literal first-message strings. This sentence only names the command, so it takes the prefix rather than an exemption.

**Fix:**

- [ ] In that sentence of `docs/watcher.md`, replace `/branch-start-user-review-fix-autonomous` with `/devscene:branch-start-user-review-fix-autonomous`.
- [ ] Leave the file's other occurrences of the bare name as they are: the gate did not report them, and the exemption for the inbox-file table matches its row's exact text.
- [ ] Do not edit `scripts/check-command-spelling.sh`.
