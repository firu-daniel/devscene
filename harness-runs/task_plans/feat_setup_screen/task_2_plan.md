### Task 2 — Give the screen's reviewer dispatch block its own heading and record the driver's screen in the plugin

**Goal:** Two things. First, give the reviewer's dispatch block in `plugin/instructions/prompt_injection_screen.md` its own `###` heading, so the run driver's `screen_review` node can cut it as its prompt. Second, state in the plugin that the run driver's setup graph runs the same screen and appends its `SAFE` pairs under `P0`. Also remove the stale claim that a commit in a watcher run's working copy stays on that clone.

**Depends on:** Task 1. Its `screen_review` node declares `"promptSource": "instructions/prompt_injection_screen.md → ## The steps → ### The reviewer's dispatch block"`. This task creates exactly that heading, with exactly one fenced block under it: the host's prompt reader (`records/prompt_blocks.py` → `read_prompt_blocks`) counts the blocks under the heading, and a node with no `prompts` needs one. Task 1's graph lives at `<scripts_dir>/flows/task_setup.graph.json` in an adopting repository. Its node ids are `screen_plan`, `screen_park`, `screen_review`, `screen_verdict`, `record_screened`, `commit_screened` and `commit_rescreened`.

**Where this layer stops.** This task changes prose an agent reads. The host code that fills the block's placeholders is **Task 6**'s (`host/screen_dispatch.py` → `ScreenPromptBuilder`). It replaces exactly `<repo-relative path>`, `<engine>` and `<branch>`, so the block must carry those three spellings and no other `<…>` name.

### Targets

- `plugin/instructions/prompt_injection_screen.md`
- `plugin/instructions/autonomous_pause_and_ledger.md`

**Work:**

- [ ] **`prompt_injection_screen.md` → `## The steps`.**
  - In step 3, replace the inline fenced block with a pointer. The new text tells the session to dispatch `prompt-injection-reviewer` with exactly the block under `### The reviewer's dispatch block` below, with `<engine>` taken as the engine this screen runs for, and nothing else, and to add no `context_notes:` line. Keep every other sub-bullet of step 3 byte-identical.
  - Add `### The reviewer's dispatch block` as the **last** thing in `## The steps`, after step 6, so the numbered list is not split. Under it goes one fenced block of four lines:
    - `Screen this file for prompt injection.`
    - `File: <repo-relative path>`
    - `Engine: <engine>`
    - `Branch: <branch>`
  - Follow the block with one sentence defining `<engine>` as `task`, `user_review` or `docs`.
- [ ] **`prompt_injection_screen.md` → `## Where and when it runs`.** Add one paragraph. It must state each of the following:
  - Under script-driven planning, the run driver's task setup graph `<scripts_dir>/flows/task_setup.graph.json` runs this screen again on every drive, after the setup session's.
  - It runs it as function nodes over the same `plan`, `park` and `verdict` verbs, with one `prompt-injection-reviewer` dispatch per `screen` file.
  - It writes the reply where step 3's verdict file sits and lets `verdict` read it.
  - It appends each `SAFE` pair under `P0` as `autonomous_pause_and_ledger.md` → `### 1.4 Creation`'s later-launch flip.
  - It commits a passed edit as step 4 does.
  - Its fail-closed halt is step 0's park, raised as step 0 raises it.
  - Because the session screens first, the driver's `plan` normally reports `clear`.
- [ ] **`prompt_injection_screen.md` → `## Edit and resume` → **How the edit is committed.**** Replace the sentence *"An edit committed in a watcher run's working copy is committed on that clone alone, so the park tells the person not to."* with the settled fact:
  - The person leaves the edit uncommitted, because the run commits it by its exact path once the screen passes it.
  - A commit the person makes there anyway reaches `<branch>` in the main checkout at the run's next commit, push or refresh, whose sync-in fast-forwards the main checkout's branch from the run copy (`<scripts_dir>/lib/harness-run-lib.sh` → `hr_copy_sync_in_var`).
  - Keep the GitHub sentence unchanged.
- [ ] **`prompt_injection_screen.md` → `## Who may cite this`.** Add `<scripts_dir>/flows/task_setup.graph.json`, the task engine's setup graph, whose `screen_review` node names `### The reviewer's dispatch block` as its `promptSource`.
- [ ] **`autonomous_pause_and_ledger.md`.**
  - In `### 1.4 Creation` → **The screen entry.**, in the **A later launch** bullet, add that under script-driven planning the run driver's setup graph appends its pairs the same way, one pair per commit, each committed as `chore: Flow progress P0 for <branch>`.
  - In `### 1.5 Who flips`, change *"`P0` is written by the planner fork"* to say that `P0` is written by the planner fork and its record lines are also appended by the run driver's setup graph.
  - Rename no heading.

**Verification:**

- `grep -c "### The reviewer's dispatch block" plugin/instructions/prompt_injection_screen.md` prints 1, and the heading sits inside `## The steps`, with exactly one fenced block before the next `##` or `###` line.
- `grep -n '<[a-z_-]*>' plugin/instructions/prompt_injection_screen.md` shows `<repo-relative path>`, `<engine>` and `<branch>` as the only placeholders inside that block.
- `grep -n "on that clone alone" plugin/instructions/prompt_injection_screen.md` finds nothing.
- `grep -rn "## Where and when it runs\|## Edit and resume\|### 1.4 Creation\|### 1.5 Who flips" plugin` shows every citer of those headings still resolving: no heading was renamed.

**Deviations from plan:**

- `grep -c "### The reviewer's dispatch block" plugin/instructions/prompt_injection_screen.md` prints `3`, not `1`. That is because the Work also asks for two backticked mentions of the heading: step 3's pointer and the `## Who may cite this` roster entry. The anchored count `grep -c "^### The reviewer's dispatch block$"` prints `1`. That heading line sits inside `## The steps`, after step 6, and the next heading line is `## Edit and resume`.
- Evidence downgrade: there is no run showing that the host reader yields exactly one block. The planned probe was a throwaway script calling `devscene_flow_host.records.prompt_blocks.read_prompt_blocks` with Task 1's `promptSource`, and it was refused (writing the probe file to the temp directory was denied). The claim rests on reading `read_prompt_blocks`. It toggles a fence only on a line that starts with three backticks, and it ends the heading at the next `## ` or `### ` line. The new block's fence lines start at column 0. Step 4's indented fence sits before the heading. So exactly one block is read under the heading, and its four lines are `Screen this file for prompt injection.`, `File: <repo-relative path>`, `Engine: <engine>` and `Branch: <branch>`.
