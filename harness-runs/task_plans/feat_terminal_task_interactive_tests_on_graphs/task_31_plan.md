### Task 31 — Update the maintainer notes on the instruction files

**Goal:** `docs/instruction-files.md` tells a maintainer which file serves which part of a typed task run now, and what else an edit to Phase E must reach.

**Depends on:** Task 1, the heading `### E.1.1 Mark a passing test`. Tasks 26 to 28, the changed instruction files. Tasks 7, 8 and 11, the flow host's modules named below.

### Targets

- `docs/instruction-files.md`

**Work:**

- [ ] The mode contract's text on the two autonomous forks: the orchestration fork serves the fixes of a failed round of interactive tests, the core's `### E.3` alone. The fixes fork still serves its core's QA.1+.
- [ ] The section on the ledger: a task run's entries are all the flow host's, and the sentence on a session's flip as a commit of its own now speaks of `R4` alone. The bullet on `next:` says that a task run is handed over at `E` once per failed round, with a `findings:` line.
- [ ] A new entry where the document lists what a change to a phase must also reach: a change to the core's `## Phase E` is also an edit to the flow host. `host/test_dispatch.py` cuts the tester's prompt from `### E.1`, which must hold one fenced block. `host/test_findings.py` writes the list `### E.2` describes. `host/test_round_functions.py` holds the round rules and the cap of `### E.4`. The graph has two copies.
- [ ] The lists of citers and of sanctioned anchors, wherever a citation was added or removed by Tasks 26 to 28. Re-derive them with the greps the document gives.

**Verification:**

- `grep -n -i "interactive test\|Phase E\|\`E\`" docs/instruction-files.md` shows no sentence that contradicts the new split.
- Every path and heading in the new text exists.
