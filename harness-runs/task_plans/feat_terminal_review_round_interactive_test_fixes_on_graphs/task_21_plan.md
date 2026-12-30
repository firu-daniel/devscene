### Task 21 — Say in the flow documents who makes the fixes

**Goal:** Have the plugin's two flow documents say that the flow host drives a typed user-review round whole, the fixes of its interactive tests included, and cite neither instruction file that Task 22 deletes.

**Depends on:** Task 19, which leaves the session one part, stated in `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → `## The session's part`; Task 20, which removed §2.2 to §2.5, the pause steps of a session, from `plugin/instructions/autonomous_pause_and_ledger.md` and kept `### 1.7`.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`

**Work:**

- [ ] `AUTONOMOUS_FLOW.md`: every passage with an exception for the fixes of a failed round of a user-review round's interactive tests loses it. Where the graphs of a round are listed, `flows/user_review_interactive_test_fixes.graph.json` follows each failed test round, with a review in every layer, where a task run's graph has none. No autonomous flow has a fork any more, so the sentence that names the one unattended fork goes.
- [ ] The rows and citations of the two files: remove the table row of the observations module and name the autonomous fork no more in the row of the fixes core. Point the global kill switch at the flow host and the run driver, which honour it, and the improvement observations at `<state_dir>/improvement_observations/README.md` for the entry's format. No session notes anything; the paragraph on the session's notes and the one on its report go. What the document says is canonical in `autonomous_pause_and_ledger.md` matches what that file still holds.
- [ ] `AUTONOMOUS_FLOW_WHITEBOARD.md`: the same exception goes from its two passages, on who orchestrates and on how questions are asked.

**Verification:**

- `git grep -nE "user_review_fixes_instructions_autonomous|improvement_observations_instructions" -- plugin/docs` prints nothing.
- `git grep -nE "(outside|aside|but for) the fixes of a failed round|fixes of a failed round .*(aside|session)" -- plugin/docs` prints nothing.
