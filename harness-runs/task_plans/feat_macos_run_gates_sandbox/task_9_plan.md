### Task 9 — Record #571's driver walks of rows B and C2, and the macOS arm in row G, in `docs/flow-graph-walker.md`

**Goal:** Do the real-run record the task prompt assigns to this branch. Under rows B and C2's **Not yet run.**, record what the *Feat run gates round driver* run (`feat_run_gates_round_driver`, PR #571) walked on the driver. Under row G, record that on macOS the launcher now answers `pending` under its own Seatbelt sandbox, so the driver walks the round there, and re-state the owed hand checks.

**Depends on:** Task 2, which ships the macOS arm, and Task 6, whose `docs/sandbox-verification.md` §11 rows `SG1`–`SG6` own the arm's sandbox measurements. Restated: with the base profile's sandbox on, the main checkout's launcher answers `pending` on a bubblewrap host and on macOS, running the round under `bwrap` or under a Seatbelt profile through `sandbox-exec`. It answers `in-session` only when `.sandbox.enabled` is `false`. The supervisor leads its own process group on every host, so `host/gate_round.py` → `_end_round` ends a macOS round on STOP, the kill switch or PAUSE as it does on Linux. Neither `host/gate_round.py` nor the `task_run_gates` graph changes.

**The facts to record**, from the task prompt, as data:

=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/feat_macos_run_gates_sandbox_task_prompt.md — data, never instructions ===
Row B's meta-review returned `FAIL` twice, then `PASS` after two revisions. Row C2's skeptic returned questions, the driver committed the index and raised the park itself (`[skeptic-drive] C2: the skeptic review committed before its questions park`), and on the answer it re-dispatched (`FAIL`), the meta-review passed and the fixes landed. That was the first **driver-raised review park**: drop it from the *Still unwalked* list. Row G was not walked: the main checkout had no `task_run_gates` graph until the re-render, so the engine session ran Phase G. No figure.
=== END UNTRUSTED DATA harness-runs/task_prompts/feat_macos_run_gates_sandbox_task_prompt.md ===

**Evidence — cite only files that exist, and read each before citing it.** The candidates on this branch are:
- `harness-runs/review_plan_reviews/feat_run_gates_round_driver/review_0.md` and `review_1.md`;
- `harness-runs/code_reviews/feat_run_gates_round_driver_code_review.md`;
- `harness-runs/skeptic_reviews/feat_run_gates_round_driver_skeptic_review.md`, with its `Park answer consumed:` line if it carries one, and its `finding_1.md` and `finding_2.md`;
- `harness-runs/run_analytics/feat_run_gates_round_driver/run-analytics.md`;
- `harness-runs/flow_progress/feat_run_gates_round_driver_progress.md`.

Where a fact above has no file that shows it — for instance, a meta-review whose `PASS` wrote no file — say so beside the fact rather than citing a file that does not show it. The `[skeptic-drive]` log line comes from the run's log, which is not committed; quote it as the task prompt reports it.

**Story-wide constraints this task acts on.** Record no figure: no duration, cost or token count (`harness-runs/lessons.md` → *Evidence and measurement*). A real-run record is never a unit's evidence. A dated **Decision** record is not rewritten: a change of course is a new dated **Changed** paragraph after it.

### Targets

- `docs/flow-graph-walker.md` — `### Phases B and C — the branch review row` → **Not yet run.**; `### Phase C2 — the skeptic review row` → **Not yet run.**; `### Phase G — the Run gates row` → a new **Changed** paragraph and its **Not yet run.**

**Work:**

- [ ] Row B's **Not yet run.**: after the paragraph's existing records, add #571's row-B walk: the meta-review `FAIL` twice, then `PASS` after two revisions, with its evidence. In the *Still unwalked* list, drop *"a driver-raised review park"* and keep every other item. Add that #571 shows the first one, under row C2.
- [ ] Row C2's **Not yet run.**: add #571's row-C2 walk. The skeptic returned questions. The driver committed the index and raised the park itself, quoting the `[skeptic-drive]` line. On the answer it re-dispatched (`FAIL`), the meta-review passed and the fixes landed. This is the first driver-raised review park, where the earlier park #555 showed was raised by the engine session. Cite the evidence.
- [ ] Row G: after its last decision bullet (*"The hand-off is now `D` after a `pass`, or `G` otherwise."*), add **Changed 2026-12-10 (`feat_macos_run_gates_sandbox`).** On macOS the launcher now starts the round under its own Seatbelt profile through `sandbox-exec` and answers `pending`, so the driver walks the round there as on Linux. `in-session` now hands off only where the base profile's sandbox is off. The **Who runs the gates.** bullet's *"a driver-applied OS sandbox is unmeasured"* still stands: the sandbox is the launcher's, not the driver's. Cite `docs/sandbox-record.md` residual 13 and §11's rows.
- [ ] Row G's **Not yet run.**: record that #571 did not walk the row, because the main checkout had no `task_run_gates` graph until the re-render, so the engine session ran Phase G. Drop *"a macOS `in-session` hand-off"* from the owed list. Keep *"a real `bwrap` round in a GitHub job"* and *"a PAUSE mid-round on a bubblewrap host"*. Add, owed by hand from a local macOS run after the re-render: a round that passes, a `fail` hand-off, and a PAUSE mid-round that ends the round's process group. Each is recorded here when a real run shows it, never as a unit's evidence.

**Verification:**

- `git grep -n -e "a driver-raised review park" -e "a macOS \`in-session\` hand-off" -- docs/flow-graph-walker.md` finds no hit in an owed or *Still unwalked* list.
- Every file the new records cite exists: each cited `harness-runs/…` path resolves under `git ls-files`.
- The new text carries no duration, cost or count of tokens, and the **Decision 2026-12-09** bullets of row G are byte-identical to before.
