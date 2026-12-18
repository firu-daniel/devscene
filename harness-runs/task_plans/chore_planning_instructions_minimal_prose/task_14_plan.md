### Task 14 — Bring the orchestration core's Phase E to the bar

**Goal:** Phase E carries a short procedure inside long explanations of past failures, permission mechanics and design choices. Keep the procedure, its facts and its edge cases. Cut the rest.

**Depends on:** Task 13, which owns the file above this phase. Task 15 owns Phase G onward.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: keep what the reader must do, the facts it needs, and every edge case. This phase has two readers: an orchestrator of this family, and one of the user-review family, which runs the section by reference.

**How to edit.** Apply the edits below and no other. Before each cut, run `git grep -n -F -e '<a distinctive part>' -- plugin cli devscene-flow-host devscene-run-report docs .claude`, ignoring dated records under `docs/*-research/`. The known copies are under **Targets**; a further plugin copy gets the same edit here too, recorded under **Deviations from plan:**. A file quoting the text as a literal keeps it in both places, recorded the same way. A test that pins it is a `blocker` naming the test.

**Literals that stay byte-identical:** every heading; every fenced block; `**Resolve the plugin root before you issue any command in this phase.**`, which the user-review fork cites; `MAX_QA_ROUNDS = 3`; `liveness unverified`; ``there is no `chore: add qa review for <branch>` ``, which `.claude/context/conventions.md` quotes; the subject `chore: Mark UI test N passing for <branch>`.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase E — QA testing`, and the token and binding rows named below
- Copies, each for the named blocks and rows alone: **FC** `plugin/instructions/user_review_fixes_instructions_core.md` → `## Phase QA`; **QT** `plugin/instructions/qa_test_instructions.md`, steps 2, 3 and 5; **FA** `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Override A`, its `<repo_root>` row and its closing list
- Statements about the E.1 credentials text, alone: **FS** `plugin/instructions/user_review_fixes_instructions_semi_autonomous.md`; `plugin/instructions/mode_contract.md`

**Work:**

- [ ] **Opening.** Merge the two skips into one paragraph: skip when `phases.qa` is not `true`, when the ledger seeded the entry skipped, or when `<ui_test_index>` is absent; go to Phase G; and report each in its own D.2 wording, never in another's. Keep that the gate is read from the recorded `phases:` line and never from the live configuration. FC → `## Phase QA` carries the same two paragraphs, opening `**The two skips have different provenances` and `Where this flow keeps a flow-progress ledger`: merge them there in the same words, with its own grounds. There the phase is skipped on the gate, on a seeded `R4`, or on the writer's `no_ui`, and never because the index is absent. In the blockquote, keep which names are bindings, that every other path resolves from the flow's own entry core, and that the two QA folders are resolved through it every time, never as a literal.
- [ ] **E.0, root and start.**
  - Plugin root: keep that the literal token is never issued; that the root is this file's own directory with `/instructions/<file>.md` removed; that a refused resolved call is a missing permission entry, reported through `<escalate>`; and that the root is never searched for. Cut the account of where tokens are substituted and of the cache layout.
  - Steps 1 and 2: keep the seed argument, `<qa_port>`, the failed-probe stop, the configured command with the port appended, in the background, that a start on another port is a missing strict-port flag, the PID and log path, reading the log with `tail` or `cat` through Bash and never the file tool, and the three-attempt retry. Keep one sentence forbidding a raw package-manager or binary start. QT's step 2 items 1 and 2 carry the same text: make the same cuts, keeping its own rule for a failed pre-start line. FA's bullet keeps only that the server starts through the configured `commands.devServer` string with `<qa_port>` appended, never by a raw command, as E.0 states.
  - The old raw-start paragraph held the last use of `<worktree_glob>` here and in QT: delete that row from both token tables. In QT, delete the `<app_dir>` row too if your cuts leave the token unused. Search the file for a token before deleting its row.
- [ ] **E.0, readiness and teardown.**
  - Step 3: keep the poll call, the timeout stop, that a `0` counts only while your own PID is alive, the bare `ps -p <pid>` graded by exit status, and the dead-PID route to step 2's retry. For a refused probe keep the order: read the step-2 log for a bind or exit error; with neither available, proceed, record `liveness unverified` and report it in D.2. Cut the reasons and the measured permission history. Make the same cuts in QT's step 2 item 3 and its refused-probe paragraph, keeping that flow's own ending: with neither route available, report it, stop and let the user decide.
  - Keep that the port is bound once for the phase, that the qa-tester alone picks and releases the QA user, and that teardown runs on a pass and on every halt, always with `<qa_port>`, because a portless call kills the human's own server. QT's teardown, its step 5, gets the same cuts.
