### Task 1 — Tell the user's files from those of a round's fix

**Goal:** `TaskFiles` can judge whose an uncommitted file is while a fix of a user-review round is implemented and reviewed, whichever route or round left the saved walk.

**What is there.** `TaskFiles` does this for a task run typed in a terminal. It keeps one open unit, what was uncommitted when that unit's agent went out, and what the agent changed. A fix differs in four ways: its graph `user_review_fixes` has two more nodes, `limit` and `review`; `Item 1` names a fix in every round; the branch's review files are inputs, as the task prompt is; and a headless run records a started fix in `host/open_fix.py`.

**Where this task stops.** It decides whose a file is. Tasks 3 and 4 call it for a fix and put files back.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/task_files.py`
- `devscene-flow-host/tests/test_task_files.py`

**Work:**

- [ ] `loop_units`: the first entry open in `HEAD`'s index is also the open unit at `limit` and `review`. Units are named by `park_unit` in place of `unit_label`: `Finding 1 of user-review round 2` for a fix, and the same name as today for every row without a `park_label`.
- [ ] `loop_units` at `pick`, on a row with a `findings_folder`: the recorded unit of this flow, else the unit `OpenFixStore` holds, while it is still the first one open in `HEAD`. A store that cannot be decoded means the first open one. A headless run that stopped before it picked a fix, with none started, leaves no unit open there.
- [ ] `TaskFiles` takes a keyword `fix_round: int | None = None`. With a number, every review file of the branch, of any round, present or deleted, belongs to the user as the task prompt does: it is never the run's, never shared, and is left out of a fix's commit.
- [ ] With `fix_round`, a record whose unit is not a fix of that round holds no open unit. Its `users` still count. An older round's interrupted fix is therefore neither put back nor committed by a later round.
- [ ] Update the module docstring, its list **What cannot be told apart** included: an edit made while an agent of a fix is out, one between a session that ended then and the next command, and one before a session takes over from a headless run that stopped inside a fix.

**Verification:**

- `test_task_files.py`, with literal names and paths: a saved walk at each of `limit`, `implement`, `review`, `advance`, `commit` and `pick`, with and without a matching record; the open-fix record present, absent, unreadable and naming a landed fix.
- A review file and the task prompt edited while an implementer is out: both are in the leave-out list and in neither `runs` nor `shared`.
- A record of round 1 with an open fix, read with `fix_round=2`: no unit is open, and every change is the user's.
- The cases already in the file keep their expected values.

**Deviations from plan:**

- `devscene-flow-host/src/devscene_flow_host/records/review_rounds.py` and `devscene-flow-host/tests/test_review_rounds.py` changed too. A deleted review file is recognised by its name alone, and that module owns the names' pattern, so `is_review_file` was added there.
- **Assumption:** at `pick`, `OpenFixStore` is also asked when a record of this flow names a unit that is no longer the first one open, not only when there is no such record. A headless run can land the recorded fix and start the next one, whose changes would otherwise count as the user's. Reversible: one condition in `loop_units`.
