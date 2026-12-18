### Task 14 — Bring the pause and self-pause protocol to the bar

**Goal:** Keep what a run does when it meets a `PAUSE` or an API overload, and cut what the watcher does, what was measured and why the files are shaped as they are.

**Depends on:** Task 2, which recorded or linked those notes in `docs/instruction-files.md` → `## 4. The ledger and the pause protocol`, and Task 13, which trimmed `### 1.4` to `### 1.8`.

**Where this task stops.** It edits `## 2. Pause/resume protocol` to the end of the file, and two rows of the `## Resolved values` table.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. Keep every instruction, fact and edge case it acts on.

**Fixed text.** Every heading, all cited by `§` number. The labels **Planning artifacts only**, **A round's set.** and **Dirty-tracked**, which forks cite. Sub-steps a to d of §2.2 and 0 to d of §2.5. Every command and log line.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`

**Work:**

- [ ] **`### 2.0` and `### 2.1`.** 2.0: replace the table and the text under it with what differs for the run: an operator, usage or job-time pause reaches it as `<state_dir>/PAUSE` and is honoured by §2.2, in a remote job too; an overload is the one pause it raises itself, by §2.5. 2.1: keep the four files with their role and who writes and removes each, and that none is ever committed. Cut the paragraph on why they are flat, keeping `never create a <state_dir>/pause/ directory`.
- [ ] **`### 2.2 Honoring a PAUSE …`.** Keep: check right after the STOP check; the bare `git status --porcelain`, with no pipe and no `-C`; how to read its lines; the three arms (planning artifacts, dirty-tracked, clean-tracked) with their steps; `Write` or `echo`, never `touch`; end the session, with no polling; never delete `PAUSE`, and never call `rm`; the **A round's set.** rule. Cut how the permission profile matches each command, the paragraph on `//` in permission rules, which a run never writes, and the granularity note.
- [ ] **`### 2.3 Resuming` and `### 2.4`.** 2.3: keep what a re-entered fork does. It reads `PAUSE_PROGRESS.md` as a hint and resumes by §1.7; when the launch prompt says there is no pause note, it resumes from §1.7 alone; a planning fork continues at the interrupted dispatch, or at the step the join led to. Cut the watcher's and the job's file handling, which `docs/watcher.md` and `docs/remote-execution.md` hold. 2.4: reduce to: `Write PAUSE_ACK only when you pause. It is what records the run as paused; a run that finishes never writes it.`
- [ ] **`### 2.5 Self-pause on sustained API overload …`.** Keep the trigger with its literal and the other codes; that it is no reviewer `FAIL` and advances no cap; the three attempts and the 60-second limit; that each attempt runs the safety contract and counts; steps 0 and a to d with the case of a set that partly returned; pausing whatever the tree state, with the dirty paths recorded; and that a verdict whose commit did not land is earned again. Replace the long warning with: `Never schedule a Monitor, sleep for minutes or end the turn meaning to continue: only PAUSE_ACK and ending the session survive an outage.` Cut the measurements and **Who resumes.**
- [ ] **`## 3.` and the token rows.** In `## 3.`, keep that flips and creation are Bash calls and count against no dispatch cap, and that the flow never pushes to a protected branch, merges or opens a pull request. Cut the rest. Then delete the `<worktree_glob>` row, whose last use was the `//` paragraph, and the `<protected_branches>` row if no line outside it still uses the token.

**Kept, and who needs it:**

| Kept text | Agent that goes wrong without it |
|---|---|
| No `-C` and no pipe on `git status` | An unattended fork whose call is refused, or that reads a filtered list and calls a dirty tree clean. |
| Never `touch`, never `rm` | The same fork, refused on the last step, which then ends with no `PAUSE_ACK` and reads as unfinished. |
| Dirty-tracked waits for the next commit | A fork that pauses between an implementer and its commit. |
| A set is never paused between its dispatches | A planner that pauses with half a round's reviews. |
| Overload pauses in any tree state | A fork that waits for a commit that cannot come. |
| The re-earned verdict | A resumed run that marks a QA test passed from the pause note. |

**Verification:**

- `git diff HEAD -- plugin/instructions/autonomous_pause_and_ledger.md` touches no heading and, above `## 2.`, only the two token rows.
- Every token in the table is used outside its own row.
- `git grep -n -E -e 'canonical-doc|§2\.[0-5]' -- plugin` — each citing sentence still finds what it cites.
- Each removed fact is in `docs/watcher.md`, `docs/remote-execution.md`, `docs/sandbox-verification.md` or `docs/instruction-files.md`. Keep a fact that is in none of them in the plugin file, and name it in the return. Edit no file under `docs/`.

**Deviations from plan:**

- `### 2.5` step c keeps what the `(API overload)` suffix is for: it tells this pause apart in the notification's log tail. A search of the four named documents found that fact in none of them.
- `### 2.3` also keeps that a resumed run does not reconcile the uncommitted edits a §2.5 pause can leave, but re-runs the unit. The resumed fork acts on it.
- Six of the seven selected tree guards ran in one single-file-command call naming all six files, rather than one call each. All passed.
