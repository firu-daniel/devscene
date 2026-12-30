### 1. The pause section of the ledger module now describes the flow host instead of instructing its reader

**File:** `plugin/instructions/autonomous_pause_and_ledger.md` (`## 2. Pause/resume protocol`) — "append-only pause note, a **hint** only: the ledger is authoritative"
**Class:** Broken contract
**Failure:** If the `/devscene:branch-status` session loads `plugin/instructions/autonomous_pause_and_ledger.md`, then it reads "the flow host; on a headless run, the run driver" and "on a headless run, the watcher at the resume", which changes nothing it does.

The branch removed `### 2.2` to `### 2.5`, the only steps under `## 2` that a session followed, and rewrote what was left into a description of which program writes and removes each pause file. No agent acts on it. The file's other citers in `plugin/` go to `### 1.3`, or to the file for the ledger's skipped-phase marker, and the opening itself says that a session neither keeps the ledger nor honours a pause. The added text is:

- in the opening: "The flow host, and on a headless run the run driver, keeps the ledger and honours a pause";
- in `### 2.0`: "with no `PAUSE` file";
- in the table of `### 2.1`: "; on a headless run, the watcher at the resume", ", a **hint** only: the ledger is authoritative", "the flow host; on a headless run, the run driver" (twice), "nobody", ", on either trigger" and "on a headless run, the watcher at the resume".

The one rule a session can follow is the last sentence of `### 2.1`: it touches none of the three files. The facts in the table already have homes for people: `docs/watcher.md` → `## 4. Pausing, parking and the usage gate`, `plugin/docs/AUTONOMOUS_FLOW.md` (the paragraph that opens "The run's side of a pause is a checkpoint") and `docs/instruction-files.md` → `### The pause files`.

`docs/watcher.md` also still says that this module defines "what a run must do before it yields", which the branch made false by removing those steps.

**Fix:**

1. In `plugin/instructions/autonomous_pause_and_ledger.md`, replace the opening paragraph ("This file states the autonomous flows' flow-progress ledger, …") with:

   ```markdown
   This file states the autonomous flows' flow-progress ledger, how the current phase is read off it, and the rules of a commit wrapper's call. In the session of an autonomous flow, never write the ledger and never act on a pause. Supervised and semi-autonomous flows have no ledger and no pause files.
   ```

2. In the same file, replace everything from the heading `## 2. Pause/resume protocol` up to, but not including, the `---` line before `## 3. Hard boundary` with:

   ```markdown
   ## 2. Pause files

   In the session of an autonomous flow, never commit, write or delete `<state_dir>/PAUSE`,
   `<state_dir>/PAUSE_PROGRESS.md` or `<state_dir>/PAUSE_ACK`, and never create a `<state_dir>/pause/` directory.

   ```

   Leave `## 1` and `## 3` as they are.

3. Bring the documents that name this module as the owner of the pause protocol in line:
   - `plugin/docs/AUTONOMOUS_FLOW.md`, the table row that opens "| Pause/resume protocol and the flow-progress ledger": change its first cell to `The flow-progress ledger a resumed run reads back, and the rules of a commit call`.
   - `plugin/docs/AUTONOMOUS_FLOW.md`, the paragraph that opens "`${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` is canonical for the ledger schema": change its first sentence to end `is canonical for the ledger schema, for how the current phase is read off the ledger and for the rules of a commit call.` Keep the rest of the paragraph.
   - `plugin/instructions/README.md`: change "and the pause protocol (`plugin/instructions/autonomous_pause_and_ledger.md`)" to "and the flow-progress ledger (`plugin/instructions/autonomous_pause_and_ledger.md`)".
   - `docs/instruction-files.md` → `## 4. The ledger and the pause protocol`: change "is the one definition of the flow-progress ledger, of how the current phase is read off it and of what the pause files are." to "is the one definition of the flow-progress ledger and of how the current phase is read off it."
   - `docs/remote-execution.md`, the paragraph that opens "It cites rather than restates.": change "the pause/resume protocol is `plugin/instructions/autonomous_pause_and_ledger.md`;" to "the flow-progress ledger a resumed run reads is `plugin/instructions/autonomous_pause_and_ledger.md`'s;".
   - `docs/watcher.md`, the paragraph that opens "**The protocol is not defined here.**": replace it with:

     ```markdown
     **The run's half is not defined here.** `plugin/instructions/autonomous_pause_and_ledger.md` is the canonical definition of the flow-progress ledger a resumed run picks up from. The flow host writes the pause note and the ack before a run yields (`devscene-flow-host/src/devscene_flow_host/host/run_records.py`). The four sentinels are flat under `<state_dir>/`. This section describes only the watcher's side of that lifecycle.
     ```

This was confirmed by reading: a `git grep` for the module's name and for the removed text over `plugin`, `cli`, `docs` and `devscene-flow-host` shows no agent, command, instruction or test that depends on `## 2`.
