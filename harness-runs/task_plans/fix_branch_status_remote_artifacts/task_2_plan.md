### Task 2 — Record branch-status as a ledger reader in the pause and ledger contract

**Goal:** Make `plugin/instructions/autonomous_pause_and_ledger.md` state truthfully that `/devscene:branch-status` reads the flow-progress ledger. Name what it keys on, so that renaming a ledger entry id or header form is known to be an edit to that command as well.

**Depends on:** Task 1. Task 1 makes `plugin/commands/branch-status.md` read `<state_dir>/flow_progress/<branch>_progress.md`, from `<worktree>` for a local record and from `refs/remotes/origin/<branch>` otherwise. It keys on exactly these things:

- the **first entry line marked `[ ]`**, which it names as the run's phase. `[x]` and `[-]` entries, the `## Run mode` block and the indented screening lines never count.
- the **`Bg` entry id**: a task-engine ledger with `Bg` at `[x]` has reached review.
- the **two header forms**, `(engine: task)` and `(engine: user_review, round <n>)`. A user-review-engine ledger has reached review, and its engine and round prefix the phase line.

This task restates that contract and changes nothing in `plugin/commands/branch-status.md`, which Task 1 owns.

**Story-wide constraints this task acts on:** The edit stays minimal. Change only the sentences the new reader falsifies or omits, and keep every heading byte-for-byte, because other files cite this file's headings (`.claude/context/plugin.md` → `## Citation`). Use no adopter literal: write `<state_dir>` and `<branch>`. This file is an instruction document, so it carries no frontmatter.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`

**Work:**

- [ ] `### 1.7 Resume-from-ledger (every fork, on every (re-)entry)`, the **Consumer cost of the third marker — zero parsers, one prose edit.** paragraph: replace *"The branch-status command never opens the ledger at all."* with a sentence saying what is now true. `/devscene:branch-status` reads the ledger to name its first `[ ]` entry as the run's phase and to see whether `Bg` is `[x]`, so a `[-]` entry, being neither marker it looks for, leaves its output unchanged. Change *"Three consumers"* to *"Four consumers"*. Keep *"none of which parses the ledger"*, which stays true because the command is an agent reading prose, not a parser.
- [ ] `### 1.3 Templates …`, the paragraph opening **A shell reader keys on these templates too.**: add one sentence after it. `${CLAUDE_PLUGIN_ROOT}/commands/branch-status.md` keys on the `Bg` entry id and on the two header forms, so renaming or removing either is an edit to that command in the same change, as it is to `hr_ledger_phases`.

**Verification:**

- `grep -n 'never opens the ledger' plugin/instructions/autonomous_pause_and_ledger.md` prints no hit.
- `grep -n 'branch-status' plugin/instructions/autonomous_pause_and_ledger.md` shows exactly the two sentences this task writes. They name the first `[ ]` entry, `Bg` and the two header forms, which match the contract restated under **Depends on** above.
- `grep -nE '^#' plugin/instructions/autonomous_pause_and_ledger.md` lists the same headings, with the same text, as `git show HEAD:plugin/instructions/autonomous_pause_and_ledger.md` does before the edit.

**Deviations from plan:**

- Kept *"Three consumers"* rather than changing it to *"Four consumers"*. The paragraph already counted the branch-status command as one of its three consumers: the watcher, the branch-status command and `/devscene:branch-resume`. This edit changes what that consumer does, not how many consumers there are, so *"Four"* would be false. The only other reader is `hr_ledger_phases`, a parser, and counting it would falsify *"none of which parses the ledger"*.
- The heading check ran as `git diff -U0` on the file and not as a two-listing comparison, because the compound `diff <(…) <(…)` command was refused in this run's don't-ask mode. The diff changes only the two body lines the Work bullets name and no line beginning with `#`.
