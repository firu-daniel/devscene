### Task 12 — Make the autonomous task fork's Done summary the run summary file

**Goal:** In the autonomous task fork, the Done summary becomes the task-run section that `run-summary.sh write` writes to `<state_dir>/run_summaries/<branch>.md`, committed on the branch. The session adds only what it witnessed itself and the script cannot read: the gate runs it saw go uncollected, and the dev-server teardown. The same fork also records the Phase B and C2 reviewers' reports through the run reports module. Override K's headless-QA wording is retired, because the script's QA line and owed-before-merge line now carry it.

**Depends on:**

- **Task 1.** `commit-on-branch.sh` gains two kinds. `--artifact run-summary` commits only `<state_dir>/run_summaries/<branch>.md`, subject `chore: Add run summary for <branch>`. `--artifact run-reports` commits only `<state_dir>/run_summaries/<branch>_reports.json`. Both exit 3 when unchanged.
- **Task 10.** `bash <scripts_dir>/run-summary.sh write <branch>`:
  - exit `0` prints `written: <path>` or `unchanged: <path>` on its first stdout line, then the task-run section verbatim, opening `## Task run`;
  - exits `1` and `2` each print one `run-summary: <cause>` stderr line;
  - the section holds the Outcome, the twelve Phases lines, To check in your review (assumptions, dispositioned units, the `📌 Dispatch additions:` line), Owed before branch merge (manual setup, the `/devscene:branch-qa-test <branch>` line when QA was skipped headless, dispositioned units, unpushed commits) and Owed after branch merge (corpus staleness);
  - a second `write` for the same run adds nothing and prints `unchanged:` with the same section.
- **Task 11.** It adds `${CLAUDE_PLUGIN_ROOT}/instructions/run_reports.md` → `## Recording a report`, whose roster already names this fork. The core's `### B.1` and `### C2.1` now say a reviewer's `corpus_staleness` never parks and is held for D.2.

**Where this layer stops.** This task edits only `plan_orchestration_instructions_autonomous.md`.

- The core's `### D.2 Done summary` bullet list stays as it is. The semi-autonomous fork, which keeps no ledger, still uses it, and this fork replaces it.
- The user-review fork's own `Override K`, in `user_review_fixes_instructions_autonomous.md`, is not this branch's work.
- The plugin's flow documents are Task 13's, and `docs/remote-execution.md`'s sentence about Override K is Task 15's.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md`

**Work:**

- [ ] Add `## Override L — the run summary file (autonomous fork only)` after `## Override J`. It replaces the core's `### D.2 Done summary` bullet list for this fork. After the core's `### 1.8` completion check has passed and `D` is flipped, it runs in this order:
  1. Issue `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact run-reports --push` once, alone. This carries a record an earlier refused commit left uncommitted. Exit 3 is normal, and any other exit is logged.
  2. Run `bash <scripts_dir>/run-summary.sh write <branch>` as one plain foreground command.
  3. On exit `0`, issue `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact run-summary --push` once, alone. It is best-effort, never a gate: exit 3 is the normal outcome of a re-entered session, and exit 1 or 2 is logged and named in the Done summary.
  4. **The Done summary** is the section the script printed, verbatim, then three more things:
     - the gate runs this session saw go uncollected, worded as the core's `### D.2 Done summary` → **Run gates** bullet words its `; gate runs not collected: …` clause, `none observed` included, with the same rule for a session that re-entered;
     - the confirmation that the dev server started in Phase E has been torn down, or that Phase E started none;
     - the commit outcome when step 3 did not land.

     Then close with `<next_step_note>`, and stop.
  5. **When the script exits non-zero**, the file is not written. Emit the core's `### D.2 Done summary` bullets instead, preceded by one line naming the failure and quoting its stderr line.

  Use every placeholder exactly as this fork's `## Resolved values` and the core's `## Setup` resolve them, and spell commands with no `$`, per the `<commit_call>` subsection.
