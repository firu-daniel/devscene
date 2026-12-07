### 2. `docs/watcher.md` still says the driver's `consumed:` line names only pairs delivered to a writer

**File:** `docs/watcher.md` (`### Script-driven planning (opt-in pilot)`, the driver's exit table and the paragraph above it) — "each answered pair appended to a writer dispatch whose result the walk took"

**The problem.** This branch makes the run driver report a second kind of consumed pair. The implementation row's `run_entry_loop` returns `LoopOutcome.consumed`, which holds the answered escalations it delivered to a unit's `layer-implementer`. `engine_run._run_loop_row` folds them into `EngineOutcome.consumed`, and the command prints them on its `consumed:` line. `devscene-flow-host/README.md` → the exit table was updated to say so: *"or an answered escalation delivered to a unit's implementer"*. `docs/watcher.md` was edited on this branch (Task 15), but three of its statements still name writers only:

- the paragraph ending the sequence description: *"the watcher archives exactly the answered pairs the driver appended to a writer's prompt … which are the pairs it delivered to a writer or that answered a setup park; every other pair is the engine session's"*;
- the exit table's `0` row: *"` <i>` per delivered pair index — each answered pair appended to a writer dispatch whose result the walk took —"*;
- the exit table's `3` row: *"then, only when the drive delivered answered pairs to a writer, a second line `consumed:`"*.

Suppose an operator reads `docs/watcher.md` to learn why a Phase A park's answer left the clarifications directory after a drive. The page tells them the driver archives only writer and setup-park pairs, and that every other pair belongs to the engine session. That is now false for the implementation row. This is a description, not a step anyone follows, so it is a Should Fix.

**Fix.** In `docs/watcher.md`:

1. In the paragraph that begins **The sequence: the driver, then the engine session, in one launch subshell.**, replace *"which are the pairs it delivered to a writer or that answered a setup park; every other pair is the engine session's"* with *"which are the pairs it delivered to a writer, the answered escalations it delivered to a unit's implementer on the implementation row (`devscene-flow-host/README.md` → **The per-entry loop.**), or the pairs that answered a setup park; every other pair is the engine session's"*.
2. In the exit table's `0` row, replace *"each answered pair appended to a writer dispatch whose result the walk took"* with *"each answered pair appended to a writer dispatch whose result the walk took, or an answered escalation delivered to a unit's implementer"*.
3. In the exit table's `3` row, replace *"only when the drive delivered answered pairs to a writer"* with *"only when the drive delivered answered pairs to a writer or to a unit's implementer"*.

No test asserts this page's wording, so no test file runs for this fix.
