### Task 14 — Bring the orchestration core's Phase E to the bar

**Goal:** Phase E carries a short procedure inside long explanations of past failures, permission mechanics and design choices. Keep the procedure, its facts and its edge cases. Cut the rest.

**Depends on:** Task 13, which owns the file above this phase. Task 15 owns Phase G onward.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: keep what the reader must do, the facts it needs, and every edge case. This phase has two readers: an orchestrator of this family, and one of the user-review family, which runs the section by reference.

**How to edit.** Apply the edits below and no other. Before each cut, run `git grep -n -F -e '<a distinctive part>' -- plugin cli devscene-flow-host devscene-run-report docs .claude`, ignoring dated records under `docs/*-research/`. Another plugin copy gets the same edit here, recorded under **Deviations from plan:**. A file quoting the text as a literal keeps it in both places, recorded the same way. A test that pins it is a `blocker` naming the test.

**Literals that stay byte-identical:** every heading; every fenced block; `**Resolve the plugin root before you issue any command in this phase.**`, which the user-review fork cites; `MAX_QA_ROUNDS = 3`; `liveness unverified`; ``there is no `chore: add qa review for <branch>` ``, which `.claude/context/conventions.md` quotes; the subject `chore: Mark UI test N passing for <branch>`.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase E — QA testing`

**Work:**

- [ ] **Opening.** Merge the two skips into one paragraph: skip when `phases.qa` is not `true`, when the ledger seeded the entry skipped, or when `<ui_test_index>` is absent; go to Phase G; and report each in its own D.2 wording, never in another's. Keep that the gate is read from the recorded `phases:` line and never from the live configuration. In the blockquote, keep which names are bindings, that every other path resolves from the flow's own entry core, and that the two QA folders are resolved through it every time, never as a literal.
- [ ] **E.0, root and start.**
  - Plugin root: keep that the literal token is never issued; that the root is this file's own directory with `/instructions/<file>.md` removed; that a refused resolved call is a missing permission entry, reported through `<escalate>`; and that the root is never searched for. Cut the account of where tokens are substituted and of the cache layout.
  - Steps 1 and 2: keep the seed argument, `<qa_port>`, the failed-probe stop, the configured command with the port appended, in the background, that a start on another port is a missing strict-port flag, the PID and log path, reading the log with `tail` or `cat` through Bash and never the file tool, and the three-attempt retry. Keep one sentence forbidding a raw package-manager or binary start.
- [ ] **E.0, readiness and teardown.**
  - Step 3: keep the poll call, the timeout stop, that a `0` counts only while your own PID is alive, the bare `ps -p <pid>` graded by exit status, and the dead-PID route to step 2's retry. For a refused probe keep the order: read the step-2 log for a bind or exit error; with neither available, proceed, record `liveness unverified` and report it in D.2. Cut the reasons and the measured permission history.
  - Keep that the port is bound once for the phase, that the qa-tester alone picks and releases the QA user, and that teardown runs on a pass and on every halt, always with `<qa_port>`, because a portless call kills the human's own server.
- [ ] **E.1 and E.2.**
  - E.1: keep run only `[ ]` tests, the all-`[x]` exit with its teardown, one dispatch per test under the safety contract, and the mark-pass call with its idempotent exit 3. Reduce **Per-test clean starting state.** to the rule that a test depending on another's state declares it in its detail file. Reduce the credentials paragraph to: never read, check or pass them; absent or empty credentials return `blocked`, which is no stop.
  - E.2: keep the four outcomes and their routes. In the merge step keep: build only from the indices this round's `FAIL` returns name; one entry per finding; fresh numbers `1..n`, the same in the entry, its heading and its group, with no token used twice; the pointer and the `_(layer: …)_` tag carried over unchanged; one readiness list. Cut the explanation of each.
- [ ] **E.3 and E.4.** E.3: cut the list of what the cited exceptions carry. E.4: keep the next round's folder and index, that only `[ ]` tests run again, that a full regression needs the boxes reset by hand, that blocked tests run again without adding a round, and the cap with its escalation. Cut the discussion of the trade-off and the second statement of the mark-pass call.

**Verification:**

- Every literal listed above is still present, and no fenced line changed.
- Read the section as the user-review orchestrator: every path it needs is still named by placeholder, never spelled out.
- Each of these still has one clear instruction: port taken, probe refused, server died, test blocked, test failed, every test already passed, third failing round.
