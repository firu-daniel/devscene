### Task 18 — Keep the round counts and the flow documents true now that a pass saves a file

**Goal:** The improvement-observations counts still measure failed reviews, not saved files, and the plugin's flow documents no longer say a clean review leaves no artifact.

**Depends on:** Task 17, which edits another section of `plan_orchestration_instructions_autonomous.md`; Task 5 — `plugin/instructions/review_files.md` (a severity heading appears only when an item sits under it, so a file with no `## Must Fix` heading is a pass where a review fails on a Must Fix only); Task 16 — a clean QA round leaves per-test files and no merged index.

**The defect this prevents.** **Convergence churn** fires at three or more review rounds and counts a unit's `review_<i>.md` files. Every layer review and meta-review now saves a file on `PASS`, so a two-layer unit that passed after one fix would reach the threshold.

### Targets

- `plugin/instructions/improvement_observations_instructions.md`
- `plugin/instructions/plan_orchestration_instructions_autonomous.md` — `## Override I` only.
- `plugin/instructions/user_review_fixes_instructions_autonomous.md` — its round-source list only.
- `plugin/docs/AUTONOMOUS_FLOW.md`, `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`

**Work:**

- [ ] `improvement_observations_instructions.md`: in the round-count rule, a per-unit layer review, a meta-review and a plan gate outside a round count only the files that carry a `## Must Fix` heading; a file without one is a pass and is not a round. The test is a heading read, inside the narrow exception the file already grants. The net-new / re-raised diff compares consecutive counted files. Plan rounds keep the rule the fork states for them (distinct round indices, a failed round read off its `verdict:` line).
- [ ] `## Override I` (b) in the task fork: the two meta folders hold a file per meta-review, passed or failed. Remove *"which misattributes a round that passed clean on its first dispatch and wrote nothing"*, keeping the rule that the test reads only the index path. A QA round is a sibling round folder that holds a merged `qa_review_<iteration>.md`: a round whose tests all passed has a folder and no merged index, and is not a failing round.
- [ ] The user-review fork's **QA rounds** bullet: the same test for a counted round folder, by pointer where the task fork already states it.
- [ ] The three sentences in the two flow documents that say a ledger entry flips on *"the clean pass where it correctly produces none"*: a clean review commits its index, so its artifact is always there; keep the sentence true for a phase that produces none. Where either document says what makes the end-of-branch reviews fail, it agrees with `review_files.md` → `## The verdict`.

**Verification:**

- `git grep -nE "correctly produces none|on its first dispatch and wrote nothing" -- plugin/docs plugin/instructions` shows no sentence that applies to a review.
- The thresholds (≥3 rounds, ≥3 units, ≥70%) are unchanged.
- Walk one case through the text: layer A `FAIL`, layer A `PASS`, layer B `PASS` in one `item_<N>/` folder counts one round.
