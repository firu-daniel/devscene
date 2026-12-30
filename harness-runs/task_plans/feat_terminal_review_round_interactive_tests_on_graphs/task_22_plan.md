### Task 22 — Cut the fixes fork down to the fixes of a failed test round

**Goal:** `plugin/instructions/user_review_fixes_instructions_autonomous.md` tells the session how to have the findings of one failed test round fixed, with their layer reviews, and nothing the flow host does.

**Depends on:** Task 21: the calling command sends the session here with the absolute path of a `findings:` line, and expects it back after the last fix. Task 20, which lets this file drop the citation of the untrusted-data markers and the sentence that forbids opening a Phase G pair's answer.

### Targets

- `plugin/instructions/user_review_fixes_instructions_autonomous.md`

**Work:**

- [ ] The opening: run `### E.3 Fix loop` of `plan_orchestration_instructions_core.md`, under the user-review core's `## Setup`, `## Safety contract — applies before EVERY Agent dispatch` and `## What you must NOT do`, without the reset of the dispatch count in that Setup. From the `findings:` path, anew each time, come `<qa_review_path>` (repo-relative), `<qa_review_findings_dir>` (its folder) and `<qa_fix_findings_root>` (`<state_dir>/qa_review_point_reviews/<that folder's name>/`). When every entry is `[x]`, on entry too, in this order: the observations below, the report, the dispatch-additions record where one is owed, then return to the calling command. Do not run E.4. A halt or a pause with an entry open ends there.
- [ ] The bindings stay, `<per_unit_review>` `on` and the exact `<commit_call>` value with `--push` among them. `<escalate>` and `<ask>` lose the dev server and the reading of answered pairs: no step reads a pair, and every one stays where it is. The whole **On resume** paragraph goes, its sentence on a Phase G pair's answer included. The commits listed are each finding's `--unit review_item` and the dispatch-additions record.
- [ ] `## Override G` keeps its heading: the session edits no ledger entry; it resumes only at the list a `findings:` line of this session names, at its first `[ ]` entry; PAUSE and the self-pause on overload stay, less what they say of a tester.
- [ ] `## Override I` and `## The report for the user` keep their headings. The entries that stay are about the fixes: three or more layer reviews of one fix, a reviewer that changed nothing, a finding a layer review and the tester raised alike, a finding raised in three or more units, index-only commits, and a finding closed without a fix. They are derived after each test round's last fix over all lists of this user-review round, an entry already there being corrected in place. The entry on three or more rounds, blocked tests and the server's state go, since the flow host has them. The report holds only assumptions made in the fixes.
- [ ] `## What this file does NOT redefine` states these changes and no other. Keep the hard boundary, Overrides A, B and E.

**Verification:**

- `grep -nE "dev server|qa-tester|E\.[0-2]|ui_test_pass|ledger-flip|--entry" ` over the file shows no step for the session, only the two mentions of the tester's findings in `## Override I`.
- Every heading `docs/instruction-files.md` or `plugin/docs/AUTONOMOUS_FLOW.md` cites in this file still exists: `grep -rn "user_review_fixes_instructions_autonomous.md" docs plugin`.
- Each binding the two cores declare has a value.

**Deviations from plan:**

- **Assumption:** The opening says that the `phases.qa` gate is met whenever a `findings:` line names a list. Row `E.3` of the unit loop tells its reader to skip the row unless the live configuration has `phases.qa` on. The core's rule to read that gate from the ledger instead sits in its Phase QA, which this fork no longer runs. A session that skipped would return with open entries and be handed the same list again. Reversible: one sentence.
- **Assumption:** The opening keeps the `QA` heartbeat tag, which also came from the core's Phase QA. Reversible: one sentence.
- **Assumption:** Under `## Override I`, a derived entry is also taken out when its condition no longer holds. The entries are now derived again after each failed test round, so "the layer review changed nothing" can become untrue later in the same user-review round. Reversible: one clause.
