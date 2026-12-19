### Task 9 — Bring the autonomous fix-plan fork's commits, ledger and safety steps to the bar

**Goal:** Leave each override with when it fires, the call it issues and how to read the result. Cut the lists of paths the wrapper stages by itself, the reasons behind a commit point, and the arithmetic behind the cap.

**Depends on:** Task 3, which edited the opening of `## Override 4` and the pause sentence; Task 8, which owns everything above `## Override 3`.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. A sentence stays only if that agent would do something different without it.

**Literals that stay byte-identical:** every heading, `## Safety scaffolding (delta — the core states none)` included; every wrapper call; `MAX_TOTAL_DISPATCHES = 24`; the heartbeat form; the `PAUSED:` lines; the subject `chore: Fix plan <N> round <k> for <branch>`.

### Targets

- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] **`## Override 3`.** Keep the trigger, that it also runs on a zero-finding round, and what `--round <N>` takes. In **Active-round suffix.**, cut the example file names. Replace the staging list and the paragraph after it with: `The wrapper fixes the subject and the paths. A warning that it skipped an absent path is no failure.` Keep the call and the exit paragraph.
- [ ] **`## Override 4`.**
  - Creation: keep when it runs, which template, the three cases by comparing rounds, the commit call, that a same-round resume commits nothing, and what goes under `R0`. Cut the bold sentence on why the comparison matters and the remarks that the decision is unchanged.
  - Phase lines: state once, for a create and a re-seed alike: write the `## Run mode` block in the same write, from the configuration and this round's launch prompt as they stand now; seed `R4` `[-]` when `phases.qa` is `false` or `remote-skipped:` names `qa`. A same-round resume leaves the block alone. Keep the pointer to canonical-doc §1.3–§1.5 without `and none of them is restated here`.
  - Flips: `R0` unchanged. `R1`: when the core's convergence condition is met, a gate excluded by `phases.parity` counting as passed; never `[-]`. `R2`: after Override 3's commit, as the last act before the hand-off.
  - **Resume-from-ledger.**: keep its first sentence, less the clause on composing; cut the last.
- [ ] **`## Override 5` and `## Override 6`.** Override 5: open with ``The writer appends lessons to `<state_dir>/lessons.md` and commits nothing: commit them here.`` Keep the trigger, its place before any `<ask>` and before either gate, that a revision never triggers it, the call and the exits. Cut the reason paragraph and `**One owner.**`. Override 6: keep the trigger, `<k>` and `<N>`, the path list, the subject, the call and the exits.
- [ ] **`## Ask-vs-assume policy`.** ``Apply `${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy`. Record each assumption as a `> Assumption:` note in the fix-plan index `## Context`, and roll them up in the Done summary. When `phases.parity` is `true`, `<parity_vocabulary>` parity the writer cannot resolve from the run copy's own `<reference_impl>` is park-and-ask.``
- [ ] **`## Safety scaffolding`.** Cut the opening paragraph. Initialize: keep the command, on every entry, before the first dispatch; cut the rest. Keep the rule for a set. Number the five steps 1 to 5: today two of them are numbered 3. Cut the sentence that sizes the cap. Last paragraph: keep what a headless cap hit writes and that a manual one halts and tells the user.

**Kept without change, and who needs it:**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| The commit-mechanism sentence: the main checkout's wrapper, literal spelling, no `$` | An orchestrator whose call is refused, or which commits by hand. |
| The exit paragraph: exit 3 | A resumed orchestrator that takes `nothing to commit` for a failure. |
| The exit paragraph: 1, 2 and 4, never bypassing | An orchestrator that works around a protected-branch refusal, or gives up on a lock it may retry. |
| The exit paragraph: `index_sync`, best-effort push | An orchestrator that undoes a landed commit. |
| `task_plan_writing_instructions_autonomous.md` → `## Override 4`: its staging list, with `skipping an absent path with a warning`. Not a target. | A planning orchestrator honouring a pause: that file's Override 6 takes its path set from this list, where this fork's Override 6 carries its own. |
| Override 6's path list | An orchestrator honouring a pause, which must tell planning files from other changes (`autonomous_pause_and_ledger.md` §2.2). |
| STOP, PAUSE and counter steps, with the rule for a set | An orchestrator that stops between two gates of one set, clears the operator's file, or trusts a stale count. |
| The overload step, each sentence | An orchestrator that counts an overload as a failed round, retries for ever, or ends its turn waiting. |

**Where the cut facts live.** How the cap is sized, why the counter is reset, why the lessons ledger has its own commit: `docs/instruction-files.md` section 7. Why rounds are compared: the same document, section 4, and `autonomous_pause_and_ledger.md` §1.4. Which paths a kind stages: the artifact table in `cli/templates/scripts/lib/unit-commit-lib.sh`. Nobody needs the rest.

**Verification:**

- The five fenced or inline wrapper calls are unchanged in `git diff HEAD`.
- Every override still says when it fires, and every ledger entry `R0` to `R2` says when it flips.
- References to a numbered safety step elsewhere in this file point at the right number.
