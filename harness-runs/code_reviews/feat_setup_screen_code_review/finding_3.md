### 3. `prompt-injection-screen.sh`'s header still names the orchestrating session as its only caller and verdict writer

**File:** `cli/templates/scripts/prompt-injection-screen.sh` (header comment) — "# WHO RUNS IT. The orchestrating session, as"; and its byte-identical self-adopted copy `scripts/prompt-injection-screen.sh`

This branch gives the screen script a second caller. The run driver's setup row runs `plan`, `park` and `verdict` as the main checkout's copy and parses their output fail-closed (`devscene-flow-host/src/devscene_flow_host/host/screen_calls.py` → `run_plan`, `run_park`, `run_verdict`). It also writes the verdict file itself (`host/screen_dispatch.py` → `ScreenReplySink`). `docs/watcher.md`'s row for the script was updated to say so. The script's own header was not, and still says:

- `# WHO RUNS IT. The orchestrating session, as` …
- `# VERDICT — parse prompt-injection-reviewer's return, which the orchestrator` / `# wrote to <verdict-file>, …`

The header is where a maintainer changing a verb's output grammar looks for who depends on it (its **PLAN**, **PARK**, **VERDICT** and **EXIT CODES** sections, and the `READERS OF THESE STRINGS — a rename here is an edit there` paragraph). Here is what happens to a maintainer who rewords a `plan:` summary line or the `verdict: SAFE` line and checks the callers this header names. They update `plugin/instructions/prompt_injection_screen.md` and miss `host/screen_calls.py`, whose parser then rejects every answer. Every driver launch then parks at `task_setup screen_plan` (or `screen_verdict`) through `ScreenCallError`.

**Fix:** make the same three edits in `cli/templates/scripts/prompt-injection-screen.sh` and in `scripts/prompt-injection-screen.sh`, so the two copies stay byte-identical.

1. Replace these three header lines

   ```
   # WHO RUNS IT. The orchestrating session, as
   # `bash <scriptsDir>/prompt-injection-screen.sh <verb> …` from the repository
   # root, allow-listed by this file's row in `cli/src/generators/outerLoopScripts.ts`.
   ```

   with

   ```
   # WHO RUNS IT. The orchestrating session, as
   # `bash <scriptsDir>/prompt-injection-screen.sh <verb> …` from the repository
   # root, allow-listed by this file's row in `cli/src/generators/outerLoopScripts.ts`;
   # and, under script-driven planning, the run driver's setup row, which runs
   # `plan`, `park` and `verdict` as one fixed argument vector and parses their
   # output (`devscene-flow-host/src/devscene_flow_host/host/screen_calls.py`).
   ```

   The next line, "# It runs the MAIN checkout's copy, never a run copy's: …", stays unchanged.

2. Replace these two header lines

   ```
   # VERDICT — parse prompt-injection-reviewer's return, which the orchestrator
   # wrote to <verdict-file>, for the one file <path>. Fails closed: only the exact
   ```

   with

   ```
   # VERDICT — parse prompt-injection-reviewer's return, which the orchestrator,
   # or the run driver's setup row, wrote to <verdict-file>, for the one file
   # <path>. Fails closed: only the exact
   ```

   The next line, "# SAFE object passes. …", stays unchanged.

3. Directly after the header line

   ```
   #   → `## Clarification channel — file format (canonical, single source of truth)`.
   ```

   (the last line of the `READERS OF THESE STRINGS` paragraph), insert

   ```
   #   The `plan`, `park` and `verdict` stdout lines and exit codes are also parsed,
   #   fail-closed, by devscene-flow-host/src/devscene_flow_host/host/screen_calls.py,
   #   which mirrors the `Raised by:` line as SCREEN_ORIGIN.
   ```

This is a comment-only edit to a shell asset. It creates and edits no test file, so the fix runs no test file of its own, only the tree guards its change selects.
