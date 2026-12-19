### Task 3 — Cut the blocks the autonomous forks share

**Goal:** The autonomous forks repeat notes to readers who never open them, accounts of what the watcher does, and second statements of a rule the core gives. Cut each one in every copy.

**Depends on:** Task 2, which edited one sentence in `user_review_fix_plan_writing_instructions_autonomous.md` and `docs_orchestration_instructions_autonomous.md`.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. A sentence stays only if that agent would do something different without it.

**How to edit.** Make the edits below and no other. Short names, all under `plugin/instructions/`: **OA** `plan_orchestration_instructions_autonomous.md`, **PA** `task_plan_writing_instructions_autonomous.md`, **FA** `user_review_fixes_instructions_autonomous.md`, **WA** `user_review_fix_plan_writing_instructions_autonomous.md`, **DA** `docs_orchestration_instructions_autonomous.md`. If a search finds another plugin copy of a sentence you cut, give it the same edit and record it under **Deviations from plan:**. No test pins these phrases; if you find one that does, return a `blocker` naming it.

### Targets

- OA, PA, FA, WA, DA
- `plugin/commands/branch-start-plan-autonomous.md`, `plugin/commands/branch-start-user-review-fix-autonomous.md`

**Work:**

- [ ] **`## Override A`, OA and FA.**
  - Cut the opening sentence about what the two bindings rebase, and the bullet opening `**Reference-implementation source reads are this run copy's own.**`: sub-agents make those reads and never open this file. In FA, also cut the dev-server bullet and the QA-credentials bullet, which the cited Phase E states at E.0 and E.1.
  - Keep OA's QA-user bullet. In both, end on ``Leave every `<state_dir>/…` reference exactly as the core writes it: it already resolves inside this run copy.`` In FA, cut the sentence after it on `<fix_plan_path>`; the core's table says to use it verbatim.
  - Then cut the `<parity_vocabulary>` / `<reference_impl>` row from both files, after a search shows no other use.
  - In the two commands, step 1, cut the clause that describes this override (the parity reads and, in the user-review command, the raw dev-server prohibition). Then cut each command's `<reference_impl>` row, after the same search.
- [ ] **`## Override B` and `## Override H`, OA and FA.**
  - Make the body of Override B read the same in both: ``Besides the per-run `<state_dir>/STOP`, honor a **global** kill switch. At session start, if `<MAIN_REPO>/<state_dir>/AUTONOMOUS_STOP` exists, halt before dispatching anything and report it. Do NOT delete it. Never look for it under `$REPO_ROOT`, which in a run is the run copy.`` In FA, also cut the closing paragraph: its reroute subsection says a STOP halt never goes through `<escalate>`.
  - In Override H, cut the `**Auto-skips**` and `**Commits**` bullets. `docs_phase_instructions.md`, which the override tells the reader to follow, owns both.
- [ ] **The commit and push text.**
  - OA and FA, `### <commit_call>` subsection: make the first bullet ``**Never call the run copy's own copy of the wrapper.** It runs inside the sandbox and cannot move the branch.`` Cut the bullet opening `**A no-commit return does nothing`: the core's stop list says exit 3 is no stop.
  - OA and FA, `## Hard boundary`: cut the sentence opening `Phase D stops after the Done summary exactly as`.
  - OA, FA and DA, `<protected_branches>` row: make the description ``` `protectedBranches`, together with the branch `defaultBranch` names — the branches the hard boundary below protects.```
