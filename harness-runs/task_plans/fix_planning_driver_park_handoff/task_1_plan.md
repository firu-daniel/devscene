### Task 1 — Archive the answered pairs a stopped planning driver reports, in the watcher

**Goal:** When `devscene-planning-driver` exits `3` (a clean stop) and its stdout names answered pairs it delivered to a writer, the watcher archives those pairs and drops them from the run record's consumed set, in the same way it does on a hand-off. This applies to every stop kind, the pause and the undelivered self-pause included. A pair a paused drive already gave to a writer then never sits at the top level for a later launch to hand out again (finding 2), and the hand-off's engine session never reads it as a park to resume (finding 3).

**The contract this task defines, which Task 4 then emits.** On exit `3` the driver's stdout is:

- line 1, exactly `stopped: <kind>`, `<kind>` one of `park`, `pause`, `undelivered`, `stop`, `cap`, `kill-switch`. This is unchanged from today.
- line 2, **only when the drive delivered answered pairs**: exactly `consumed:` followed by ` <i>` for each delivered pair index (for example `consumed: 2`, `consumed: 1 3`).
- each line ends with a newline. A stop that delivered nothing is today's single line, byte for byte.

**Where this layer stops.** This task makes the watcher **read** the second line and act on it. It does not make the driver print it: that is **Task 4's** (`devscene-flow-host/src/devscene_flow_host/commands/planning_driver.py` → `answer`). Deciding which pairs count as delivered is **Task 3's**. Until Task 4 lands, the driver never prints line 2, and this task's watcher treats its absence as "nothing consumed". That is why the watcher can ship first without splitting the halves. The documents under `docs/` are **Task 6's**. The self-adopted copy `scripts/autonomous-watcher.sh` is not touched: it is re-rendered after merge (story index → `Manual setup required:`).

### Targets

- `cli/templates/scripts/autonomous-watcher.sh` — `planning_driver_run`'s exit-`3` arm, its function comment, and the header's `SCRIPT-DRIVEN PLANNING` bullets (`THE SEQUENCE`, `THE DRIVER'S ARGV`).
- `cli/test/watcher-planning-driver.test.mjs` — new cases and the header rule.

**Work:**

- [ ] `planning_driver_run`, the `3:*` arm. Split `pd_out` into its first line and an optional second line with parameter expansion over a newline (bash 3.2: no `mapfile`, no `readarray`). Keep the `stopped: undelivered` test on the **first line**, so `PLANNING_DRIVER_PAUSE_DETAIL` is still set when a second line follows. Keep the existing log line byte for byte: `planning driver stopped '<branch>' cleanly; classifying from its park, pause or ledger`. Then handle the second line in three cases, each ending in today's `return 0`:
  - **absent:** archive nothing.
  - **`consumed:` followed by digits and spaces only**, the same `*[!0-9\ ]*` screen the hand-off arm uses before any word is expanded: take the set through `indices_without "<rest>" ""`. When it is non-empty:
    - call `archive_answered_pair "$clar" "$i"` for each index;
    - run `registry_set "$branch" resumed_for_index "$(indices_without "$(registry_get "$branch" resumed_for_index)" "$consumed")" launch_answered_set "$(indices_without "$(registry_get "$branch" launch_answered_set)" "$consumed")"`, exactly as the hand-off arm does;
    - log `planning driver stopped '<branch>' after delivering answered pair(s) to a writer; archived: <set>`.
  - **anything else:** archive nothing and log `planning driver stopped '<branch>' with an unreadable consumed line; archived no answered pair`.
- [ ] Do the archive **before** `planning_driver_run` returns, so it runs before `classify_run_exit`. The pause arm of `classify_run_exit` keeps archiving nothing; this arm is what archives the pairs the driver *knows* it delivered. Do not touch `classify_run_exit` or `archive_answered_pair`. The non-pause arm's union archive still covers every other pair present at launch, and `archive_answered_pair` already tolerates a pair that is gone.
- [ ] Comments, stated once:
  - in `planning_driver_run`'s function comment, add after *"On its 0 the pairs it consumed are archived…"* that on its `3` the pairs named on the optional second line are archived and dropped the same way, before the stop is classified;
  - in the header's `THE DRIVER'S ARGV` bullet, extend the `3` status to the two-line form above;
  - in the header's `THE SEQUENCE` bullet, extend *"On the hand-off the watcher archives exactly the answered pairs the driver appended to a writer's prompt"* to the hand-off **and** a clean stop.
- [ ] `watcher-planning-driver.test.mjs`, the new cases, each reusing `pilotFixture`, `setDriver`, `writeQuestion`, `writeAnswer`, `seedRecord` and `armPauseResume` as the existing cases do:
  - **(a) the observed sequence, two passes on one fixture.** Pass 1: a top-level writer pair 2 (its question opening `Raised by: task-plan-writer (script-driven planning)`) and a Phase G pair 3, the record seeded so pass 1 launches. The driver answers `{ status: 3, stdout: 'stopped: pause\nconsumed: 2', files: { PAUSE_ACK } }`. Assert: pair 2 sits under `answered/`; pair 3 stays at the top level; the record is `paused`; neither `launch_answered_set` nor `resumed_for_index` contains `2`; the new log line appears once. Pass 2: `armPauseResume`, and the driver answers `{ status: 0, stdout: 'consumed:' }`. Assert: the calls end `setup`, `uv`, `engine`, and the engine's recorded `topLevel` holds neither `question_2.md` nor `answer_2.md`. That last check is finding 3's trigger, gone.
  - **(b) a park that consumed.** `stopped: park\nconsumed: 1` with a new `question_2.md` the driver leaves: pair 1 is archived and the run is `parked` on question 2.
  - **(c) an unreadable consumed line.** `stopped: pause\nconsumed: 1x`: nothing is archived, the record is `paused`, and the unreadable-line log appears once.
  - **(d) job mode.** Case (a)'s first pass through `f.job()` on a `pilotFixture(t, { layout: 'directory', qa: true })`, set up as the existing *"a job with the key on"* case is: pair 2 is archived there too.
- [ ] The suite's header rule: extend *"the hand-off archives exactly the answered pairs the driver's `consumed:` line names"* to say that a clean stop archives exactly the pairs its optional second `consumed:` line names, and nothing when the line is absent or unreadable. The existing one-line cases (`stopped: park`, `stopped: undelivered`) stay unchanged: they are the absent-line case.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes with cases (a)–(d) and every existing case unchanged. Read the TAP counts and the exit status, not a summary line.
- Case (a)'s second pass is the end-to-end proof for the story index's finding 3: the hand-off's engine session launches with no top-level copy of the pair a paused drive consumed.
- Case (c) is the proof for the second `Top risks:` entry: a non-digit index never reaches `archive_answered_pair`.
- Read the diff: `classify_run_exit` and `archive_answered_pair` are unchanged, and the hand-off arm's log line, `planning driver handed off '<branch>' (archived the answered pair(s) it consumed: …); launching the engine session`, is byte-identical.

**Deviations from plan:**

- Case (d) asserts the new log line appears **at least once**, not once: the job treats the stub's `PAUSE_ACK` as an overload self-pause and auto-resumes it twice (`REMOTE_AUTO_RESUME_MAX=2`), and the stub stops the same way each time, so the line is logged once per drive. Pair 2 is archived on the first drive; the later ones find it gone, which `archive_answered_pair` tolerates.
- Case (b) shows "parked on question 2" as the record's `parked` status plus `question_2.md` alone, unanswered, at the channel's top level: the record carries no field naming the parked question.
