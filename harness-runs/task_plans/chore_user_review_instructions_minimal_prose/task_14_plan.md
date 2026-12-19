### Task 14 — Bring the autonomous fixes fork's ledger and Phase D overrides to the bar

**Goal:** Leave each flip with its condition and each Phase D step with its place, its inputs and its call. Cut the reasons, the naming history and the second statements.

**Depends on:** Task 13, which edited the first half of this file, and Task 3, which edited the openings of Overrides G and H.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. A sentence stays only if that agent would do something different without it.

**Literals that stay byte-identical:** every heading, because `plan_orchestration_instructions_autonomous.md` cites several with their `(autonomous fork only)` ending; both wrapper calls; the `PAUSED:` lines; the two `📋` bullets; Override K's replacement line; the entry ids.

### Targets

- `plugin/instructions/user_review_fixes_instructions_autonomous.md`

**Work:**

- [ ] **`## Override G`, the flips.**
  - Cut the parenthesis on why the override is named `G`.
  - `R3`: keep the condition and the zero-finding case.
  - `R4`: keep the outcomes that flip it, and ``Never flip an `R4` seeded `[-]`, in either direction.`` Cut the grounds for the seed and why nothing is recorded.
  - `RG`: keep the condition, that an escalation leaves it `[ ]`, and that a resume re-enters Phase G. Cut the quoted ledger text.
  - `R5`: as an ordered list: Override D's commit, the dispatch-additions record, Override I, Override J, canonical-doc `### 1.8`'s completion check over `R1`–`R4` and `RG`, then the flip, then the Done summary. Where the check fails, leave `R5` `[ ]`, emit no Done summary, and halt through the core's `## Stop conditions` entry.
- [ ] **`## Override G`, resume and pause.** **Resume-from-ledger.**: apply canonical-doc §1.7; go to the first `[ ]` `## Fixing` entry; skip every `[x]` and `[-]` phase; within a phase, resume from its own index. Cut the two parentheses. **Honoring a PAUSE.**: keep the place of the check and the steps; cut the sentence on flips being no dispatches. **Self-pause**: change nothing.
- [ ] **`## Override J` and `## Override K`.** J: change nothing. K: keep the condition, the replacement line, and that `remote-skipped: none` or no such line leaves the core's bullet in force. Cut the last paragraph's other sentences.
- [ ] **`## Override L`.** Cut the first paragraph. Trigger: commit right after the writer of QA.0 step 2 returns carrying `ui_test_index`, on `returned` **or** on `questions`, and before acting on anything else in that return; not on `no_ui`. Keep the call, issued once, alone; that a writer naming other paths than `<ui_test_index>` and `<ui_test_files_dir>` is a `<escalate>`; that exit 3 is normal, on a resume too; and the pointer for any other exit. Cut the reasons.

**Kept without change, and who needs it:**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| The flip call and `<entry-id>` | An orchestrator whose call is refused, or ticks another entry. |
| `The phase's dispatch-additions record precedes its flip.` | One that flips first and loses the record at a pause. |
| Self-pause, each sentence | One that counts an overload as a failed review, waits for a clean tree that cannot come, or trusts a verdict that was never committed. |
| Override H: the gate, the place, best-effort, no ledger entry | One that runs docs with the phase off, stops on a docs failure, or looks for an entry to flip. |
| Override I: each value and root, and the cap's source | The orchestrator at the observations step, which takes these inputs from its fork (`improvement_observations_instructions.md`). |
| Override I: the place before `R5`, and never rewriting an earlier block | A resumed one that skips the write for good, or drops another session's entries. |
| Override I: the findings-read exception | One that counts rounds without it and breaks the path-only rule, or skips the count. |
| Override J, each bullet | One that repeats an answer already in the digest, or blocks on a failed write. |
| `## What this file does NOT redefine` | One that reads the core's rules as unchanged and skips the PAUSE check, or applies its findings rule at Phase D. |

**Where the cut facts live.** Why override letters skip, and why the augment is committed first: `docs/instruction-files.md` section 7. What seeds a `[-]`: `autonomous_pause_and_ledger.md` §1.3 and §1.4. That flips are no dispatches: the same file, section 3. Nobody needs the rest.

**Verification:**

- `RG` is in the completion check's list, as canonical-doc `### 1.8` covers every entry but the last.
- Both wrapper calls, the `PAUSED:` lines and the `📋` bullets are unchanged in `git diff HEAD`.
- A session resumed at each of `R3`, `R4`, `RG` and `R5` can tell from this file what it runs first.

**Deviations from plan:**

- **Resume-from-ledger.** names the index of Phase A and of Phase QA, and says that a resume at `R5` runs Phase D from its start. The plan asked only for "resume from its own index", but Phase D has no index, so the last verification bullet could not be met for `R5`. Override H already says that a resume before the `R5` flip runs the docs phase again.
