### 3. `terminal_loop.py` keeps its own copy of the unit decoder this branch made shared

**File:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` (`_picked`) — "the picked entry is not a word and an id"

This branch made `host/loop_prompts.py` → `state_unit` public so that `host/fix_loop.py` could decode a stored `[word, id]` pair with it. `_picked` in `terminal_loop.py` does the same decoding by hand: the same shape test, the same tuple and the same message, plus a `None` case. The module already imports from `loop_prompts.py`. `GateFixLoop.restored` shows the shared form.

Behaviour is the same today, so this is a tidy-up. `.claude/context/conventions.md` → `### Where a new responsibility goes` asks to import the owner instead of keeping a copy.

**Fix:** in `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py`:

1. Add `state_unit` to the import:

   ```python
   from devscene_flow_host.host.loop_prompts import EntryLoopExecutor, ReviewMemory, state_unit
   ```

2. In `TerminalLoop._restore`, replace `self.picked = _picked(stored[_PICKED_KEY])` with:

   ```python
   picked = stored[_PICKED_KEY]
   self.picked = None if picked is None else state_unit(picked, "the picked entry")
   ```

3. Delete the function `_picked`.

The message stays `the picked entry is not a word and an id`, which `devscene-flow-host/tests/test_terminal_loop.py` already asserts, so no test changes.
