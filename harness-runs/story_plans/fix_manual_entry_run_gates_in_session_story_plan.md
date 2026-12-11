# Story: The autonomous engines' manual entry point runs its Run gates in-session

## Context

When `/devscene:branch-start-plan-autonomous` is started by hand, Phase G issues the main checkout's gate launcher, which can only ever refuse there: in a run copy it requires the per-run profile only the watcher records, and in the main checkout it refuses the target outside job mode. G.1 escalates a launcher refusal and forbids falling back to the run form, so a hand-started run cannot reach Phase D. `/devscene:branch-start-user-review-fix-autonomous` binds the same launcher in its own fork and fails the same way.

**The decision taken, of the two the task prompt offers.** The two autonomous implementation forks give `<gate_launcher>` an entry-point-dependent value: the launcher on the headless / watcher entry point, `none` on the manual / interactive one. That is the value the semi-autonomous forks already bind for the same reason (the session runs under its own settings), and it follows the precedent the same forks already set for `<escalate>`, whose behaviour is chosen by entry point. The other option, the launcher answering `in-session` when no `run_profile` is recorded, is rejected: it widens a trust check from "the record is there" to "absence is fine", which the lessons ledger's `## Trust checks` forbids, and it would turn a real watcher-run fault (a missing per-run profile) into a silent unsandboxed fallback. So the launcher, its refusal lines and `cli/test/launch-sandboxed-gates.test.mjs` case `(k)` stay unchanged.

**Constraints on every task.** The two autonomous rows stay byte-identical to each other. No core changes: G.1 already issues the run form on `none`. No fork cites another fork. The six bwrap-arm cases of `cli/test/launch-sandboxed-gates.test.mjs` that fail unsandboxed on macOS are fixed on `fix_seatbelt_tests_credential_lstat`, not here.

**Ship order exception.** The configured layer order puts `cli` before `plugin`, but Task 2's suite is a source guard over the prose Task 1 writes, so the plugin task ships first. The catch-all docs task is last.

**Top risks:** the first is an orchestrator on the wrong arm. A headless run taking `none` would run the gates inside its own sandbox, where on Linux they never reach a verdict. Task 1 guards this by deciding the arm with the entry-point distinction the forks' `<escalate>` reroute already uses, never a new signal. The second is the two forks drifting apart, or a later edit dropping the manual arm or pointing it back at the launcher; Task 2's suite fails on either, and proves it does by running its checker against violating rows held as data. The third is an adopter-facing claim that Run gates never run unsandboxed being read as covering a hand-started engine; Task 3 scopes it.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top-to-bottom, and the commit step flips each one to `[x]` as that task's commit lands. **Only the committing role flips a marker**: the commit step (`commit-on-branch.sh --unit`) in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in the per-task files, are informational progress markers only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/fix_manual_entry_run_gates_in_session/task_<K>_plan.md`.

1. [x] **Task 1** — Bind `<gate_launcher>` by entry point in both autonomous implementation forks _(layer: plugin)_ _(points: 10)_
2. [x] **Task 2** — Add the source guard holding both autonomous `<gate_launcher>` rows to their two arms _(layer: cli)_ _(points: 10)_
3. [x] **Task 3** — Scope the "Run gates never run unsandboxed" claim in docs/cli.md to profile-run sessions _(layer: general)_ _(points: 5)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"Both `<gate_launcher>` and the launcher's refusal lines are quoted by other plugin files and tests (`cli/test/launch-sandboxed-gates.test.mjs` case `(k)` asserts the "records no per-run profile" refusal), so the change has to update every file that quotes them."*

The plan's corpus targets are two plugin instruction forks (Task 1) and one developer document (Task 3). Task 2's target is a test source file, which is outside the corpus. No standing tracked artifact under `harness-runs/` is a matrix covering any of these files: the only tracked top-level ones are `README.md` and `lessons.md`, a ledger the fix step appends to. So no standing-artifact derivation entry is owed.

**Derivation entry D1 — files quoting the binding (command).** Re-run verbatim from the checkout root: `git grep -c -F '<gate_launcher>' -- . ':!harness-runs'`

**Derivation entry D2 — files quoting the refusal the incident hit (command).** `git grep -c -F 'records no per-run profile' -- . ':!harness-runs'`

**Derivation entry D3 — files stating a manual-entry-point behaviour (command).** `git grep -c -F 'Manual / interactive' -- . ':!harness-runs'`

**Derivation entry D4 — files claiming gates never run unsandboxed (command).** `git grep -n -i -E 'never runs? unsandboxed|do not run here unsandboxed|runs only sandboxed' -- . ':!harness-runs'`

