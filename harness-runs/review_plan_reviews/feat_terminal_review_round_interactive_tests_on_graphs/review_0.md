# Review plan meta-review — iteration 0

## Must Fix
1. **The rewrite of §1.6 leaves `<scripts_dir>` declared and unused** — refers to review finding #1, `finding_1.md`.
   In `plugin/instructions/autonomous_pause_and_ledger.md` the token `<scripts_dir>` stands in two places: its own row of `## Resolved values`, and the line "`bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact ledger-flip" in §1.6. Step 1 of the fix replaces the whole of §1.6 with a text that does not use the token, and no step touches the row. `harness-runs/lessons.md` → `## Agent prose` says: "Never declare a `## Resolved values` token the file's body does not use: drop the row". Its header gives an entry the force of a conventions rule. Confirmed by a grep for the token in the file and by reading the replacement text; the fix was not applied.
   **Class:** Wrong build
   **Failure:** If the implementer does step 1 of `finding_1.md` ("replace the whole of §1.6, its heading included"), then `autonomous_pause_and_ledger.md` declares `<scripts_dir>` in `## Resolved values` and no line of its body uses it, which the lessons ledger forbids.
   **Fix:** In `finding_1.md`, add a step that deletes the `<scripts_dir>` row from `## Resolved values` of `plugin/instructions/autonomous_pause_and_ledger.md`, and a verification line: `grep -n "<scripts_dir>" plugin/instructions/autonomous_pause_and_ledger.md` finds nothing.

## Should Fix
1. **A test comment keeps citing the paragraph the fix deletes** — refers to review finding #1, `finding_1.md`.
   Step 7 changes only the header of `cli/test/flow-walker-resume.test.mjs`. Further down, the comment "§1.6 → **Idempotency**: the second commit finds nothing staged." cites the **Idempotency:** paragraph, which the new §1.6 no longer has.
   **Fix:** In `finding_1.md`, extend step 7: the comment cites the exit list of §1.6, its **3** — "nothing to commit", instead of **Idempotency**.
2. **A second flow document keeps "its flip contract"** — refers to review finding #1, `finding_1.md`.
   Step 5 changes "the flip contract" in `plugin/docs/AUTONOMOUS_FLOW.md` alone. `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` says the same of the same file: "The ledger's schema, its flip contract and its resume algorithm are the pause-and-ledger instruction's".
   **Fix:** In `finding_1.md`, extend step 5 to that sentence, with the same wording.

## Nice to Have
1. **The fourth new suite keeps its own copy of the alias** — refers to review finding #3, `finding_3.md`.
   `devscene-flow-host/tests/test_terminal_round_tests_takeover.py` also defines `_Commit: TypeAlias = tuple[str, tuple[str, ...]]`. The fix puts that alias in `round_planning_run.py` as `CommitFiles` and imports it in the other three suites only.
   **Fix:** In `finding_3.md`, have this suite import `CommitFiles` too, and add it to the files the fix edits.
