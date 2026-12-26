### 2. The scratch directory's README does not name the session's notes, and calls the directory's steady state empty

**File:** `cli/templates/state-dir/scratch/README.md` — "It is the second named exception to"; and its self-adopted copy `harness-runs/scratch/README.md`, at the same text

This branch gives `<state_dir>/scratch/` a new kind of file. The session of a task run typed in a terminal writes `<state_dir>/scratch/session_observations/<branch>.md` during the interactive tests (`plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override I — improvement observations intake (autonomous fork only)`), and the flow host reads it at the observations step and then removes it (`devscene-flow-host/src/devscene_flow_host/records/session_notes.py` → `SESSION_OBSERVATIONS`).

The README lists every other file in the directory that is not a probe, and says that the steady state is empty and that deleting is the whole of the housekeeping. An operator who clears the directory between the interactive tests and the observations step, for example while a run is paused or waits on a question, follows that text and loses the notes. The file is ignored by git, so there is no other copy, and nothing reports the loss. The plan's `## Scope register` has no row for either copy.

This is confirmed by reading alone: the two READMEs, `Override I`, `records/session_notes.py` and `host/observations_step.py` → `_take_over_session_notes`.

**Fix:** in `cli/templates/state-dir/scratch/README.md`, insert this paragraph, with a blank line on each side, directly after the paragraph that ends `It is the second named exception to *"nothing depends on a probe file's name"*.`:

```markdown
The session of a delivery run typed in a terminal notes what went wrong in the interactive tests in `<state_dir>/scratch/session_observations/<branch>.md`. The harness's flow host adds those notes to the branch's improvement observations near the end of the run, and then removes the file. It is the third named exception. **Do not delete it while the run is unfinished**: it is the only copy of those notes.
```

Make the identical edit in `harness-runs/scratch/README.md`, so that the two files stay byte-identical.
