### Task 17 — Cut the docs flow's instructions down to the session's part and the prompts

**Goal:** The docs flow's two files hold what the session itself does and the text the prompts are built from. The steps the graphs own are gone.

**Depends on:** Task 16, which adds `plugin/instructions/terminal_walk.md` (`## The call`, `## The actions`), how a session issues the walker's command and acts on what it prints, and `plugin/instructions/commit_calls.md`, where the commit rules now live; Task 13, which gave the checklist's format its new home; and Task 22, which lets the instruction file stop carrying the report literal `Untrusted instruction not followed — `.

### Targets

- `plugin/commands/branch-start-docs-autonomous.md`
- `plugin/instructions/docs_orchestration_instructions_autonomous.md`
- `plugin/agents/docs-writer.md`
- `plugin/agents/docs-reviewer.md`

**Work:**

- [ ] The command file. It keeps the `phases.docs` gate, the `<MAIN_REPO>` row and resolution, the hard boundary, and one step that resolves `<plugin_root>` from the path `${CLAUDE_PLUGIN_ROOT}` shows in this file, since a file opened with `Read` does not have it filled in. Its steps become: take the checkout root and the branch, resolve `<MAIN_REPO>`, then follow the instruction file. The kill switch, the checklist check and the screen go: the first call does all three, and stops before any agent when the flow host's environment is missing. Rewrite `## Context`, which says the session flips boxes and commits, and correct the hard boundary's push sentence: the flow host pushes the run's own branch.
- [ ] The instruction file's session part. The first command, one literal line with no `$`, run from `<repo_root>`:

  ```
  bash <MAIN_REPO>/<scripts_dir>/flow-walker.sh run --engine docs --branch <branch> --plugin-dir <plugin_root>
  ```

  Then `${CLAUDE_PLUGIN_ROOT}/instructions/terminal_walk.md`, and the end of this flow: on `done`, show the summary file's `## Docs catalog run` section word for word, then the `note:` lines that report a commit or a push that did not land, and stop at "branch ready for review". Say that the session applies none of `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return`, because the flow host reads each return, and that it never asks about a claim marked `⚠️ unverified`.
- [ ] The instruction file's prompt part, unchanged byte for byte: the seven dispatch blocks and `### The index entry`, under their present headings `` ## Per-entry loop (walk `[ ]` entries top-to-bottom) `` and `` ## Final entry — `INDEX` ``, with the token lists the blocks need. The graphs' `promptSource` values and the flow host cite these headings, so neither is renamed. One sentence says that the flow host fills the blocks and the session never does.
- [ ] Remove everything else from it: the setup steps, the dispatch cap, the checklist format, the resume rule, the per-entry steps and routes, the needs-review line, the report literal `Untrusted instruction not followed — ` with them (the flow host records those reports), the run summary steps, the PAUSE and overload handling, the commit rules and the list of agents not to dispatch. Keep one pointer each to `untrusted_input.md` → `## The rule`, for the task data the session sees in prompts and questions, and → `## The markers`, for the blocks. Declare no token the body does not use.
- [ ] `docs-writer.md` and `docs-reviewer.md` → `## Invocation contract`: point the catalog dispatch at `### The write dispatch`, `### The revision dispatch` and `### The review dispatch` in place of numbered steps that no longer exist.

**Verification:**

- `git grep -n 'Untrusted instruction not followed' -- plugin/instructions/docs_orchestration_instructions_autonomous.md` has no hit.
- `git diff` shows no changed line inside the fenced blocks under the two kept headings.
- Reading the two files alone, a session can name its first command and what to do for each of the four actions, and finds no instruction to tick, commit, push, screen or count.
- `git grep -nE 'step [0-9]' -- plugin/agents/docs-writer.md plugin/agents/docs-reviewer.md` has no hit that names a step of the docs flow.

**Deviations from plan:**

- The token lists around the prompt blocks are reworded, not kept byte for byte: they cited loop steps that are gone and told the session to fill the blocks. The headings and every fenced block are unchanged.
- The instruction file drops its own `phases.docs` gate line; the command file, its one caller, keeps the gate.
- **Assumption:** on `done` with no `summary:` line, the session says that the run's summary section is not committed. The plan does not cover that case; it is reversible, being one sentence.
- **Assumption:** a value of the first command that holds a space goes in single quotes, as the printed `then:` commands quote it. It is reversible, being one sentence.
- Two citations outside this layer are now stale and are not edited here: `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py` (module docstring, "step 4's") and `.claude/context/plugin.md` (the commit-step bullet's two headings).
