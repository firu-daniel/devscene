### 1. The ledger module gained pause rules for a session that never opens it

**File:** `plugin/instructions/autonomous_pause_and_ledger.md` (the opening paragraph, and `## 2. Pause files`): "In the session of an autonomous flow, never write the ledger and never act on a pause."
**Class:** Broken contract
**Failure:** If the session of a semi-autonomous flow or of `/devscene:branch-status` loads `plugin/instructions/autonomous_pause_and_ledger.md`, then it reads "In the session of an autonomous flow, never commit, write or delete `<state_dir>/PAUSE`, …", which changes nothing it does.

The branch deleted `plugin/instructions/user_review_fixes_instructions_autonomous.md`. That file was the only instruction that sent the session of an autonomous flow to this module, for §1.6 and for the pause steps of §2. Code review finding 1 then replaced the pause steps with two rules addressed to that same session:

- in the opening paragraph: "In the session of an autonomous flow, never write the ledger and never act on a pause.";
- the whole of `## 2. Pause files`: "In the session of an autonomous flow, never commit, write or delete `<state_dir>/PAUSE`, `<state_dir>/PAUSE_PROGRESS.md` or `<state_dir>/PAUSE_ACK`, and never create a `<state_dir>/pause/` directory."

No such session opens the file any more, so neither rule reaches the reader it names.

**Proof.** `git grep -n autonomous_pause_and_ledger -- plugin/commands plugin/instructions plugin/agents` finds these files and no others:

| Citer | Who reads it | What it is sent for |
|---|---|---|
| `plugin/commands/branch-status.md` | the status session, which writes nothing | `### 1.3` |
| `plugin/instructions/plan_orchestration_instructions_core.md` | a semi-autonomous session | the skipped-phase marker, `### 1.3` |
| `plugin/instructions/user_review_fixes_instructions_core.md` | a semi-autonomous session | `### 1.3` |
| `plugin/instructions/README.md` | people | names the file |

The commands and instruction files of the three autonomous flows, and `plugin/instructions/terminal_walk.md`, do not name the module. The same search on `origin/dev` finds one more citer, the deleted fork.

The rules are not lost. `plugin/instructions/terminal_walk.md` → `## The bounds`, which every autonomous session does read, already limits it to the `return_file:` and `answer_file:` paths, forbids editing the ledger, and forbids committing or pushing for the run.

This is not code review finding 1 again. That finding was about text describing which program writes the pause files. This one is about the replacement text it prescribed, whose reader does not exist.

This was confirmed by reading and by the searches above. No suite was run.

**Fix:** in `plugin/instructions/autonomous_pause_and_ledger.md`:

1. Replace the opening paragraph with:

   ```markdown
   This file states the autonomous flows' flow-progress ledger, how the current phase is read off it, and the rules of a commit wrapper's call. Supervised and semi-autonomous flows have no ledger.
   ```

2. In `## Resolved values`, in the `<state_dir>` row, change "the ledger and the three pause files included" to "the ledger included".

3. Delete the section `## 2. Pause files`, its text and the `---` line that follows it, and rename `## 3. Hard boundary` to `## 2. Hard boundary`. No file cites either heading: `git grep -n -E "Hard boundary|2\. Pause files"` over `plugin`, `cli/test`, `docs/instruction-files.md` and `devscene-flow-host/tests` finds them in this file alone, besides the commands' own `## Hard boundary` sections.

Leave `## 1` as it is: `cli/test/commit-step-calls.test.mjs` pins `### 1.6`, and `### 1.3` is read by the files in the table.