- [ ] **The ledger and the park.**
  - In OA and FA (`## Override G`), PA (`## Override 5`) and WA (`## Override 4`), make the opening ``The mechanism is canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md`, "canonical-doc" below.`` Cut what follows it there about which points the override names, which fork owns the other half, and what is not restated. In FA keep `on entry to this fork the ledger already exists`, as `The ledger already exists on entry: never create it.` In WA keep nothing more.
  - PA and WA, headless bullet of the reroute: cut the sentence opening `The watcher detects`. In the manual bullet, replace the sentence opening `No files are written` (bold in PA) with `Write no file.`
- [ ] **`The watcher classifies`, FA, WA and DA.** Cut the clause saying the watcher classifies the exit `paused` and resumes on `<state_dir>/RESUME`. In DA keep the rest of its sentence, that a resume re-reads the checklist and continues at the first `[ ]`.

**Shared text in these files that stays, and who needs it.** Make no other change to it.

| Kept text | Who reaches the wrong answer without it |
|---|---|
| Lead-in: bindings, path placeholders, tokens | An unattended orchestrator that cannot tell which file gives a `<…>` name its value. |
| `<repo_root>` row: bare command, literal paths, no nesting, not across calls | An unattended orchestrator that writes `$(git rev-parse …)` in a wrapper call, which is refused, or reads a variable the next call does not have. |
| `<MAIN_REPO>` row, each sentence | An orchestrator in a run copy that names its own checkout's wrapper, guesses a path when none resolves, or spells it through a variable. |
| `<docs_root>` row | An orchestrator with docs off that reads an unset key. |
| `One row per binding declared in …` | An orchestrator that meets a binding in the core and does not know this table holds it. |
| Headless bullet: one file per park, what it names, the `PARKED:` line, end the session, no polling | An orchestrator that writes one file per question, leaves out the raising agent, or waits in the session. |
| Manual bullet | A hand-started session that writes a file nobody is watching for. |
| `Neither binding reaches` a STOP halt | An orchestrator that parks on the operator's stop. |
| Override B's path, check and `Do NOT delete it` | An orchestrator that looks in its own checkout, or clears the switch. |
| Hard boundary: where the flow ends, the three prohibitions | An orchestrator at the end of Phase D that merges, pushes a protected branch or opens a pull request. |
| `<commit_call>`: spelled literally, issued once, alone | An orchestrator whose call carries a `$` or a second command and is refused. |
| `<commit_call>`: the push is best-effort; `refused` is not escalated | An orchestrator that undoes a commit, or parks, after a failed push. |
| `### Override E` (OA, FA) | An orchestrator that pushes again after each commit, or leaves the docs phase's commits unpushed. |
| `### Override D`: when, the `not_written` skip, the call, each exit | An orchestrator that commits a file that was never written, or retries a refusal. |
| Self-pause: not a `FAIL`, the two re-dispatches, the files to write, the `⚠️` prohibitions | An orchestrator that counts an overload as a failed review, retries for ever, or ends its turn waiting. |
| `Before Phase D, never open, quote or summarise a Phase G pair's …` | A resumed orchestrator that feeds a Phase G answer to a writer. |
| **The Phase G answer lookup.** | An orchestrator whose Phase G park leaves out the index path, so that the resumed run never finds the answer. |
| `## What this file does NOT redefine` | An orchestrator that finds no rule here for a step and improvises, or that applies the core's findings-file rule over the override that relaxes it. |

**Where the cut facts live.** Why the wrapper is the main checkout's, and what the watcher does with a pause: `docs/instruction-files.md` section 4. What the watcher does with a park: `docs/watcher.md` → `## 4. Pausing, parking and the usage gate`. Which fork owns which ledger entry: `autonomous_pause_and_ledger.md` → `### 1.5 Who flips`. Nobody needs the rest.

**Verification:**

- `git grep -n -F -e 'above rebase every' -e 'there is no autonomous extension past that point' -e 'A no-commit return does nothing beyond' -e 'refuse to commit or push to, and the branches the hard boundary' -e 'the file-based channel is the headless behavior only' -e 'The watcher detects' -e 'The watcher classifies' -- plugin` prints nothing.
- The Override B bodies of OA and FA are identical.
- In OA, FA and the two commands, a search for `<reference_impl>` and `<parity_vocabulary>` finds no use without a row and no row without a use.
- The `<gate_launcher>`, `<commit_call>`, `<park_answer_lookup>` and `<MAIN_REPO>` rows are unchanged in `git diff HEAD`.

**Deviations from plan:**

- The new first bullet of OA's and FA's `<commit_call>` subsection drops the citation that the later bullets' bare `§1.6` relied on. The citation of `autonomous_pause_and_ledger.md` moved to the next bullet, `**Every placeholder in the call is spelled literally**`, in both files.
