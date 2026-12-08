### Task 1 — Report gate 6a's output under a REPORT line that never fails the round

**Goal:** Make gate 6a report-only in a Run gates round. It still runs in every round and still prints what `scripts/check-machine-paths.sh` finds. When it finds something, the round prints a `REPORT` line, counts 6a among neither the passes nor the failures, records the unit `ok`, and names the report in the closing `run-gates:` summary on a passing round and on a failing round alike. 6b and 6e stay graded by `gate_silent` and still fail on output.

**Story-wide constraints this task acts on.**
- **Nothing ships to adopters.** `scripts/run-gates.sh`, `scripts/lib/gate-round-lib.sh` and `scripts/check-machine-paths.sh` are hand-written for this repository and are not under `cli/templates/`. Edit nothing under `cli/templates/`.
- **What 6a searches for does not change** (task prompt, *"Not this branch's work"*). `scripts/check-machine-paths.sh` is not this task's target. Task 3 owns the edits to its header comment.
- **The record vocabulary is closed.** `<label>.gates.tsv` rows carry `ok`, `FAIL`, `BLOCKED` or `SKIPPED` only. Two strict readers parse it: `scripts/lib/gate-round-lib.sh` → `gr_previous_focus_var`, whose awk exits 1 on any other status, and `cli/templates/scripts/lib/run-analytics.jq`, which names `ok`, `FAIL`, `BLOCKED` and `SKIPPED` and nothing else. `REPORT` is a **line** status and must never be passed to `gr_record`.
- **Bash 3.2 floor** (`.claude/context/conventions.md` → `## The stack, in the words the rules below use`). `run-gates.sh` runs under `set -uo pipefail`, and bash 3.2 aborts on `"${arr[@]}"` of an empty array under `set -u`. Carry the report list in a **scalar string**, never in a new array.

**Where this task stops.** This task adds no test. **Task 2** pins the `REPORT` line form and the `gate_report` helper's behaviour, and it depends on the exact names and strings below. Task 3 restates the prose contract in `docs/development.md` and in the check script's header.

### Targets

- `scripts/lib/gate-round-lib.sh` — `gr_gate_line` gains the `REPORT` status, and the header states it.
- `scripts/run-gates.sh` — the new `gate_report` helper, the 6a arm, the comments that describe 6a's grading, and the closing summary.

**Work:**

- [ ] `scripts/lib/gate-round-lib.sh` → `gr_gate_line`: add a `REPORT` arm printing `printf '  REPORT %s — %s (%s s)\n' "$name" "$detail" "$secs"`, the same shape as the `BLOCKED` and `SKIPPED` arms. Any other status still prints nothing and returns 1. Update the function's comment to `gr_gate_line <ok|FAIL|BLOCKED|SKIPPED|REPORT> …`. Add one sentence to the header's `THE RECORDS` paragraph: `REPORT` is a gate-line status only, never a record status, and a unit that prints a `REPORT` line records `ok`. Leave `gr_record`, `gr_previous_focus_var` and every record shape untouched.
- [ ] `scripts/run-gates.sh`: add `gate_report <name> <command…>` beside `gate_silent`. It runs the command into `"$log"` as `gate_silent` does and sets `unit_secs`.
  - **Empty log:** behave exactly as `gate_silent`'s empty branch: `unit_status=ok`, `passed+=("$name")`, `gr_gate_line ok`.
  - **Non-empty log:** set `unit_status=ok` and push onto **neither** `passed` nor `failed`. Count the log's lines into `n` (`wc -l <"$log"`, spaces stripped). Append `"$name ($n line(s))"` to a new scalar `reported_list`, declared `reported_list=""` beside `typos_skip_reason=""` and joined with `, `, appending only when the name is not already listed, as `python_blocked` does. Print `gr_gate_line REPORT "$name" "$unit_secs" "printed $n line(s); report-only, never fails the round"`, then `sed 's/^/        /' "$log" | tail -25`, as `gate_silent` does.
- [ ] `scripts/run-gates.sh` → the `6a)` arm: call `gate_report "6a no machine paths" bash scripts/check-machine-paths.sh`. Keep the gate name byte-identical. Above the call, add a comment saying 6a is report-only and why, with no deferral citation: a hit fails no round, because a failed round costs a whole new round for a low-sensitivity finding, and 6a only ever searches for the running user's `$HOME`. Then correct three comments to match:
  - the `gate()` comment's *"gate 6a's script pipes, run under `gate_silent`"* now names `gate_report`;
  - `gate_silent`'s *"Gate 6 is the one gate read this way"* now names 6b and 6e;
  - the `6e)` comment's *"6a is red in a self-adopted checkout by design, so a new hit there is invisible to a 'no new failure' reading"* now says that 6a is report-only and prints in a self-adopted checkout by design, so a new hit there fails no round.

  In the file header, add one sentence after the gate-13 sentences: 6a is report-only — printed as `REPORT`, counted among neither the passes nor the failures, and named in the closing line.
- [ ] `scripts/run-gates.sh` → the closing summary.
  - **Passing round:** when `reported_list` is non-empty, append `; reported, not graded: ${reported_list}` to `hand_run`, after the SKIPPED clauses.
  - **Failing round:** after the `for name in "${failed[@]}"` loop, when `reported_list` is non-empty, print `run-gates: reported, not graded: ${reported_list}` to stderr.

  The exit status still depends on `failed` alone.

**Verification:**

- `grep -n 'gate_report\|reported_list' scripts/run-gates.sh` shows the helper, the 6a arm and both closing branches. `grep -n 'gate_silent "6a' scripts/run-gates.sh` prints nothing. `gate_silent "6b` and `gate_silent "6e` are still present.
- No `gr_record` call in `scripts/run-gates.sh` passes `REPORT`. Check with `grep -n 'gr_record' scripts/run-gates.sh`: the only call is `gr_record "$id" "$unit_status" "$unit_secs"`, and no path sets `unit_status=REPORT`.
- `scripts/lib/sandbox-probe/legs-local.sh` → `sp__gate_log_failures` collects only lines beginning `  FAIL  `, so a `REPORT` line is never read as a failure there. Confirm by reading, and change nothing there.
- `commands.typecheck` exits 0.
