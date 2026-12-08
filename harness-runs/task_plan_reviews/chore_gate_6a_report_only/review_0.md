# Task plan review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **`task_3_plan.md` — the Gate 6 paragraph keeps a sentence saying 6a fails on its own log.** `docs/development.md` → **Gate 6 — self-containment.**, in the same paragraph as the "Those two must print nothing" site (register row 4), still says of `--exclude-dir=test_run_logs`: *"without it a gate run would fail on its own log"*. Task 3 rewords the matching sentence in `scripts/check-machine-paths.sh`'s header (*"so 6a would fail on its own output"* becomes *"would report its own output on every round"*). It leaves this one alone, though, and its own "Edit only the sites named under Work" constraint keeps it that way. Task 3's last Verification grep (`6a.{0,40}(fail|red)|(fail|red).{0,40}6a`) does not catch it, because "6a" is not within 40 characters of "fail" on that line. After the branch, the document would say one thing and the script header the opposite. **Fix:** add this sentence to Task 3's **Gate 6** Work bullet and reword it to match the script header, for example "without it a gate run would report its own log on every round".

2. **`task_1_plan.md` — `scripts/lib/gate-round-lib.sh`'s `WHO SOURCES IT` paragraph will be false.** The header says *"`scripts/run-gates.sh` and `cli/test/gate-round-lib.test.mjs`, nothing else"*. Task 2's new `cli/test/run-gates-report-gate.test.mjs` sources a copy of that library, which is exactly how `cli/test/gate-round-lib.test.mjs` uses it (`copyFile(ROUND_LIB, roundLib)`). Task 1 already edits this header (`THE RECORDS`) and owns the file. `.claude/context/cli.md` → `## What "done" means here` says a reviewer holds a change to its module's own header. **Fix:** in Task 1's `gate-round-lib.sh` Work bullet, add `cli/test/run-gates-report-gate.test.mjs` to `WHO SOURCES IT`.

## Nice to Have

1. **`task_1_plan.md` — record the test-fix-plan writer's reading of the log, as the prompt's lead asks.** The lead asks the plan to check what the Run gates wrapper and the test-fix-plan writer parse from the gate log. Task 1's Verification checks only `sp__gate_log_failures`. `plugin/agents/test-fix-plan-writer.md` → `## Process` step 1 lists "every failing gate and test" the log names, and it grades a gate as failing by the `== run-test-suite.sh: gate … exited <status> ==` marker lines. A `REPORT` line, whose own detail reads "report-only, never fails the round", is therefore never read as a failure. One Verification line saying so would close that lead explicitly.

2. **`task_2_plan.md` — a synthetic `FAIL  6a` line in another suite's fixture.** `cli/test/sandbox-probe-gates-legs.test.mjs` builds a gate log containing `  FAIL  6a no machine paths (printed output, which is the finding)` to test `sp__gate_log_failures`. That suite tests the parser on fabricated input, so it still passes, but after this branch the line describes a log no round can produce. If the case is meant to look like a realistic log, the fixture could switch to a different gate name.
