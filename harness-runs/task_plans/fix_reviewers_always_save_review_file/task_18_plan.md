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

- [ ] `improvement_observations_instructions.md`: in the round-count rule, a per-unit layer review, a meta-review and a plan gate outside a round count only the files that carry a `## Must Fix` heading; a file without one is a pass and is not a round. Cite `${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md` → `## A file with no finding` for why the heading decides it; that module's roster lists this file, so the citation is required. The test is a heading read, inside the narrow exception the file already grants. The net-new / re-raised diff compares consecutive counted files. Plan rounds keep the rule the fork states for them (distinct round indices, a failed round read off its `verdict:` line).
- [ ] The same module, where it describes the **round-suffixed folder** shape: state once which round folder counts. A failed round's folder holds the one merged index; a round that passed may leave a folder of per-test files with no merged index, and that folder is not a failing round and is not counted. Word it without either fork's paths. This is the rule's only statement: both forks already take their counting method from this module, and neither may take a rule from the other.
- [ ] `## Override I` (b) in the task fork: the two meta folders hold a file per meta-review, passed or failed. Remove *"which misattributes a round that passed clean on its first dispatch and wrote nothing"*, keeping the rule that the test reads only the index path. Its `<qa_review_findings_dir>` sentence no longer says each round's folder holds exactly one merged index; it names `<qa_review_path>` as the merged index and points at `improvement_observations_instructions.md`'s round-suffixed-folder text for which folders count.
- [ ] The user-review fork's **QA rounds** bullet points at the same text in `improvement_observations_instructions.md` for which folders count, and does not cite the task fork. Its limit to the round folders this cycle created stays.
- [ ] The three sentences in the two flow documents that say a ledger entry flips on *"the clean pass where it correctly produces none"*: a clean review commits its index, so its artifact is always there; keep the sentence true for a phase that produces none. Where either document says what makes a review of the implemented branch fail, it says any finding does: Must Fix, Should Fix or Nice to Have. Neither document names `review_files.md`: they are not on that module's roster.

**Verification:**

- `git grep -nE "correctly produces none|on its first dispatch and wrote nothing" -- plugin/docs plugin/instructions` shows no sentence that applies to a review.
- `git grep -n "review_files.md" -- plugin/instructions/improvement_observations_instructions.md` shows the citation, and `git grep -n "review_files.md" -- plugin/docs plugin/instructions/user_review_fixes_instructions_autonomous.md` returns no hit.
- The rule for which QA round folder counts is stated in `improvement_observations_instructions.md` alone, and the user-review fork gains no citation of the task fork.
- The thresholds (≥3 rounds, ≥3 units, ≥70%) are unchanged.
- Walk one case through the text: layer A `FAIL`, layer A `PASS`, layer B `PASS` in one `item_<N>/` folder counts one round.

**Deviations from plan:**

- The narrow read exception's axis 2 barred any findings read before a threshold fired, which the `## Must Fix` heading test would break. It now admits that one test, only on a unit whose saved rounds already number at least three by path.
- Neither flow document states what makes a review of the implemented branch fail, so that part of the last Work bullet changed no sentence.
- **Assumption:** a suffixed review index whose readiness list holds no entry is not counted as a round either. The plan names only the `## Must Fix` test, but a clean branch review now saves such an index and the goal is to count failed reviews. Reversible: one sentence in the round-count rule.
- **Assumption:** the instruction-file counts in `AUTONOMOUS_FLOW_WHITEBOARD.md` were raised by one, because Task 5 added `review_files.md`. Reversible: three number words.
