### 4. Two READMEs say a dropped filename picks the engine command

**File:** `README.md` — "The filename picks the engine command, the working-copy strategy and where the file lands."; `cli/templates/state-dir/autonomous_inbox/README.md` — "it selects the engine command, the working-copy strategy"

A drop no longer selects a command. It selects one of the run driver's engines, `task`, `user_review` or `docs`, and the watcher starts the driver for it. The watcher's header and `docs/watcher.md` → `## 1. The loop in one page` were corrected on this branch. These two files use the wording "engine command", which the story's derivation commands do not match, so they have no row in its register. Confirmed by reading.

**Fix:**

- `README.md`: replace "The filename picks the engine command, the working-copy strategy and where the file lands." with "The filename picks the engine (`task`, `user_review` or `docs`), the working-copy strategy and where the file lands."
- `cli/templates/state-dir/autonomous_inbox/README.md`: replace "it selects the engine command, the working-copy strategy and where the dropped file lands" with "it selects the engine (`task`, `user_review` or `docs`), the working-copy strategy and where the dropped file lands".

Leave the self-adopted copy `harness-runs/autonomous_inbox/README.md` alone: it is re-rendered after the merge.