- [ ] Record the reviewers' reports. In Override L, or in its own short paragraph that Override L's heading covers, state that after every `branch-reviewer` return of Phase B (B.1, a B.2 re-dispatch, an answer re-dispatch) and every `skeptic-reviewer` return of Phase C2, this fork applies `${CLAUDE_PLUGIN_ROOT}/instructions/run_reports.md` → `## Recording a report`. Cite it and restate none of it. State that on the script-driven path the run driver records them, so the session's step applies only to returns this session received.
- [ ] Retire `## Override K — headless QA skip (autonomous fork only)`. Replace its body with one paragraph: under Override L the run summary's QA phase line and its owed-before-merge `/devscene:branch-qa-test <branch>` line carry the headless skip, from the ledger's recorded `remote-skipped:` line, and this fork words nothing itself. Keep the heading, so `docs/remote-execution.md`'s citation still resolves until Task 15 rewrites it. Then update the opening paragraph's list of what the fork adds, which today names "the headless QA skip's Done-summary arm (K)", and `## What this file does NOT redefine`'s Phases bullet, which names Override K's replacement of D.2's QA bullet. Both now name Override L's replacement of D.2's bullet list.
- [ ] Repoint the Done-summary sentences of Overrides I and J:
  - Override I's corpus-staleness bullet: *"Its Done-summary bullet is the **core's** …"* now names Override L's run summary, Owed after branch merge.
  - Its dispositioned-units **Hand-over** sentence: under Override L the script reads the dispositions from the branch's commit bodies itself, so the hand-over is to the core's D.2 only on Override L's fallback arm.
  - Override I's and J's **D.2 Done summary** bullets (`📋 …`): under Override L the run summary's Improvement observations and Clarification digest phase lines replace them, and the `📋` bullets are emitted only on Override L's fallback arm.
- [ ] In `## Autonomous-fork commit points — the clean-tree invariant (single source of truth)`:
  - append entry 20, the run reports record: the Phase B/C2 record steps and Override L's step 1;
  - append entry 21, the run summary: Override L's step 3, best-effort, never a gate, exit 3 normal on re-entry, fired after the `D` flip, so it is the last commit of the run;
  - extend the paragraph that explains why trailing entries are out of run order, by the clause covering 20 and 21, in its own style.

**Verification:**

- Every tree guard registered over this task's paths passes, as `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 7 runs them. They check the new `commit-on-branch.sh` spellings, every `` `<agent>.<field>` `` citation and every `<MAIN_REPO>` spelling.
- `grep -n "run-summary.sh write\|--artifact run-summary\|--artifact run-reports\|run_reports.md" plugin/instructions/plan_orchestration_instructions_autonomous.md` shows each of Override L's steps and the record-step citation.
- `grep -rn "Override K" plugin docs` lists no remaining sentence in this fork that still says Override K words the task run's QA line. The user-review fork's own Override K and `docs/remote-execution.md`, which is Task 15's, may still appear.

**Deviations from plan:**

- **Assumption:** three sentences of the same file that the Work list does not name also said the D.2 Done summary closes Phase D, and were repointed so they stay true under Override L: the `<commit_call>` subsection's list of this fork's `--artifact` commits now names Override L, Override G's `D` bullet says Override L's run summary and Done summary follow the flip, and Override D's "not the last commit of Phase D" list names Override L's run-summary commit. Reversible: each is a one-clause edit.
- **Assumption:** Override L sits directly after Override J and before the retired Override K, reading "after `## Override J`" literally. Reversible: a section move.
- `grep -rn "Override K" plugin docs` still lists `plugin/docs/AUTONOMOUS_FLOW.md` (Task 13's), `docs/remote-execution.md` (Task 15's) and `docs/run-phases-graph-research/02-function-nodes.md`, a research note that names Override K's historical behaviour and no current wording; none is this task's path scope.
- The eight selected tree guards were run with `npm test --workspace cli -- test/<name>.test.mjs`; five of them had their output piped through `grep` for the TAP counts, which the conventions' no-pipe rule forbids. Each reported `# fail 0`; the evidence is those counts rather than the command's own exit status.
