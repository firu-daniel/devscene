### Task 1 — Add the citer lists and maintainer notes to `docs/instruction-files.md`

**Goal:** Give every maintainer note that later tasks cut from the plugin its new home first, so that no commit of this branch loses a fact.

This task edits no plugin file. Tasks 2, 4 and 12 cut the five lists from the modules, and Tasks 2 and 11 to 17 cut the notes. Until then both copies exist. Task 3 makes two test suites read two of the lists from here, so the form below is an interface.

**Who reads the document.** A maintainer editing a file under `plugin/instructions/`. Write short, plain statements of fact. Copy no sentence only because the plugin has it.

### Targets

- `docs/instruction-files.md`

**Work:**

- [ ] **Section 1, the five lists.** Delete the paragraph opening `Five modules keep their list in their own`, and in the sentence above the first bullet list drop `, whether its list is below or in its own file`. Add one `### ` subsection per module, its heading exactly the module's path in backticks, as the existing ones are: `plugin/instructions/finding_grades.md`, `plugin/instructions/plan_review_rounds.md`, `plugin/instructions/prompt_injection_screen.md`, `plugin/instructions/review_files.md`, `plugin/instructions/untrusted_input.md`.
  - Copy each module's `## Who may cite this` list in its order. Write each plugin entry as ``- `plugin/<path>` ``, with `${CLAUDE_PLUGIN_ROOT}/` replaced by `plugin/`. An entry opens at column 0.
  - Open the lists of `finding_grades.md`, `plan_review_rounds.md` and `review_files.md` with a sentence saying the list is closed for plugin files, and that of `untrusted_input.md` with one saying it is closed for every document. Say that the list of `prompt_injection_screen.md` is not closed and that a new citer still joins it.
  - Keep the notes on its last entries: the whiteboard's paragraph, the setup graph's `promptSource` (as `cli/templates/scripts/flows/task_setup.graph.json`), the root README's section and the watcher document's table row.
- [ ] **New section `## 8. The prompt-injection screen`.** State:
  - the screen does not read repository content, anything the run writes, the lessons ledger or mention comments;
  - the supervised and semi-autonomous flows do not run it, because an `UNSAFE` park sends a person there, and a person approves each step;
  - the user-review engine runs it before its check for a clean tree, so that an edit to a committed screened file is screened and committed, and does not stop the engine as a modified file;
  - a halt of step 0 parks in the docs engine too, because that engine's own missing-input route only logs, and a person would have nothing to act on;
  - an answer to a screen park is never asked again, because it decides nothing: an old "proceed" answer would otherwise be screened and asked again at every later launch;
  - the screen runs before the engine resets its dispatch counter, so the number of new or changed files bounds its dispatches;
  - the record and the park sit in the run's own writable tree, so a run already compromised could forge them;
  - code cites the steps by number (`host/screen_calls.py` step 0, `host/screen_dispatch.py` step 3, `records/worktree_status.py` step 4, `host/screen_record.py` step 5, all under `devscene-flow-host/src/devscene_flow_host/`), so never renumber them.
- [ ] **New section `## 9. The improvement observations`.** State:
  - two start commands have their orchestrator read two passages of the module at session start, the bullet **Retained during the run, written at the end.** and `## What the orchestrator may log — rules`, because what a run observed is on disk nowhere. Those passages must make sense to a reader who has read nothing else in the file;
  - never write a dispatch cap, or a number worked out from one, into the module or an Override: the owning core's `## Setup` changes it;
  - each category's gloss names a real past failure as a class, with no project, branch or product name, because a category with no example is never assigned;
  - a disposition left by an earlier merged branch can enter the range when `origin/<default_branch>` is behind, and the short SHA in the entry is what shows it; no second range rule is added for that;
  - the machine-path check covers the intake file only, and the clarification digest, which borrows the wrapper exits, does not borrow the check;
  - one run's trip-wire is weak evidence, and the cause is decided at triage once several runs agree;
  - the labels other files name: the two passages above, **The match's one case rule.**, **Wrapper exit status (surface the error).**, the **round-suffixed folder** text and the number of rule 3.
- [ ] **New section `## 10. Other notes`.** State:
  - **The mention reader.** The session has only `Read`, `Grep` and `Glob`, which `cli/templates/scripts/remote-run.sh` (`control_mention`) sets with `--tools` under `--restricted`. That function also validates the decision and can refuse one the JSON schema accepted. The `action` values belong to `cli/src/remote/githubActions.ts` → `MENTION_ACTIONS` and the handle to `COMMAND_HANDLE` there. A renamed field is an edit to both files and to `plugin/instructions/mention_reading.md`.
  - **The docs-catalog loop.** Its dispatch ceiling of 700 comes from `entries × (2 + 2 × fix cap)`: 50 entries at a fix cap of 3 need 400.
  - **`plugin/agents/qa-tester-mobile-mcp.md`.** Its allowlist is `Read` alone, which is enough to read `qa.driver`. It grows only when the variant is implemented, by the tools the implementation uses and the device-automation namespace of a pinned server, and never by a browser namespace, because `plugin/agents/qa-tester.md` holds the plugin's only grant of those.
  - **`plugin/commands/branch-prompt.md` step 4.** Its conditions for a live run copy restate `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_run_copy_live_var`. A change to one is a change to the other.
- [ ] **The opening.** Add the four subjects above to the paragraph **What it owns.**

**Verification:**

- Each of the five new lists holds the same paths, in the same order, as the module's own `## Who may cite this` at this commit.
- Every path and symbol the new sections name exists. Grep each symbol in the file named beside it.
- A search of `docs/instruction-files.md` for `keep their list in their own` prints nothing.
- The existing section numbers and headings are unchanged: other documents link to them.

**Deviations from plan:**

- The plan says `control_mention` in `cli/templates/scripts/remote-run.sh` sets the mention session's `--tools`. The flags are set in `control_mention_session`, which `control_mention` calls. The document names both functions.
- Evidence downgrade, for the bullet that each new list holds the same paths in the same order: the scripted `diff` of a module's list against the document's was refused by the permission layer (*"Permission to use Bash has been denied"*). The claim rests on reading each module's `## Who may cite this` beside `git diff -U0 docs/instruction-files.md`.
