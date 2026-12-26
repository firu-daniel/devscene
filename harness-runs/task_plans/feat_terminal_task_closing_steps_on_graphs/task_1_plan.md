### Task 1 — Hold a typed run's observations between two calls

**Goal:** `Observations` can serve a run typed in a terminal: one drive spread over several processes, with the branch's observations file untouched until the run's own step writes it.

**Why it is needed.** A headless drive holds its entries, its session table and its tallies in one process, and writes the file at each change. In a typed run every call is a process of its own, and the file lies in the user's checkout. One typed `run` with the `returned` calls after it is the counterpart of one headless launch, so it gets one `# Run driver — <ts>` section.

**Where this task stops.** Nothing binds a typed run's observations yet. Task 8 does, with the record a headless run of the same branch uses. Task 3 calls `release` from the closing step, and Task 4 asks `users_edit`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/observations.py`
- `devscene-flow-host/tests/test_observations.py`

**Work:**

- [ ] `ObservationsTarget` gains `users_checkout: bool = False`. With it set, the file is read as today, so `add_once` and `report_stale` still see what it holds, but not written, created or trimmed until `release()`. `commit` releases by itself. Without the flag `release()` does nothing, and every byte a headless drive writes stays as it is. `suspend()` ends a call: it starts the drive when only held entries exist, saves the record and commits nothing. `finish()` with the flag commits as today, except when `users_edit()` holds: then it logs one line that names the file, commits nothing and keeps the record.
- [ ] With the flag, the record gains a `drive` key beside `text` and `running`: the drive's heading, the recovered text of earlier drives, each entry with its key and whether it is committed, the refused tally, the stale items, the session table, the running sessions, each with its session number, node and agent, the last session number given, the interrupted sessions, whether a restore was noted, and whether this drive creates the file. `text` keeps its meaning, every entry not yet committed under its drive's heading, so a headless `start` reads this record as one of its own and needs no change.
- [ ] `start()` begins a new drive from such a record: its `text` is recovered and its `running` are the interrupted sessions, as today. The new `resume()` goes on with the drive the record holds; a missing or undecodable `drive` is one log line, and then `start()`. `abandon_sessions()` ends the rows still `running` as `abandoned` and leaves none running.
- [ ] A typed drive numbers its sessions itself, from 1 and on across its calls, never by `Launch.seq`: the dispatch counter goes back to 0 between rows, so its numbers come again within one drive. `hand_out(node, agent) -> int` puts a session in the table as `running` under the next number and returns it; a node that still has a session running keeps that one. `running_session(node) -> int | None` gives the number a later call ends the row under. One node never has two sessions out, so node and number are one to one while an agent is out. `session_started` and `session_ended` keep their signatures and what they do for a headless drive.
- [ ] `users_edit() -> bool`: whether the file on disk differs from `HEAD` by anything but the run's own text. The run's are the headings `# Run driver — …`, the closing label, and entries the record holds under the same heading. `HEAD`'s own sections and entries must all be there, unchanged and in order. An entry kept by `put` counts by its `## ` line, since the record is written before the file. A deleted file is the user's edit.

**Verification:**

- `test_observations.py`, each step with a new object over the same record: a drive of three calls gives the text one headless drive with the same events gives; two typed drives give two sections; an entry repeated in two calls stays twice, and a `put` entry once.
- Sessions handed out and ended over several calls get the numbers 1, 2, 3 and one row each; a session still out in one call is found by its node in the next; after `abandon_sessions()` the same node gets a new number.
- The file's bytes, and its absence, are the same before and after every call until `release()`.
- Takeovers: a record a typed call left, read by a headless `start`; and a record and a file a killed headless drive left, read by a typed `start`. In both every entry lands once, and the sessions left running make the entry about redone work.
- `users_edit()`: false for a file of each route's own making, before and after a refused commit; true for a changed word, a removed entry, an added entry the record lacks, and a deleted file.
- Every older case of the file passes unchanged.

**Deviations from plan:**

- The plan counts a `put` entry by its `## ` line alone. Implemented narrower in `users_edit`: it must also have an entry's four-line form, and once committed it must be unchanged. Otherwise words the user adds under the run's last entry, which is often the session table, would be committed as the run's.
- **Assumption:** with the flag the record is written on every change and when a drive starts, also with an empty `text`, and a landed commit leaves it in place. Otherwise a first call with no entry would lose the drive's heading, and a call after the commit would lose its drive. Reversible: only `_save_record` decides it, and a headless `start` reads an empty `text` as no entries.
- **Assumption:** an entry of the drive that was committed and that the file no longer holds is not written again, because the user took it out. Reversible: one condition in `_with_owned`.
