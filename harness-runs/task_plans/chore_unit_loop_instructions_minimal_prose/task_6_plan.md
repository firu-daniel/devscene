### Task 6 — Reduce `mode_contract.md` to what an orchestrator resolves by

**Goal:** The file mostly explains to maintainers how cores and forks were split. An orchestrator follows a pointer here for three things: what a binding means, what an unbound one does, and where every other `<…>` name resolves. Keep those.

**Depends on:** Task 1, which recorded the authoring rules, the list of files that declare bindings, the transitional clause and the fork-to-fork citation list in `docs/instruction-files.md` → `## 2. The mode contract`.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. Keep every instruction, fact and edge case it acts on.

**Headings.** All stay byte-identical, since cores cite rules (1) to (5) by number and other files cite the rest by name. `### Sanctioned cross-fork anchors` keeps its heading line with no body.

### Targets

- `plugin/instructions/mode_contract.md`

**Work:**

- [ ] **Opening and `## Resolved values`.** Replace the opening paragraph with: ``A core leaves the names below open and your fork supplies their values. This file states what each binding means and where every other `<…>` name resolves.`` Cut both paragraphs above the token table. After the other edits, drop the row of every token the body no longer uses. The `<state_dir>` row stays as it is: `<escalate>` uses the token, and `.claude/context/plugin.md` quotes that row.
- [ ] **`## Binding vocabulary`.** Delete the `Bound by` column: it says every fork binds each name, then why the name exists. Trim the meaning column to these facts:
  - `<escalate>`: the path for an agent or flow blocker; the flow does not continue. A `<state_dir>/STOP` or global `AUTONOMOUS_STOP` halt never goes through it: emit that halt's own message and name `<reentry_command>`. A `MAX_TOTAL_DISPATCHES` halt goes where your own core says.
  - `<ask>`: the path when the flow needs an answer before it can continue. A supervised fork waits and resumes; an autonomous one parks.
  - `<park_answer_lookup>` and `<gate_launcher>`: the present meaning, and that `none` is a value the fork states. Cut `never an absence the core fills in (rule (1))`.
  - `<app_root>`: `<repo_root>/<app_dir>`, where the app's source sits; not a working directory. Configured commands and wrapper paths run from `<repo_root>`.
  - `<commit_call>`: the main checkout's `commit-on-branch.sh`, `--repo <repo_root>`, and `--push` where the flow pushes. It is a Bash call: no safety-contract step, no dispatch count.
  - Every other row keeps its meaning cell as it is.
- [ ] **Rules (1) to (5).** (1): `A fork binds every binding its core declares. An unbound one is a stop condition: halt and report, never guess. A path placeholder is not a binding and never halts the flow.` (2): `Read both files: your fork's binding table and the core it names. Neither is complete alone.` (3): `Where your fork adds a step or an Override, apply it on top of the core.` (4): `Where a core needs a command name or a machine path, it names a binding: take the value from your fork.` (5): when a core sends you to another core's section, run it there under your own fork's bindings; a binding that core declares for a section you never run is not a stop condition.
- [ ] **`### Bindings vs. path placeholders`.** Keep the first paragraph without `and conflating them is silent`, the statement that only being the entry core gives ownership, the worked example in one sentence, and the reader's tell. Cut the transitional clause. Reduce the last paragraph to: two cores define `<qa_review_findings_dir>` and `<qa_fix_findings_root>` differently, so always resolve them from your own entry core.
- [ ] **`### Sanctioned cross-fork anchors` and `## Which files use this`.** Remove the first one's body. Reduce the second to: `Never bind plan_orchestration_instructions.md or user_review_fixes_instructions.md as a core: each is a supervised item loop, one item per session, with no phases and no binding table.`

**Kept, and who needs it:**

| Kept text | Agent that goes wrong without it |
|---|---|
| The `<repo_root>` token row: the root of the checkout the flow runs in, from a bare `git rev-parse --show-toplevel` | An orchestrator that builds `<app_root>` from this file and assumes the main checkout's path while it runs in a copy. |
| The same row: never nest the `$(…)`, never carry it in a shell variable | An unattended orchestrator whose command with a substitution is refused, or whose variable is empty in the next Bash call. |
| A STOP halt never goes through `<escalate>` | An autonomous orchestrator that would park with a question after a person asked it to stop. |
| `none` is a value the fork states | An orchestrator that reads `none` as unbound and halts. |
| Configured commands run from `<repo_root>`, not `<app_root>` | An orchestrator that changes into the app directory and breaks every wrapper path. |
| Rule (5)'s unused-binding case | A user-review orchestrator that meets `<planning_command>` in the cited core and halts. |
| The two-hop example | The same orchestrator, which would take the task flow's QA folder and write over its review. |
| Never bind the two item loops as a core | An orchestrator looking for its family's core that opens the file with the family's plain name. |

**Verification:**

- `git diff HEAD -- plugin/instructions/mode_contract.md` changes no line starting with `#`.
- `git grep -n -F -e 'mode_contract.md' -- plugin` — open each citation and confirm the section it names still states what the citing sentence relies on. Correct a citing clause that no longer holds, and record the file under **Deviations from plan:**.
- Every token in the table is used outside its own row.
- Each removed note is in `docs/instruction-files.md`, section 2. The historical "Exists because" reasons are needed by nobody and are not recorded.

**Deviations from plan:**

- Citing clauses that relied on removed text were corrected in four more files: `plugin/instructions/unit_loop_core.md` (**Ownership.** no longer points at rule (5) for the cross-fork list; **Transitional clause** no longer names `mode_contract.md` as its owner), `plugin/instructions/plan_orchestration_instructions_core.md` (`## The unit loop`, the "never copy it" gloss on rule (5)), `plugin/docs/AUTONOMOUS_FLOW.md` (the two descriptions of the five rules) and `plugin/docs/README.md` (the sentence saying `mode_contract.md` mentions `AUTONOMOUS_FLOW.md`).
- `.claude/context/plugin.md` still describes the removed rule text, anchor list and file list of `mode_contract.md`. It is outside this layer and the story leaves it to a person after the merge, so it was not edited.
