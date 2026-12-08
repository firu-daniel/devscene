`chore_gate_6a_report_only` turns gate 6a ("no machine paths") from a failing gate into a report: it still runs in every Run gates round and still prints what it finds, but its output never fails the round.

**Why.** A 6a hit fails the round, and a failed round costs a fix and a full new gate round of 40–50 minutes, for a finding of low sensitivity (the running user's home path in a file). The check itself takes seconds; the cost is the rerun. 6a's coverage is also narrow: it searches for the running user's `$HOME` only, so a pytest temp path under `/private/var/folders` or a `/tmp` path passes it. A diff-scoped scan before Run gates is planned separately (`feat_machine_path_scan_node`) and is where a blocking check belongs.

## Decided

- **Report-only, not removed** (decided 2026-12-08): the signal stays visible in the gate log and the Run gates summary; only its effect on the round's verdict goes.

## Leads

_Starting points, not requirements. The planning session decides what holds._

- **Where 6a runs:** `scripts/run-gates.sh` → the `6a)` case calls `gate_silent "6a no machine paths" bash scripts/check-machine-paths.sh`. `gate_silent` marks a gate `FAIL` whenever its output is non-empty, and adds it to `failed`. A report-only route needs a variant that prints the output under a distinct status line (a `WARN`-style line, say) and adds it to neither `failed` nor `passed` — or to `passed` with a note. Check what `gr_gate_line` accepts and what the Run gates wrapper and the test-fix-plan writer parse from the gate log, so a report line is never read as a failure or silently dropped.
- **The script stays as it is:** `scripts/check-machine-paths.sh`, its exclusions and its header. Its header calls itself *"a pre-commit self-check rather than an audit"*; restate that sentence if the change alters it.
- **The prose contract:** `docs/development.md` → §5 gate 6 states 6a's contract and its output grading (*"the one gate read from its **output**"*), and notes 6a is red in a self-adopted checkout by design. Restate what reading 6a's output now means.
- **Tests:** `cli/test/check-machine-paths.test.mjs` covers the script; check whether any test holds `run-gates.sh`'s gate list or the `FAIL` grading for 6a.
- **6e's comment** in `run-gates.sh` reasons from 6a being red in a self-adopted checkout; check it still reads true.
- **Adopters:** check whether `run-gates.sh` and `check-machine-paths.sh` are this repository's own scripts only or also shipped under `cli/templates/`; the change should land wherever 6a is defined.

## Not this branch's work

- The diff-scoped scan as a function node: `feat_machine_path_scan_node`.
- Any change to what 6a searches for.

