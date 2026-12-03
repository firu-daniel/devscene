### Task 14 — Update the documents of record for the run driver, the graph hash and the flows protection

**Goal:** Record what this branch changed, in the documents that own each fact. Each statement is dated, sourced and placed where the corpus already keeps it. The facts are:
- the run driver and its phase table;
- the graph-change gate and its ledger line;
- the session cap dropped from the driver;
- a rebuilt walk keeping its loop budget;
- `<scriptsDir>/flows/` write-protected and a job surface.

**Depends on:**
- **Task 1:** `cli/src/generators/writeProtection.ts` → `protectedPaths` gains the main checkout's `<scriptsDir>/flows/` as a `directory` entry. `jobSurfacePaths` therefore carries `<scriptsDir>/flows`, and `doctor --job-surfaces` refuses a branch whose commits changed a graph.
- **Task 2:** `commit-on-branch.sh --artifact graph-hash` commits the ledger under `chore: Record graph hash for <branch>`.
- **Task 7:** the `- graph-hash: sha256:<hex>` line, written by the driver at the first drive of a ledger without one.
  - A changed graph parks with a `graph-hash` question answered `continue` (record, discard the walk, rebuild) or `stop` (exit `2`, the run `failed`). Any other answer is asked again.
  - A failed `graph-hash` commit never fails the run. A ref lock is retried up to three attempts. Any other failure, or a commit that landed wrong, parks with `The graph hash could not be committed`, and any answer re-runs the record-and-commit step alone.
- **Task 8:** `host/resume.py` → `rebuild_resume`.
  - A driver start with no writer pairs (a rebuild) seeds the review loop's counter from the round files. It counts from the last fresh budget, which is the latest round with no revision note. A budget the cap already spent restarts at the writer.
  - `round_resume` still seeds nothing. So the start after an answered cap park, every other start that delivers answers, and `flow-walker.sh`'s `start` each begin at 0, as `cli/test/flow-walker-ui-and-reentry.test.mjs` cases (6) and (13) pin.
  - An unreadable or other-version saved walk is rebuilt from the ledger.
- **Tasks 9 and 10:** `devscene-run-driver --engine <engine>`, a phase table with one task-engine row (`task_plan_writing`: `P1`–`P3`), and no alias. Status `0` prints `consumed: …` then `next: <entry|done>`; `3` prints `stopped: park|pause|undelivered|stop|kill-switch`; `2` is a fault. The driver sets no session-wide dispatch cap. The planning row narrates `[plan-drive] ` and the driver `[run-drive] `.
- **Task 12:** the watcher passes `--engine task`, skips the engine session on `next: done`, and is ready also when an answered park the driver raised (`Raised by: … (script-driven planning)`) waits.

### Targets

- `docs/flow-graph-walker.md`, `docs/watcher.md`, `docs/cli.md`, `docs/remote-execution.md`, `docs/structured-agent-returns.md` and `ARCHITECTURE.md`.

**Work:**

- [ ] `docs/flow-graph-walker.md`:
  - add a dated **Changed 2026-12-03 (`feat_phase_driver`)** entry under the planning driver's section (`## 5. The two drivers` or the section that now describes `devscene-planning-driver`), giving the run driver, its phase table and loop, the graph-hash line and park, and the `next:` hand-off;
  - under **The limits.** and the `MAX_TOTAL_DISPATCHES` **Cost.** paragraphs, say the driver no longer reads or sets that cap, and each loop keeps its own;
  - where it says a lost walk loses its counter, say that the run driver's rebuild of a lost walk now rebuilds the counter from the round files, counting from the last fresh budget. Also say that `start`, as **Only `start` overwrites the branch's walk and resets every counter to 0** states, still resets it, so the **Evidence.** paragraph's cases (6) and (13) stand unchanged.

  Keep the earlier decisions' text as recorded, so the document still shows what was decided when.
- [ ] `docs/watcher.md`:
  - the driver's argv (`--engine task`), its statuses and the `next:` line, readiness widened to an answered driver-raised park, and `next: done` skipping the engine session;
  - in *"What parks or pauses the driver"*, the graph-change park and the graph-hash commit-failure park, and the cap halt removed;
  - every `devscene-planning-driver` becomes `devscene-run-driver`, and the off reason quotes the new console-script name.
- [ ] **The flows protection.**
  - `docs/cli.md` → the *"Everything that runs outside the sandbox is write-protected on both sides"* paragraph: add the main checkout's `<scriptsDir>/flows/`, with its reason (the run driver walks and hashes the graphs there, and a run must not change its graph and the ledger's hash together);
  - `docs/remote-execution.md` → **The step.**: add `<scriptsDir>/flows/` to the `jobSurfacePaths` list, since a hosted job loads its graph from its own checkout.
- [ ] **The driver's name and cap elsewhere.**
  - `ARCHITECTURE.md`: in the two passages naming `devscene-planning-driver` and `commands/planning_driver.py`, name `devscene-run-driver` and `commands/run_driver.py`, keeping each row's other claims;
  - `docs/structured-agent-returns.md` → the **Cost.** paragraph's *"every retry counts against `MAX_TOTAL_DISPATCHES` on both paths"*: on the driver's path a retry now counts against no session cap. Add a dated **Superseded 2026-12-03 (`feat_phase_driver`)** note, in the form that file already uses, rather than rewriting the original sentence.

**Verification:**

- `git grep -lE 'devscene-planning-driver|commands/planning_driver\.py' -- docs/flow-graph-walker.md docs/watcher.md ARCHITECTURE.md` lists only files that keep the old name inside a dated earlier-decision passage, and every hit is inside one.
- Each new statement names its source: the module and symbol, or the task's suite. This follows `.claude/context/conventions.md` → `## Documents of record` (*"A measured fact states what was measured"*). No new statement claims a real-run measurement: the two owed real-run checks are listed in the story index's **Manual setup required**, not here.
- Every command a reader is meant to run that these edits add sits in its own fenced block, one command per line (`harness-runs/lessons.md` → *Adopter-facing documentation*).
