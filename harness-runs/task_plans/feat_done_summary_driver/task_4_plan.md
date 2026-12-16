### Task 4 — State in the orchestration core and the flow document that the driver runs the run-complete step

**Goal:** Correct the two plugin texts that say the engine session takes over at `D` on the script-driven path. With `Dd` resolved, the run driver now runs the run-complete step itself, and no engine session follows.

**Story-wide facts this task acts on.**
- On the script-driven path, once `Dd` is resolved, the driver's last Phase D row walks `<scripts_dir>/flows/task_run_complete.graph.json`, dispatching no agent:
  - It runs `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` → `### 1.8`'s completion check.
  - On a pass, it writes the run summary with `<scripts_dir>/run-summary.sh write <branch>` and commits and pushes it with `D` ticked in the same commit.
  - A failed write or a refused commit is logged, and `D` is still ticked alone.
  - A failed check leaves `D` open and parks the run, naming every unresolved entry.
  - With `D` ticked, the driver hands off `done`, and no engine session is launched.
- **Unchanged:** while `Dd` is open (docs on), the driver hands off at `Dd`, and the engine session runs the rest of Phase D itself, `### 1.8` and Override L included. The engine session's own Override L and `### D.2` are not this branch's work.
- **Only what the reader acts on.** Each sentence this task writes tells the engine session where it enters, or that it is not launched. Background about how the driver does it belongs in `docs/flow-graph-walker.md` (Task 20), not here (`.claude/context/plugin.md` → `## Writing agent prose`).

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md`: `## Phase D — Done`, the opening paragraph's script-driven-path text and its **`Dd` resolved** bullet.
- `plugin/docs/AUTONOMOUS_FLOW.md`: the *Routing of the planning loop* row of its ownership table.

**Work:**

- [ ] `plan_orchestration_instructions_core.md` → `## Phase D — Done`:
  - In the opening script-driven paragraph, after the observations sentence, add one sentence and no more: after the digest, the driver walks `<scripts_dir>/flows/task_run_complete.graph.json`, dispatching no agent, and no engine session follows. Do not describe the check, the write, the commit or their failure handling here; that background is `docs/flow-graph-walker.md`'s (Task 20).
  - Replace the **`Dd` resolved** bullet's ending *"…, then the digest step, and the engine session enters at `D`."* with *"…, then the digest step, then the run-complete step, and no engine session is launched."*
  - Leave the **`Dd` still open** bullet and the line after the bullets (*"On this path the engine session skips D.1 …"*) as they are.
  - Keep the core literal-free: no slash-command name and no adopter value, only the `<scripts_dir>` and `<branch>` placeholders the section already uses.
- [ ] `AUTONOMOUS_FLOW.md` → the *Routing of the planning loop* row: after *"then walks `flows/task_clarification_digest.graph.json` — no agent session, the digest committed with `Dc` ticked —"*, add *"then walks `flows/task_run_complete.graph.json` — no agent session, the completion check, then the run summary committed with `D` ticked —"*. Replace *"and hands the engine session off at the next open ledger entry"* with *"and hands the engine session off at the next open ledger entry, launching none once `D` is ticked"*. Keep the closing citation list as it is.
- [ ] Before saving, `grep -rn "enters at \`D\`" plugin/` and confirm it prints nothing, then `grep -rn "task_run_complete" plugin/` and confirm it prints the two new sites.

**Verification:**

- `grep -n "engine session enters at" plugin/instructions/plan_orchestration_instructions_core.md` prints no line naming `D`.
- Read `## Phase D — Done` back as the engine session would on a hand-off at `Dd`: nothing in it tells that session to skip Override L or `### 1.8`. The new text speaks only of the path where the driver reached `D`, and says only that the driver walks the run-complete graph and that no engine session follows.
- `grep -n "run-summary.sh\|parks the run" plugin/instructions/plan_orchestration_instructions_core.md` prints no line inside `## Phase D — Done`'s opening paragraph or bullets: the check, the write and the failure handling are not described in the core.
- `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.
