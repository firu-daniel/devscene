### 2. The documentation says the run never commits or puts back a file the user changed, which is false across a change of route

**File:** `docs/cli.md` (**A task run typed in a terminal.** → **Changing routes.**) — "a headless run goes on where a session stopped, when both use the same checkout"

The **Your own changes.** item just above it says that the run neither puts back nor commits a file you changed, and names two exceptions: the task prompt, and a file edited while an agent writes it. **Changing routes.** then invites the user to go from one route to the other and names no risk to their edits. There is one in each direction:

- **A session takes over from a headless run.** `read_planning_start` finds a saved walk with no matching record and answers `other_route`, and `_judged` then counts every uncommitted plan and review file as the run's. An edit the user made after the headless run had already stopped is therefore committed with the next round, and no question is asked. A probe confirmed it: with a headless run's saved walk, no record and an edited, committed story index, `users_planning_files` names nothing.
- **A headless run takes over from a session.** In a run copy its planning row first calls `prepare_drive`, whose `restore-run-copy.sh` puts every file outside `<stateDir>/` back to the branch tip and removes the untracked ones. It then commits the plan and review files as they are on disk. This was confirmed by reading `host/planning_run.py` → `_entry` and the script's header, not by a run.

Treating those files as the run's is the plan's decision (Task 3), because the run cannot tell a headless run's leftover drafts from the user's edits. What is missing is the warning. Three other places describe the first case as an edit made "while a headless run had the branch", which reads as if an edit made after that run stopped were safe.

**Fix:** change text only, no behaviour.

1. In `docs/cli.md`, **Changing routes.**, add after its last sentence, "Let one route stop before you start the other.":

   > Commit your own changes before you change routes. A session that takes over from a headless run counts every uncommitted plan and review file as the run's and commits it without asking. A headless run that takes over in a run copy does the same, and it also puts every file outside `<stateDir>` back to the last commit and removes new ones.

2. In the same file, **Your own changes.**, add as the last sentence: "A change of route is another exception (**Changing routes.**, below)."

3. In `devscene-flow-host/src/devscene_flow_host/host/planning_files.py`, module docstring, under *"What cannot be told apart, and counts as the run's:"*, replace "An edit made while a headless run had the branch." with "An edit made before a session takes over from a headless run, also one made after that run stopped."

4. In `devscene-flow-host/README.md`, **What cannot be told apart**, replace "and an edit made while a headless run had the branch" with "and an edit made before a session takes over from a headless run, also one made after that run stopped".

5. In `docs/flow-graph-walker.md`, `### A task run's start and planning typed in a terminal`, in the item that opens **The run asks about the plan and review files the user changed before a commit would hold one**, replace "and one made while a headless run had the branch" with "and one made before a session takes over from a headless run, also after that run stopped".
