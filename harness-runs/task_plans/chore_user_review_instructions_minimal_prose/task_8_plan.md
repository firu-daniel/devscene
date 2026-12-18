### Task 8 — Bring the autonomous fix-plan fork's bindings, reroute and resume cases to the bar

**Goal:** The reader is an unattended session, often a resumed one. Leave it the binding values, when to park, and one clear instruction per resume case.

**Depends on:** Tasks 2 and 3, which edited shared sentences in this file and in the command below; Task 5, after which the core declares no `<app_root>`. Task 9 owns this file from `## Override 3` on.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. A sentence stays only if that agent would do something different without it.

**Literals that stay byte-identical:** every heading; the case labels `(a)` to `(d)`, because other files cite `Override 2(a)`; the `PARKED:` line; the `<MAIN_REPO>` row; the one citation of `untrusted_input.md` → `## The markers`; the backticked origins in case (a); the sentence opening `Before Phase D, never open, quote or summarise a Phase G pair's`.

### Targets

- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`
- `plugin/commands/branch-start-user-review-fix-autonomous.md`, for the clauses that name this fork's `<app_root>`

**Work:**

- [ ] **Tables.**
  - `<repo_root>` token row: replace the clause about `$REPO_ROOT` with `spelled as the literal path it resolves to in the wrapper invocations below`. `<parity_vocabulary>` row: end it at ``Read **only** when `phases.parity` is `true`.`` Cut the `<app_dir>` row and the `<app_root>` binding row.
  - `<escalate>` and `<ask>`: change nothing. `<existing_artifact_decision>`: ``The cases of `## Override 2 — resumability` below. Never ask.`` `<repo_root>` binding: ``The current run copy's root, resolved as `## Resolved values` above states. Leave the core's relative `<state_dir>/…` paths as written.``
  - In the command: say that `<app_root>` goes to the fix-implementation fork alone, in the `<app_dir>` row, in step 1 and in step 6's list of this fork's bindings.
- [ ] **The reroute.** Keep what triggers each binding, as the two lists stand, and that the ask-vs-assume policy is applied first. Make the channel paragraph one sentence naming the file pair and its owner section. In the headless bullet, keep what the question file names, the `PARKED:` line, ending the session and the ban on polling. In the manual bullet, cut the comparison with a supervised flow. Cut the paragraph on the missing review file, which the trigger list already covers. Keep from the last paragraph: ``**Neither binding reaches a `STOP`-file halt.** The `MAX_TOTAL_DISPATCHES` cap hit does go through `<escalate>`.``
- [ ] **`### <terminal_handoff>`.** First bullet: keep the convergence condition as a pointer to the core's `## Convergence`, the summary's items, and `fall straight through to fix implementation in the same session; do not pause or ask`. Cut the parenthesis on the fused command. Cut the second bullet, on how feedback arrives. Third bullet: ``**Entered from the core's step 4 stop outcome** (case (b) below): fall through the same way.``
- [ ] **`## Override 2`, opening and case (a).** Opening: decide without asking, from the pending answers, the active round's index, `R1` and, in case (d), the round-file and note names; take the first that applies of (a), (b), (d), (c). Cut the comparison with the planning fork. Case (a), as a short list: the trigger; which origins count as this phase's; append each question file and its answer, between the markers, through the core's step 11; never restart and never re-ask. Then each exclusion with its test: a Phase `A`/`QA`/`D` or Phase `G` origin, where `Phase G architecture-reviewer gate` is never this phase's `architecture-reviewer gate`; a screen park. When only excluded pairs are pending, this case does not fire.
- [ ] **`## Override 2`, the other cases.** (b): the trigger and the skip; cut the sentence on what a first draft carries. (c): the fresh run, and that a round-2 review beside a round-1 plan is case (c). (d): resume at the core's step 7, never rewriting or skipping; how to set `fix_round` and `cap_base`; dispatch the whole set, never only the missing gate, each gate replacing its own file. Cut the comparison with the walker and the reason for the whole-set rule. Keep the closing paragraph on every resume.

**Kept without change, and who needs it:**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| Lead-in, `<scripts_dir>`, `<state_dir>` and `<MAIN_REPO>` rows | An unattended orchestrator that cannot place a `<…>` name, or calls the run copy's wrapper. |
| `One row per binding declared in …` | An orchestrator that meets a binding in the core and does not know this table holds it. |
| `Both bindings resolve to the **same** file-based channel` | An orchestrator that looks for a second channel for questions. |
| `Before Phase D, never open …` | A resumed orchestrator that feeds a Phase G answer to the fix-plan writer. |
| `**This holds for every resume**`, with `R1` alone | A session resumed after a pause that finds a committed index and skips the gates. |

**Where the cut facts live.** Why a resumed round restarts whole, and why the counters are apart: `docs/converging-plan-reviews.md`. That this section and the planning fork's move together: `docs/instruction-files.md` section 2. What the watcher does with a park: `docs/watcher.md`. Nobody needs the rest.

**Verification:**

- Each of these resumes has one clear instruction: answers pending from this phase; from a later phase only; from the screen only; `R1` done; a draft with `R1` open; a new round beside an old plan; nothing on disk.
- The fork binds every binding the core declares, and no other.
- A search of the fork for `<app_root>`, `<app_dir>` and `$REPO_ROOT` prints nothing, and the command no longer says that both forks take `<app_root>`.
