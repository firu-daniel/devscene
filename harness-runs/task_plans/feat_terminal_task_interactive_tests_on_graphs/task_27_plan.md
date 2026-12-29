### Task 27 — Cut the orchestration fork down to the fixes

**Goal:** `plan_orchestration_instructions_autonomous.md` holds what the session of a typed task run does itself, the fixes of one failed round of interactive tests, and nothing the flow host now does.

**What is the flow host's now:** the dev server; picking, dispatching and reading each tester; committing a pass; the merged list and its commit; the round count and the question after a third failed round; the flip of `E`; the notes on blocked tests, an unchecked server and three or more rounds.

**What stays the session's:** row `E.3` of the unit loop over the list the `findings:` line names, one commit per finding; the notes on what went wrong in the fixes, a finding closed without a fix included; the dispatch-additions record of the fixes.

**Depends on:** Task 26, whose command step 6 sends the session here with that path.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md`

**Work:**

- [ ] The opening and the scope: run the core's `### E.3 Fix loop` alone, and return to the calling command when every entry of the list is `[x]`. `<qa_review_path>` is the path of the `findings:` line, `<qa_review_findings_dir>` its folder, and `<qa_fix_findings_root>` carries the same round suffix. The fork still gives every binding the core declares a value.
- [ ] `<escalate>`: no dev server to tear down. The workflow park point and the rule on a parked run's pairs stay. Remove `## Override A`'s rule on the QA user.
- [ ] `## Override G`: the session flips no entry. Resume: `next: E` with a `findings:` line names the list, whose first `[ ]` entry is the next fix. Honouring STOP, PAUSE and the self-pause on an API overload stay, for the fixes' own dispatches. Remove the flip, its conditions and the cap on failed rounds.
- [ ] `## Override I`: notes on the fixes alone, in the same file and with the same rules on adding. The entries for findings closed without a fix are added after the round's last fix, before the return. Then the dispatch-additions record, where one is owed.
- [ ] `## Autonomous-fork commit points`: the session's points in a task run are its fix commits and that record; everything else is the flow host's. The user-review list stays byte for byte. `## What this file does NOT redefine` fits the new scope.

**Verification:**

- `docs/instruction-files.md` → `### Sanctioned cross-fork anchors` lists the anchors other files cite here. Each still resolves: find the citers with the four sweeps that section gives.
- `grep -n "qa-tester\|dev server\|flip" plugin/instructions/plan_orchestration_instructions_autonomous.md` shows no step of the session's.
- The semi-autonomous fork and the user-review fork are not edited, and neither cites text removed here.

**Deviations from plan:**

- Plan bound `<qa_review_path>` to the path of the `findings:` line. The flow host prints it absolute, and `commit-on-branch.sh` refuses an absolute `--plan`, so the binding is that path with its leading `<repo_root>/` removed.
- `## Override I`'s **Narrow findings-read exception** is removed with the three-rounds entry: the entry on a finding closed without a fix reads commits and readiness lists alone.
