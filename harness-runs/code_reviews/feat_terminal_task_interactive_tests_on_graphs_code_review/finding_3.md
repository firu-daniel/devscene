### 3. The agreement suite cites `## Override G` for text this branch removed from it

**File:** `devscene-flow-host/tests/test_terminal_tests_agreement.py` (the module docstring) — "as it reads\n  while the session itself ticks `E`" (the quoted text spans two lines)

The docstring says that every expected value is written from, among others, `## Override G` of `plugin/instructions/plan_orchestration_instructions_autonomous.md` "as it reads while the session itself ticks `E`". This branch rewrote that section: it now says that every ledger entry is the flow host's, `E` included, and that the session must never edit that file. A reader who checks the suite's literals for the tick of `E` against the cited section finds the opposite rule, and nothing tells them to look in the file's history.

**Fix:** replace the clause so that it names the history:

```
  `## Override G` of `plugin/instructions/plan_orchestration_instructions_autonomous.md` as that
  file's history holds it from when the session itself ticked `E`, and from the commit-message
  policy. None is taken from the output of the code under test.
```

Keep the rest of the bullet as it is, and keep each line within 100 characters.
