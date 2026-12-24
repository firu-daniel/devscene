### Task 18 — Record the decision in the flow-graph document

**Goal:** `docs/flow-graph-walker.md` records that every headless run takes the run driver, and no undated text there calls the driver opt-in or tells a reader to turn it on.

**Depends on:** Task 6, which removed the setting from the watcher and renamed its header section to `EVERY HEADLESS RUN TAKES THE RUN DRIVER.`, and Task 14, which renamed `docs/watcher.md` → `### Script-driven planning (opt-in pilot)` to `### Script-driven planning`.

**What to record.** Three decisions from the task prompt:

- 2026-11-23: the driver becomes the default for headless runs, the watcher's and GitHub's alike.
- 2026-12-19: this is done by removing the setting, not by changing its default. No setting sends a headless run back to an orchestrator session.
- 2026-12-24: the setting was released in 0.7.2, so a configuration that still holds it, with any value, keeps working, the value changes nothing, and the user is told it can be deleted.

What stays: a driver that is not ready logs its line and the run goes to an engine session, and the hand-offs stay. A later branch removes both. Flows started from a terminal keep the orchestrator.

**Dated entries keep their text.** The many paragraphs that open **Decision 2026-12-…** or **Changed 2026-…** and say *"With `execution.scriptDrivenPlanning` on"* are records of what was decided then. Do not edit them or the bullets under them.

### Targets

- `docs/flow-graph-walker.md`

**Work:**

- [ ] `### Which runs when`: add a last entry, **Changed 2026-12-24 (`feat_driver_for_every_headless_run`).**, with the decisions above. Say that it replaces the undated **Decision.**, **Reason.** and **Cost.** at the top of that section, and that every later *"With `execution.scriptDrivenPlanning` on"* in this document now reads as *on a headless run*. Mark those three undated paragraphs as the decision that held until that date, so they read as a dated record.
- [ ] The document's opening (**What it owns.**) and the introduction of `## 5. The two drivers`: drop *opt-in*, say that the watcher's driver runs every headless run, and correct the link to the renamed heading in `docs/watcher.md`. The title may keep *the planning pilot's decisions*, since it names a finished project.
- [ ] `### Not yet measured, and the hand step that measures it`: the hand step tells the reader to turn the key on and fences a `config set` command that is now refused. Remove both; a dropped task prompt takes the driver without them. Keep the measured values, their dates and the other fenced commands.
- [ ] Read the undated text of §5 for any other instruction or statement that depends on the setting, and bring it in line. `### Why the driver is three watcher-sourced libraries` is marked superseded and stays.

**Verification:**

- `git grep -n -i "config set execution.scriptDrivenPlanning\|opt-in run driver\|opt-in pilot" -- docs/flow-graph-walker.md` prints only text inside the paragraphs now marked as holding until 2026-12-24.
- Every remaining line that names `execution.scriptDrivenPlanning` is inside a dated entry or a section that opens with one.
- `git diff` shows no change to a paragraph that opens with an earlier date.
