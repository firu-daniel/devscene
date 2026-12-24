## Goal

Change `scripts/python-service.sh` so that the commands it runs call the real `git` binary instead of Apple's `/usr/bin/git` shim, change gate 13j to run the `devscene-flow-host` tests on 5 parallel workers instead of 4, and write into the gates' documentation why those tests now take longer in a Run gates round.

A round already uses the real `git`, but only inside `scripts/run-gates.sh`. When an agent runs Python tests or a probe itself, outside a round, every `git` call still goes through the shim. On `feat_driver_no_session_handoff`, three meta-reviews in a row each lost about 10 minutes to a `devscene-flow-host` test run that reached the time limit of a command. How much of that the shim caused was not measured.

Gate 13j has also become slower since `chore_run_gates_git_and_parallel_tests` put it on 4 workers:

| Round | Gate 4 | Gate 13j |
|---|---|---|
| `chore_run_gates_git_and_parallel_tests`, 2026-12-23 | 2,066 s | 636 s |
| `feat_docs_catalog_driver`, 2026-12-23 | 1,995 s | 742 s |
| `feat_driver_no_session_handoff`, round 1, 2026-12-24 | 2,333 s | 1,031 s |

Between the first and the last of these rounds, the number of `devscene-flow-host` test functions grew by about 9%, and the number of CLI tests by about 1%.

## Decided

- 2026-12-24: gate 13j gets 5 workers. This replaces the decision of 2026-12-22 to use 4.
- 2026-12-24: the whole `devscene-flow-host` suite was run four times on the maintainer's Mac (10 cores), on `dev` at `529e09c15`, outside the sandbox and outside a round, with the real `git`, while another harness run was active. All 6,013 tests passed each time. In the order they ran: 492 s on 4 workers, 503 s on 5, 517 s on 5, 634 s on 4. The spread between the two runs on 4 workers is larger than any difference between 4 and 5, so these figures show that 5 workers is safe, not that it is faster.
- 2026-12-22: no test is skipped, and no gate's earlier pass is reused in a later round. Changes have broken tests that nobody expected them to reach.
- The maintainer takes the before and after timing of a whole round by hand after the merge. The run does not wait for one.

## Not this branch's work

- Making the tests faster, splitting test files, or changing how many of gate 4's test files run at once.
- Parallel workers for the other Python packages' tests.

## Done when

- On a Mac where `git` resolves to Apple's shim, every `git` call that looks `git` up on `PATH` during a `scripts/python-service.sh` command, including one made by a test or a probe it runs, reaches the real binary.
- On a host where `git` is not Apple's shim, Linux included, and inside a round that already uses the real binary, the command uses the same `git` as before.
- When the real binary cannot be found, the command still runs with the `git` it has and gives the same exit status as before.
- Only `git` changes: every other tool the commands call resolves as it did before.
- Gate 13j runs on 5 workers and still runs and reports the same tests as a serial run of the same tree.
- A failing `devscene-flow-host` test still fails gate 13j, and an environment that is not provisioned is still reported as BLOCKED.
- No test is removed, skipped or weakened.
- The documentation of the gates names each cause found for the slower gate 13j with the evidence for it, and says plainly what could not be established from inside a run.
- The documentation says which `git` the Python commands use and that gate 13j runs on 5 workers.