- [ ] **E.1 and E.2.**
  - E.1: keep run only `[ ]` tests, the all-`[x]` exit with its teardown, one dispatch per test under the safety contract, and the mark-pass call with its idempotent exit 3. Reduce **Per-test clean starting state.** to the rule that a test depending on another's state declares it in its detail file. Reduce the credentials paragraph to: never read, check or pass them; absent or empty credentials return `blocked`, which is no stop. QT's step 3 paragraph `**Where `test_credentials` come from.**` gets the same reduction, keeping that each blocked test is relayed to the user.
  - E.1 then names no credentials file, because only the qa-tester reads it, under its own definition. Correct every sentence that says otherwise:
    - FC → `### QA.1+ Run the QA loop (Phase E, E.0–E.4)`: replace the parenthesis after `` `test_credentials` handling `` with `(Phase E.1)`.
    - `<repo_root>` row of the binding tables, `Used at` column. This file: the Phase E entry becomes ``(E.1, the mark-pass call's `<findings_file>`)``. FC: cut the QA.1+ entry and give the cited Phase E the same words.
    - FA: in the `<repo_root>` row, cut the credentials from the list of what resolves against the value, and the clause after the dash. In `## Override A`, cut `and credentials` and the `including the QA.1+ …` clause from the opening sentence, and the closing parenthesis of the bullet opening `**The QA credentials file is the qa-tester's to read.**` In the closing list's Setup bullet, cut ` / credentials` from the literals the two bindings rebase.
    - FS: in the `<repo_root>` row, cut the last sentence.
    - `mode_contract.md` → `## Binding vocabulary`, the `<repo_root>` row: cut `and the QA credentials file at `<qa_creds_path>``.
    - Delete the `<qa_creds_path>` token row from this file, FC, FA, FS and `mode_contract.md`, after a search of each shows no other use. QT keeps its row: its **Test scenarios** paragraph uses the token.
  - E.2: keep the four outcomes and their routes. In the merge step keep: build only from the indices this round's `FAIL` returns name; one entry per finding; fresh numbers `1..n`, the same in the entry, its heading and its group, with no token used twice; the pointer and the `_(layer: …)_` tag carried over unchanged; one readiness list. Cut the explanation of each.
- [ ] **E.3 and E.4.** E.3: cut the list of what the cited exceptions carry. E.4: keep the next round's folder and index, that only `[ ]` tests run again, that a full regression needs the boxes reset by hand, that blocked tests run again without adding a round, and the cap with its escalation. Cut the discussion of the trade-off and the second statement of the mark-pass call.

**Not copies, so left alone:** QT's steps 1 and 4 and its **No auto-skip** paragraph state what the supervised flow does differently. FC's QA.0 is that flow's own, and so is the rest of its QA.1+ beyond the credentials clause.

**Deviations from plan:**

- The merged opening keeps the words `skip Phase E entirely` and `do not fail`, because `plan_orchestration_instructions_autonomous.md` quotes them as the core's own.
- FC → `## Phase QA`: the merged paragraph joins the phase's opening gate line, as in the core. The sentence `Phase QA is skipped only when the writer returns …` and its parenthesis went with it, because the merged paragraph now carries that ground and *only* contradicted the other two.
- QT step 2's lead paragraph said the core states *why* the root is not discovered by globbing. The core now states only that the root is never searched for, so the pointer says that.
- **Assumption:** the refused-probe paragraph states that a readable log with no bind or exit error lets the flow go on to step 4. The old text only implied it; reversible by deleting one clause in the core and in QT.

**Verification:**

- `git grep -n -F -e 'The two skips have different provenances' -e 'Both halves of that spelling' -e 'one above the port a dev server takes by default' -- plugin` prints nothing.
- `git grep -n -F -e 'qa_creds_path' -- plugin/instructions` prints only `qa_test_instructions.md` and `plan_orchestration_instructions_autonomous.md`, whose uses Task 16 cuts. `git grep -n -F -e 'names the concrete gitignored source' -e 'where the QA credentials file lives' -- plugin` prints nothing.
- Every token declared in this file's and in QT's `## Resolved values` table appears in that file outside its own row. In FC, FA, FS and `mode_contract.md`, so does every token whose mention you cut and whose row stays.
- QT, read on its own, still says what to do when the port is taken, the probe is refused, the server died and the start fails.
- Every literal listed above is still present, and no fenced line changed.
- Read the section as the user-review orchestrator: every path it needs is still named by placeholder, never spelled out.
- Each of these still has one clear instruction: port taken, probe refused, server died, test blocked, test failed, every test already passed, third failing round.
