### Task 5 — Document the Python commands' `git`, the 5 workers and why gate 13j got slower

**Goal:** `docs/development.md` → `## 5. Verifying a change` says which `git` the Python commands use, that gate 13j runs on 5 workers, and why gate 13j takes longer than it did, with the evidence and its limits.

**Depends on:** Task 1 and Task 2.

- **Task 1:** where `git` is Apple's `/usr/bin/git` shim, `scripts/python-service.sh` finds the real binary with `xcrun --find git` through `scripts/lib/gate-git-lib.sh`. It puts a temporary directory holding only a link to it first on `PATH`, for every sub-command, and removes the directory at exit. It prints nothing on success. When it cannot find the real `git`, it prints one stderr line, `python-service: git: could not find the real git …`, and runs with the shim. Elsewhere, and inside a round, it changes nothing.
- **Task 2:** gate 13j calls `bash scripts/python-service.sh --package devscene-flow-host test --workers 5`.

### Targets

- `docs/development.md`

**The evidence, as found while planning.** Re-run each command before you write its figure, and write what it prints. The gate seconds in the first, fifth and last rows were recorded by the rounds themselves. They are background for you and never go into the document.

| Finding | Command or source |
|---|---|
| Gate 13j and gate 4 took 636 s and 2,066 s, then 742 s and 1,995 s, then 1,031 s and 2,333 s, in the rounds of `chore_run_gates_git_and_parallel_tests`, `feat_docs_catalog_driver` and `feat_driver_no_session_handoff` (round 1). | `jq -c '[.branch, (.rounds[]\|[.round_id, (.gates.rows[]\|select(.gate=="4" or .gate=="13c" or .gate=="13g" or .gate=="13j")\|[.gate,.seconds])])]' harness-runs/run_analytics/<branch>/run-analytics.json` |
| Between `b3d47a082` and `529e09c15`, the first and last of these branches as merged, the suite went from 3,746 to 4,084 test functions, about 9% more. | `git grep -hE '^(async )?def test_' <commit> -- devscene-flow-host/tests`, lines counted |
| Its end-to-end files, `test_*_drive.py` and `test_*_interruptions.py`, went from 368 to 461 test functions, about 25% more. Such a test drives a whole run: it creates `git` repositories, commits, and starts scripts and driver processes. | The same command on `'devscene-flow-host/tests/test_*_drive.py' 'devscene-flow-host/tests/test_*_interruptions.py'`; `devscene-flow-host/tests/docs_catalog_drive_run.py` |
| The runner did not change between those commits: the wrapper, the round script, the `git` library, the package's `pyproject.toml` and `uv.lock` are identical. | `git diff --stat b3d47a082 529e09c15 -- scripts/run-gates.sh scripts/python-service.sh scripts/lib/gate-git-lib.sh devscene-flow-host/pyproject.toml uv.lock` prints nothing |
| The same suite takes about half as long outside a round. The maintainer's four runs at `529e09c15`, by hand on 2026-12-24 on a Mac with 10 cores, outside the sandbox, with the real `git` and another harness run active, took, in order, 492 s on 4 workers, 503 s on 5, 517 s on 5 and 634 s on 4. All 6,013 tests passed each time. The round on that branch took 1,031 s on 4. | The task prompt; the first row |
| Two `cli` test files already measured here took 161 s and 146.7 s sandboxed, against 91 s and 85.4 s outside. | `docs/development.md`, the table under "The stall-watchdog suites' hung stub, measured" |
| Gate 13c went from 12 s to 19 s although `docs-retrieval-service/` and `cli/src/retrieval/` did not change. Gate 13g stayed at 8 s, and `graphscene/` did not change either. | The first row's command; `git diff --stat b3d47a082 529e09c15 -- docs-retrieval-service cli/src/retrieval graphscene` prints nothing |

**Work:**

- [ ] **Which `git`.** In the paragraph opening "**Nine of the sixteen run unattended", beside "On a Mac, a round runs the real `git`, not Apple's shim", add one sentence that a Python command run outside a round does the same, pointing at Gate 13. In **Gate 13 — the Python packages.**, state Task 1's behaviour once, in full.
- [ ] **The workers.** In Gate 13, change the 13j command and "on 4 `pytest-xdist` workers" to 5. Say that the maintainer's four runs show 5 to be safe, not faster: the two runs on 4 workers differ from each other by more than any run on 4 differs from a run on 5.
- [ ] **Why 13j got slower.** Add a paragraph to Gate 13, opening "**Why gate 13j takes longer than it did.**", that says gate 13j took longer in each of three successive rounds. Give no seconds. Cite the three records by path and round id: `task_round_1` in `harness-runs/run_analytics/<branch>/run-analytics.json` for `chore_run_gates_git_and_parallel_tests`, `feat_docs_catalog_driver` and `feat_driver_no_session_handoff`. Then name the one cause found, with its evidence: the suite grew, fastest in its end-to-end tests, each of which drives a whole run, while the runner files did not change. Give the test-function counts and the two commits, and say that no record shows how much of the slowdown this growth explains.
- [ ] **A round against a run outside one.** In a bullet or sentence of its own, apart from the cause, say that the gate took longer in the last of those rounds than the same suite took in any of the maintainer's four runs outside a round at `529e09c15`. Give the maintainer's four figures with their conditions, including that another harness run was active, and cite the round by its record, with no seconds and no ratio. Say that this is about how long the gate takes in a round, not about why it became slower: it compares no earlier round. The sandbox may be part of the gap, as the table under "The stall-watchdog suites' hung stub, measured" shows for two `cli` test files, but nobody measured it on this suite.
- [ ] **What could not be established from inside a run.** Say it plainly in the same paragraph:
  - whether a round's conditions changed between the three rounds, and so whether they contributed to the slowdown. The code that gates 13c and 13g test did not change, yet 13c took longer in the last round than in the first and 13g did not;
  - how the slowdown divides between new tests, slower existing tests and anything else, because no record holds a duration per Python test and nobody ran the older suite under today's conditions;
  - how much of the gap between a round and a run outside one is the sandbox and how much is other work on the Mac, because no control run removed one of them alone, and the records do not say what else was running;
  - how much time the shim cost the agents' own test runs.
  - Then say what would settle it: the maintainer's timing by hand, outside any session, on an otherwise idle Mac.

Write no duration that a round recorded about itself, for any gate, and no percentage or ratio computed from one: `harness-runs/lessons.md` → `## Evidence and measurement` keeps such figures out of a document of record. Describe the records as showing a direction, not a benchmark. Take no new timing in this task, and write no predicted saving. Correct any figure in the table above that its command contradicts.

**Verification:**

- `git grep -nE 'on 4 .pytest-xdist|--workers 4' -- docs/development.md` prints nothing.
- The text this task adds to `docs/development.md` holds no duration a round recorded, for gate 4, 13c, 13g or 13j, and no percentage or ratio computed from one. It names the three `run-analytics.json` records and their round id.
- The new paragraph names the suite's growth as the only cause, with its evidence. It states nothing listed as not established as a cause, a round's conditions included.
- Each commit, path and figure in the paragraph comes from a command or source in the table above.

**Deviations from plan:**

- The new text is bold run-ins on Gate 13's existing lines, not a separate paragraph: `docs/security-research/05-dependencies-and-supply-chain.md` cites `docs/development.md` by line number below Gate 13, those citations resolve today, and an added line would break them.