**Closure invariant:** every file each derivation entry prints appears as a row below. After Tasks 1–3, the set of files each entry prints is ⊆ the rows' sites; a file outside them is a gap.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Mode contract — bindings`, the `<gate_launcher>` row | — | D1; D3 (its `<escalate>` reroute's manual bullet) | `change` | Task 1: the row gains its two entry-point arms. The `<escalate>` manual bullet D3 reaches stays as it is. |
| 2 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Mode contract — bindings`, the `<gate_launcher>` row | — | D1; D3 (its `<escalate>` / `<ask>` reroute's manual bullet) | `change` | Task 1: the same row, byte-identical to row 1's. The manual bullet stays as it is. |
| 3 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Mode contract — bindings this file uses` row, `## Phase G — Run gates` note, `### G.1 Run the gates` step 2 (both branches) | — | D1 | `no-change` | The core already issues the run form on `none` and spells no mode literal (`mode_contract.md` rule (4)). Task 2's suite reads its `none` branch. |
| 4 | `plugin/instructions/user_review_fixes_instructions_core.md` → `## Mode contract — bindings this file uses`, the `<gate_launcher>` row | — | D1 | `no-change` | It declares the binding as "the launcher invocation … or `none`", which covers both arms. |
| 5 | `plugin/instructions/plan_orchestration_instructions_semi_autonomous.md` → the `<gate_launcher>` row | — | D1 | `no-change` | Already `none`, and the source of the manual arm's wording. Task 2's suite reads it. |
| 6 | `plugin/instructions/user_review_fixes_instructions_semi_autonomous.md` → the `<gate_launcher>` row | — | D1 | `no-change` | As row 5. |
| 7 | `plugin/instructions/mode_contract.md` → `## Binding vocabulary`, the `<gate_launcher>` row | — | D1 | `no-change` | It defines the binding as the launcher command "or the explicit value `none`". A fork choosing between those per entry point is a fork value, and `<escalate>` already varies by entry point with no vocabulary entry. |
| 8 | `plugin/docs/AUTONOMOUS_FLOW.md` → the Run gates phase row ("issued through the binding `<gate_launcher>`") | — | D1 | `no-change` | It describes the watcher-run flow, where the launcher is still issued. The binding's per-entry-point value is owned by the forks and cited, not restated. |
| 9 | `docs/watcher.md` → the `launch-sandboxed-gates.sh` row ("the orchestrating session's Phase G … through `<gate_launcher>`") | — | D1 | `no-change` | It covers watcher-launched sessions, which take the headless arm. |
| 10 | `docs/cli.md` → §6 **Four scripts run outside the sandbox** ("through the `<gate_launcher>` binding the autonomous forks set") | — | D1 | `no-change` | It covers the launcher's literal spelling in a profile run, which is unchanged. Task 3 edits another paragraph of the same file (row 20). |
| 11 | `docs/sandbox-verification.md` → row F10 | — | D1, D4 | `no-change` | A document of record: it records the fix as it was measured and decided. A later change does not rewrite it. |
| 12 | `.claude/context/conventions.md` → `## Shell assets` ("for the launcher, the `<gate_launcher>` row of …") | — | D1 | `no-change` | A conventions document, never a plannable target. What it states, that the launcher call carries no `$`, still holds for the headless arm, so no `stale-rule` is owed. |
| 13 | `cli/templates/scripts/launch-sandboxed-gates.sh` → header `# Used by:`, check 8's `records no per-run profile` refusal, header `WHY IT EXISTS` ("never runs unsandboxed") and the four `Run gates do not run here unsandboxed` refusals | — | D1, D2, D4 | `no-change` | The launcher is unchanged by decision (`## Context`). Every statement scopes to a launcher call, which the manual arm never makes. |
| 14 | `scripts/launch-sandboxed-gates.sh` (the same anchors) | self-adopted render of row 13 | D1, D2, D4 | `no-change` | `init --force` regenerates it and nobody edits it by hand. Its template (row 13) is unchanged. |
| 15 | `cli/test/launch-sandboxed-gates.test.mjs` → case `(k)` and the four other `records no per-run profile` assertions | — | D2 | `no-change` | The refusal stays, so the assertions stay. |
| 16 | `plugin/commands/branch-start-plan-autonomous.md` → `## Two entry points, one engine`, bullet (a) | — | D3 | `no-change` | The fork's binding row decides the gate behaviour and is its one owner. The command lists its forks' binding values by citation, and restating the arm here would make a second owner (`lessons.md` → `## Agent prose`, first rule). |
| 17 | `plugin/commands/branch-start-user-review-fix-autonomous.md` → `## Two entry points, one engine`, bullet (a) | — | D3 | `no-change` | As row 16. |
| 18 | `plugin/commands/branch-start-docs-autonomous.md` → bullet (a) | — | D3 | `no-change` | The docs flow runs no Phase G: its fork binds no `<gate_launcher>` (D1 does not reach it). |
| 19 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` and `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → their `<escalate>` / `<ask>` reroutes' manual bullets | — | D3 | `no-change` | Planning forks run no Phase G. |
| 20 | `docs/cli.md` → §6 **What a host needs.** ("and Run gates never run unsandboxed"; "no gate runs unsandboxed") | — | D4 | `change` | Task 3 |
| 21 | `docs/flow-graph-walker.md` → **Who runs the gates.** ("Gates never run unsandboxed.") | — | D4 | `no-change` | It covers the run driver, which only the watcher launches, so it is always the headless arm. |
| 22 | `docs/sandbox-record.md` → residual 13 **Where it cannot run.**, and the missing-`bwrap` refusal bullet | — | D4 | `no-change` | Both describe a launcher refusal, which the manual arm never reaches. |
| 23 | `devscene-flow-host/src/devscene_flow_host/host/gate_round.py` → module docstring ("a gate runs only sandboxed") | — | D4 | `no-change` | It is application source, and it covers the driver's headless round. |
| 24 | `cli/test/profile.test.mjs` (the "never run unsandboxed" comment) and `cli/test/sandbox-probe-gates-legs.test.mjs` (the quoted missing-`bwrap` refusal) | — | D4 | `no-change` | Test source for the profile and for the launcher's refusal, both unchanged. |
