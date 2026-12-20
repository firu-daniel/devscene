### Task 1 — Put the fix-plan loop's dispatch prompts in one section of its core

**Goal:** Let the run driver cut the fix-plan loop's prompts from the plugin, as it cuts the task-plan loop's, while the engine session keeps sending exactly the same prompts.

**Background.** The driver reads a prompt by a source of the form `<document> → ## <section> → ### <heading>`, and takes the fenced blocks under that heading in order (`devscene-flow-host/src/devscene_flow_host/records/prompt_blocks.py`). A fence must open at column 0. Today the fix-plan core's five prompts are indented inside the numbered steps of `## Flow`, so the driver cannot read them. Step numbers of `## Flow` are cited from other files, so no step is renumbered.

**Where this task stops.** It changes no prompt text and no behaviour. The graph that names the new headings is Task 2's.

### Targets

- `plugin/instructions/user_review_fix_plan_writing_instructions_core.md`

**Work:**

- [ ] Add a section `## Dispatch blocks` between `## Flow` and `## Convergence`, with these three headings and nothing but the fenced blocks and the facts a sender needs to fill them:
  - `### The writer's dispatch blocks` — three blocks, in this order: the initial write (step 5's), the revision per review findings (step 8's round close), the revision per user feedback (step 11's).
  - `### The business-parity gate's dispatch block` — step 7's one block.
  - `### The architecture gate's dispatch block` — step 8's one block.
- [ ] Move each block byte for byte, less its indentation, and delete it from its step. In the step, name the heading, and for the writer which of its three blocks to send. Keep every rule that surrounds a block in the step that decides it: what `<findings_files>` lists, how `<feedback>` travels, when `fix_round` moves.
- [ ] Check every mention of a block's place in the file (`both gate dispatch blocks`, `steps 7–8`, `step 5's path`) and correct only those the move makes wrong. Keep both citations of `untrusted_input.md` → `## The markers`.

**Deviations from plan:**

- The plan's one target is the fix-plan core. `plugin/instructions/user_review_fixes_instructions_autonomous.md` → **(a) Fix-plan convergence gates** was also corrected: it resolved the two gate folders from the `findings_folder:` args in `## Flow` steps 7 and 8, which the move empties. It now cites `## Dispatch blocks`.

**Verification:**

- Under each new heading every fence opens and closes at column 0, and the block count is 3, 1 and 1.
- `git diff` shows each prompt line moved with no change but its indentation, and no step of `## Flow` renumbered or removed.
- The tree guards `devscene.config.json` → `treeGuards` selects for `plugin/**/*.md` pass.
