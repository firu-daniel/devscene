# Review plan meta-review — iteration 1

## Should Fix

1. **Two gate 15 rows still attribute the gate launcher to Phase G** — a missed site, same class as review finding #5; `harness-runs/code_reviews/refactor_remove_engine_session_code_review/finding_5.md`.
   `docs/development.md` still describes the sandbox probe's T3 row by a launcher Phase G no longer issues: in the gate 15 leg table, the `gates` row, "on Linux T3 issues Phase G's launcher, launch-sandboxed-gates.sh"; and in the table of what a Linux run expects, the `gates` row, "T3 takes Phase G's launcher spelling". This branch removed the launcher from `### G.1 Run the gates`, and finding 5 corrects the same statement in `docs/sandbox-record.md` alone. No step fails: the command each row names is still the right one. Confirmed by reading.
   **Fix:** in `finding_5.md`, add `docs/development.md` to the `**File:**` line and two replacements: "T3 issues Phase G's launcher, launch-sandboxed-gates.sh," with "T3 issues the run driver's gate launcher, launch-sandboxed-gates.sh,"; and "T3 takes Phase G's launcher spelling," with "T3 takes the run driver's launcher spelling,". Leave the dated baseline cells as they are.
