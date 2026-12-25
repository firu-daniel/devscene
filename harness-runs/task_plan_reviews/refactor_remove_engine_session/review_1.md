# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_7_plan.md` — the cores bullet orders two edits and then forbids them**
   The third Work bullet asks for three edits and closes with a ban on changing anything under a heading that holds a fenced prompt. Two of the three edits sit under such a heading:
   - The G.2 sentence ("A run resumed in a new GitHub job starts from a new checkout, …") is in the `questions` / `blocker` item under `### G.2 Write and review the test fix plan` of `plugin/instructions/plan_orchestration_instructions_core.md`. That heading holds the fenced block `Write the test fix plan. Branch: <branch>. …`.
   - "Run this step in a headless round too, and when `R4` is `[-]`." is under `### QA.0 Update the UI-test plan` of `plugin/instructions/user_review_fixes_instructions_core.md`. That heading holds the fenced block `Augment the UI-test plan. Branch: <branch>. …`.

   The task's own verification grep also requires that `GitHub (Actions )?job` has no hit in `plugin/instructions`, which the ban makes impossible. The flow host cuts the fenced blocks by heading, so what has to stay is the heading and the block, not the prose around them.
   **Raised against:** "Change nothing under a heading that holds a fenced prompt, nor the `fixable: 0` park's routes, which the driver renders."
   **Must hold:** the bullet's limit protects only what the run driver reads (the headings, the fenced prompt blocks, the inline heartbeats and the `fixable: 0` routes), and permits each edit the same bullet asks for.
   **Class:** Wrong build
   **Failure:** If the implementer obeys "Change nothing under a heading that holds a fenced prompt", then the new-GitHub-job sentence stays in G.2 and "in a headless round too" stays in QA.0, and the task's `GitHub (Actions )?job` verification grep still reports `plan_orchestration_instructions_core.md`.
   **Fix:** In `task_7_plan.md`, third Work bullet, replace the ban with one on the protected text: keep every heading that holds a fenced prompt, the fenced blocks, the inline `Heartbeat:` text and the `fixable: 0` park's routes byte for byte. Say that the G.2 and QA.0 prose edits named in the bullet are made outside those blocks.

2. **`task_5_plan.md` / `task_7_plan.md` — text that only a headless engine session would read is scheduled in no Work bullet**
   The task prompt's Done-when says that the plugin's commands and instructions hold no such text. These passages are in files the two tasks already edit, but no bullet and no verification grep reaches them:
   - `plugin/instructions/autonomous_pause_and_ledger.md` → `### 2.0`: "a remote job's time budget each reach the run as `<state_dir>/PAUSE`, in a remote job too". Only a session running inside a GitHub job meets this. Task 5 names §1.3, §1.4, §1.5 and §2.3 only.
   - The same file, §1.6, the `refused` value: "its record fails the run through the watcher". Task 7 drops this statement from both forks, which cite §1.6 for it, but nobody drops it from §1.6.
   - `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.1 Run the gates` step 2 and `### D.2 Done summary`'s Run gates bullet: "after a pause or a stall-watchdog restart". The watchdog restarts only runs that the watcher launched, so no terminal session is ever re-entered that way. Task 7 names neither place.
   **Raised against:** "Ledger §1.4, §1.5 and §2.3: a fork that creates or re-seeds a ledger writes `remote-skipped: none`, reads no launch prompt, and seeds `[-]` from the `phases.*` flags alone."
   **Must hold:** after Tasks 5 and 7, the ledger module and the orchestration core state no pause trigger, push consequence or re-entry route that only a session launched by the watcher could meet, and each of the passages above has one owning task.
   **Class:** Wrong build
   **Failure:** If the implementer follows Tasks 5 and 7 as written, then `git grep -nE 'remote job|through the watcher|stall-watchdog' -- plugin/instructions` still reports `autonomous_pause_and_ledger.md` and `plan_orchestration_instructions_core.md`, and the prompt's "hold no text that only a headless engine session would read" is not met.
   **Fix:** In `task_5_plan.md`, extend the ledger bullet to §1.6's `refused` value (it needs no action) and to §2.0 (drop the remote job's time budget and "in a remote job too"; keep the pauses a terminal session can meet). In `task_7_plan.md`, extend the cores bullet to the two "stall-watchdog restart" mentions and keep the re-entry after a pause. Add the grep above, or its share for each task's files, to each `**Verification:**` list.

## Should Fix
1. **Scope register — sites no derivation entry reaches, and one wrong disposition.** All are descriptions and no step fails.
   - Not reached: `README.md` ("The filename picks the engine command, …"); `cli/templates/state-dir/autonomous_inbox/README.md` ("it selects the engine command, …") with its self-adopted copy `harness-runs/autonomous_inbox/README.md` (`no-change`, as rows 7 and 8); and `.claude/context/plugin.md` ("a slash command a user or the watcher invokes"), a conventions document, so `no-change` and recorded in `corpus_staleness`.
   - Row 63, `plugin/commands/branch-user-review.md`, is `no-change`, but that command tells the user that the watcher launches the user-review command. Round 0 raised this too. The fixes fork's `<next_step_note>` says the same and Task 7 does not name it.
   - A strictly wider entry A adds `engine command` and `user or the watcher invokes` to its pattern. Every further file it reaches then needs a row.
2. **`task_5_plan.md` and `task_15_plan.md` — the docs engine still says that a fail-closed halt parks.** Task 6 makes the screen's step 0 report and end with no question file. `plugin/commands/branch-start-docs-autonomous.md` (**No clarification channel.**) says that the screen "parks on `UNSAFE` and on a fail-closed halt", and `docs/instruction-files.md` says "A halt of step 0 parks in the docs engine too". Name the first in Task 5 and the second in Task 15.
3. **`task_10_plan.md` — a third literal in `test_ledger_creation.py`.** The bullet says to update "the two expected ledgers". `test_a_remote_skipped_qa_seeds_e_and_never_p2` also asserts `"- remote-skipped: qa   (from the launch prompt's" in rendered`, and fails once the template changes. The task's verification catches it, but the bullet should name it.
4. **`task_4_plan.md` — comments in the `cli` layer that no task owns.** `cli/src/core/mainRepoAnchor.ts` says the export sets the variable "for every session the watcher launches", the header of `cli/templates/scripts/autonomous-format-stream.sh` names the watcher as what starts the agent CLI, and the `pause_note_stale` comment in `cli/templates/scripts/lib/harness-run-lib.sh` speaks of what a resume may name.
5. **`task_14_plan.md` — the workflow park point in `docs/remote-execution.md`.** That document cites the task fork's **A workflow park point.** for where to commit "in each" of a local run and a job. Task 7 removes the job from that paragraph, so the citation needs a new target or has to go.

## Nice to Have
1. **`task_8_plan.md`** — `plugin/docs/AUTONOMOUS_FLOW.md` → `## Out of scope in this release` calls the watcher "a thin adapter over the engine commands", and `ARCHITECTURE.md` quotes it. Name the sentence in Tasks 8 and 15 so that the quote and its source stay in step.
