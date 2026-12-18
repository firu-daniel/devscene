### Task 7 — Cut the override blocks the autonomous forks share

**Goal:** The four autonomous forks repeat the same notes around their overrides: do not copy this into the core, this commit is one of a set, this is why a backoff cannot resume, this is which layer enforces the push ban. None changes what the orchestrator does. Cut each in every copy.

**Depends on:** Task 6. Task 1 already loosened the test that pinned one of these sentences.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: keep what the reader must do, the facts it needs, and every edge case.

**How to edit.** Apply the edits below and no other. Short names, all under `plugin/instructions/`: **OA** `plan_orchestration_instructions_autonomous.md`, **PA** `task_plan_writing_instructions_autonomous.md`, **FA** `user_review_fixes_instructions_autonomous.md`, **WA** `user_review_fix_plan_writing_instructions_autonomous.md`, **DA** `docs_orchestration_instructions_autonomous.md`. Before each cut, run `git grep -n -F -e '<a distinctive part>' -- plugin cli devscene-flow-host docs`, ignoring dated records under `docs/*-research/`. Another plugin copy gets the same edit here, recorded under **Deviations from plan:**. A file quoting the text as a literal keeps it in both places, recorded the same way. A test that pins it is a `blocker` naming the test.

### Targets

- OA, PA, FA, WA, DA
- `plugin/instructions/mode_contract.md`
- `plugin/commands/branch-start-docs-autonomous.md`, `branch-start-plan-autonomous.md`, `branch-start-user-review-fix-autonomous.md`

**Work:**

- [ ] **Scope and rationale notes, OA, PA, FA and WA.**
  - Cut every passage opening `**Autonomous fork only.**` (or `**Autonomous task fork only.**`, `**Autonomous user-review-fix fork only.**`) as far as it says the step exists nowhere in the core or the other forks, what those forks do instead, and not to propagate it. A sentence in the same paragraph that says what to run or when stays: the docs phase, observations, digest and run-summary overrides each have one.
  - Cut every closing sentence or `**Shared rationale.**` paragraph that calls the commit `one of the autonomous-fork commit points` (or `entry 12`, `entry 14`), and every sentence ending `cited under "Shared rationale" below — not restated here.`
  - In `mode_contract.md` → `### Sanctioned cross-fork anchors`, class (ii), first bullet, the clean-tree section is then cited by no sibling fork. Re-derive its citers with `git grep -n -F -e 'the clean-tree invariant' -- plugin cli/templates`, and name exactly those.
- [ ] **API-overload tail, OA, PA, FA, WA and DA.** End each `⚠️` passage at `never end the turn intending to continue after a backoff.`, cutting from `: with nothing pending,` to the end of the sentence. `autonomous_pause_and_ledger.md` §2.5 owns the reason.
- [ ] **The park, OA, PA, FA and WA.**
  - Cut the parenthesis or sentence saying the `clarifications/` directory is part of the tree `init` materializes, with its README, and that its files are machine-local. PA's `## Clarification channel` section, which owns that fact, keeps its own.
  - Cut the sentence or clause saying that ending the session is what makes the park free of dispatch cost. Keep `truly stop and yield — end the session` and `Do NOT spin, poll, sleep-loop, or re-dispatch`.
  - In PA, FA and WA, cut the clause saying that routing a STOP through the park would turn the operator's brake into a spurious park. Keep that neither binding reaches a STOP halt.
  - In PA, FA and WA, cut `Phase D's clarification digest is the one later step that reads it, and it quotes it verbatim into its committed record.` Keep the sentence before it byte for byte.
- [ ] **Hard boundary, OA, FA, DA and the three commands.** Cut the sentence opening `Two layers enforce`, and in OA the sentence before it. Keep the three prohibitions, where the flow ends, and the sentence after it.
- [ ] **`## Override B — global kill switch`, OA and FA.** Cut the bullet saying the watcher honors the switch, and the closing paragraph. In FA, keep its last sentence, that a STOP-file halt is never routed through `<escalate>`.

**Shared blocks kept, and who needs each sentence:**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| Self-pause: it is no `FAIL`, re-dispatch once at once and once after at most 60 s, self-pause on the third failure, the files to write, the `⚠️` prohibitions | An orchestrator that counts an overload as a failed review, retries for ever, or ends its turn waiting. |
| `Before Phase D, never open, quote or summarise a Phase G pair's …` | An orchestrator that resumes with a Phase G answer on disk and feeds it to a writer. |
| Hard boundary: never merge to or push a protected branch, never open a pull request | An orchestrator at the end of Phase D that ships the branch itself. |
| Override B: the switch's path, the session-start check, `Do NOT delete it` | An orchestrator in a run copy that looks for the switch in its own checkout, or clears it. |
| `### <commit_call>` subsection's four bullets, OA and FA | An orchestrator that calls the run copy's wrapper, puts a `$` in the call, undoes a commit after a failed push, or treats exit 3 as an error. |
| **The Phase G answer lookup.**, OA and FA | An orchestrator writing a Phase G park that leaves out the index path, so the resumed run never finds the answer. |

**Verification:**

- `git grep -n -F -e 'collectively keep the clean-tree' -e 'with nothing pending, the headless process exits' -e 'is the one later step that reads it' -e 'free of dispatch cost' -e "operator's brake" -e 'which is evaluated before any' -- plugin` prints nothing outside `autonomous_pause_and_ledger.md`.
- The sentence opening `Before Phase D, never open, quote or summarise a Phase G pair's` is still in PA, FA and WA, byte for byte.
- Every override still says when it fires and the command it issues.

**Deviations from plan:**

- The `mode_contract.md` citer grep also prints `improvement_observations_instructions.md`, a mention that names neither the clean-tree section's file nor its heading, so it is not listed as a citer. `autonomous-watcher.sh` no longer matches the grep and was dropped from the bullet.
- Three paragraphs cut whole (PA Override 4, WA Override 3, FA Override D) also held a sentence calling the override an analogue of another one; it went with the paragraph. FA's analogue sentences in Overrides E, H, I and J stay for Task 16.
- OA's clean-tree section still says `Each block back-references this section`, which these cuts make untrue. Left for Task 17, which replaces that section's closing paragraphs.
- `plugin/commands/branch-answer.md` step 3 also says the question and answer files are machine-local. Left as is: it is worded differently and points at the digest in its step 7.
