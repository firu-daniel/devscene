### Task 4 — Cut the sentences several instruction files carry as their own copy

**Goal:** Several blocks are repeated across instruction files. Cut or reword each one the same way in every file that carries it, including files outside this branch's nine.

**Depends on:** Task 1, which records the citer rules in `docs/instruction-files.md` → `## 1. Who cites each shared module`.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. Keep every instruction, fact and edge case it acts on.

**How to edit.** Change only the sentences named here. No heading changes. In the files outside this branch's nine, touch nothing else. If a search shows another copy under `plugin/`, change it too and record it under **Deviations from plan:**.

### Targets

All under `plugin/instructions/`:

- `agent_return_contract.md`, `clarification_digest_instructions.md`, `dispatch_discipline_instructions.md`, `main_repo_resolution.md`, `probe_route.md`, `run_reports.md`, `unit_loop_core.md`
- Copies only: `docs_phase_instructions.md`, `finding_grades.md`, `improvement_observations_instructions.md`, `plan_orchestration_instructions_core.md`, `plan_review_rounds.md`, `prompt_injection_screen.md`, `review_files.md`, `task_plan_writing_instructions_core.md`, `untrusted_input.md`, `user_review_fix_plan_writing_instructions_core.md`, `user_review_fixes_instructions_core.md`

**Work:**

- [ ] **The sentence that closes a citer list.** Cut the whole closing paragraph that opens `A citer` after the list in `agent_return_contract.md`, `finding_grades.md`, `main_repo_resolution.md`, `plan_review_rounds.md`, `probe_route.md`, `prompt_injection_screen.md`, `review_files.md`, `run_reports.md`, `unit_loop_core.md` and `untrusted_input.md`. The lists themselves stay here: Tasks 5 and 9 remove the ones in this branch's files, and the others belong to other branches. `dispatch_discipline_instructions.md`'s longer version is Task 11's.
- [ ] **The "canonical policy, otherwise inert" sentences.** Cut them in `clarification_digest_instructions.md`, `improvement_observations_instructions.md`, `docs_phase_instructions.md` and `untrusted_input.md` (its paragraph opening `This file is the canonical policy for reading task data`). In `dispatch_discipline_instructions.md`, cut from `A flow **activates** it` to the end of that paragraph. In the first three, also cut the sentences that forbid a second activation point, and in the first two the sentence opening `Neither core's D.2 bullet list is edited`.
- [ ] **`**Placeholder resolution.**`** in four files. New text for `clarification_digest_instructions.md`, `dispatch_discipline_instructions.md` and `improvement_observations_instructions.md`:
  ``**Placeholder resolution.** `<branch>` resolves from your flow's own entry core `## Setup`, and `$REPO_ROOT` from that flow's `<repo_root>` binding, never from the file that cites this one. If either is unresolved, read that `## Setup` first.``
  Then add what is particular to the file. Dispatch: a flow whose entry core states no path anchor takes `$REPO_ROOT` from a bare `git rev-parse --show-toplevel`. Observations: `<per_unit_review>` comes from the activating fork's binding table, and `<fix_round>` is not that flow's `<round>`, which numbers its QA-review folder. New text for `untrusted_input.md`:
  ``**Placeholder resolution.** `<branch>` resolves from your flow's own entry core `## Setup`, or, for a dispatched agent, from the paths its dispatch names. `<ask>` is your flow's binding.``
- [ ] **The `## Resolved values` lead-in and the `<scripts_dir>` and `<repo_root>` rows** of the clarification, dispatch and observations files. Lead-in: keep its first sentence and cut the second (``Every other `<…>` name in this file resolves as the **Placeholder resolution.** note below states.``), since the note says so itself. `<scripts_dir>`: ``| `<scripts_dir>` | config value | `scriptsDir` — the repo-relative directory the wrapper scripts live in. Invoke `commit-on-branch.sh` under `<MAIN_REPO>`, never repo-relative. |`` `<repo_root>`: ``| `<repo_root>` | derived at runtime | The run-copy root, from your flow's `<repo_root>` binding; `$REPO_ROOT` holds the same value. In the commit command, spell it as a literal absolute path, never through a substitution or a variable. |``
- [ ] **The paragraph above each binding table** in the four cores and `unit_loop_core.md` (`The names below are Mode-contract **bindings**` / `The three names below are Mode-contract **bindings**`). New text in all five: `The fork you were dispatched via binds each name below. **An unbound binding is a stop condition**: halt and report rather than guessing a value.`

**Kept, and who needs it:**

| Kept sentence | Agent that goes wrong without it |
|---|---|
| The lead-in's first sentence: the tokens come from `devscene.config.json`, except `<MAIN_REPO>` and `<repo_root>` | An orchestrator that reads `stateDir` or `scriptsDir` in a row, which names no file, and does not know where to look the key up. Without the exception, the sentence would send it to that file for the two checkout roots. |
| Where `<branch>` and `$REPO_ROOT` resolve, and never from the citing file | An orchestrator two citations deep, which would write its record under another family's path. |
| `If either is unresolved, read that ## Setup first.` | An orchestrator that entered at this file and would guess a path. |
| `Invoke commit-on-branch.sh under <MAIN_REPO>` | An unattended orchestrator that runs its own copy's wrapper, which is sandboxed and cannot move the branch. |
| The literal-path sentence of the `<repo_root>` row | An unattended orchestrator that writes `"$REPO_ROOT"` in the call and has it refused. |
| `<MAIN_REPO>` row, unchanged | The same orchestrator, resolving the main checkout when the variable is unset, or stopping when nothing resolves it. |
| An unbound binding is a stop condition | An orchestrator that meets `<escalate>` with no value and invents one. |

**Verification:**

- `git grep -n -F -e 'points and never restates' -e 'otherwise inert' -e 'a copy creates a second owner' -e 'never from the immediate citing file' -e 'rather than repo-relative, because the main checkout' -e 'The run-copy root this run executes in' -e 'owns the mechanism and the full vocabulary' -e 'second activation point' -e 'resolves as the **Placeholder resolution.** note below states' -- plugin` prints hits only in `dispatch_discipline_instructions.md` → `## Activation` and in `mode_contract.md`, which Tasks 11 and 6 edit.
- The lead-in and the two rows read the same in their three files, and the binding sentence reads the same in its five.
- `git diff HEAD -- plugin` changes no heading and removes no citer-list entry.

**Deviations from plan:**

- **Assumption:** in `improvement_observations_instructions.md` → `## Activation (wired via Override I — recorded here for reference)`, cutting "Do not add a second activation point" left the last paragraph's "and does not violate that rule" with no rule to refer to, so that clause is cut too, with the paragraph's closing sentence naming "the single activation point". Reversible: both are wording in one paragraph, and what the early pointer may read and write is unchanged.
