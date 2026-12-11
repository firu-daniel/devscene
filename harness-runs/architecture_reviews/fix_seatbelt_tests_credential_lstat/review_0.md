# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **`task_2_plan.md` — the F18 "Measured" cell elides the command and gives no exact message** (`.claude/context/conventions.md` → `## Documents of record`: *"A measured fact states what was measured, the command and the exact message"*).
   The Work bullet **Measured, in the same cell.** records the command as `sandbox-exec -p '…' /bin/bash -c '…'`. The script body that was run is replaced by `…`. The Node outcome is recorded as "each threw code `EPERM`", not as the message each call printed. The cell names the host, the versions and the profile, so a reader learns the conditions. A later run could still not repeat the probe from the cell, and could not compare its output with the recorded one byte for byte. Fix: have Task 2 write the bash and Node probe bodies the planning session ran, keeping `<dir>` as the placeholder. Also record each call's message as printed, for example `EPERM: operation not permitted, lstat '<dir>/.ssh'`, with machine paths rewritten to placeholders. This is not a placement or dependency finding, so it does not gate.

## Nice to Have

1. **Story index `## Scope register` — rows cite line numbers.** Rows 1–9 locate sites by line number beside a quoted anchor (for example "lines 543, 546, 548"). The register says these are plan-time hints, and every row also carries a heading or quoted anchor. In a point-in-time artifact a stale hint beside an anchor that still resolves is style only (`plugin/instructions/finding_grades.md` → `## Nice to Have`).
