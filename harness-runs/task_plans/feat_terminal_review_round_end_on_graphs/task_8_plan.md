### Task 8 — Hold the round's end equal on both routes

**Goal:** For one branch and the same answers, a typed round and a headless one leave the same digest, ticks, ledger entries, questions and commits in their last two steps. Their sections of the run summary differ only where the rounds differed, and a literal states each difference.

**Depends on:** Task 6: `plant_observed`, which commits a round with every entry up to `R5o` resolved, with question and answer files; `drive_headless` to the round's own end; and a planted `run-summary.sh` that runs the real summary command.

**The model to follow** is `test_terminal_closing_agreement.py`, the same comparison for a task run. `outcome_of` and `assert_same_outcome` compare field by field and keep the summary's text apart.

### Targets

- `devscene-flow-host/tests/test_terminal_review_end_agreement.py` (new)

**Work:**

- [ ] A round with answered questions and one with none: one commit of the digest with `R5c`, or its lone tick; then one commit of the summary with `R5`.
- [ ] A second round over a first one's digest and summary: the earlier blocks and sections stay byte for byte, and only this round's are added.
- [ ] Each step not written and each commit refused: the entry is ticked alone, the round goes on, the typed round's `note:` names the cause. For the refused summary, once with a summary at `HEAD` and once without.
- [ ] What a headless round parks on, asked in the terminal and answered: a failed completion check, a function that failed outright, a refused tick of each entry, one that landed wrong, and a held push of each commit. The question's text and what the answer does are the headless round's.
- [ ] One round from `R5d` to its end in a single session that is asked nothing, with the QA phase on: the user types one command, and no agent session is started.

**Verification:**

- Digest, section, commit subjects, files and ticks are literals beside the comparison, so two equal wrong rounds do not pass.
- The module docstring lists each allowed difference and the case that asserts it. Expected ones are the number of commits in the section, which counts those of the observations and of the session; the QA line, since a headless round skips those tests; and where an answered pair is quoted from. A difference with no reason in the two rounds is a defect to report, not to allow.
- In every case the agent CLI first on `PATH` is never called.
- Every function's own outcome is proved by `test_clarification_digest_step.py` and `test_run_complete_step.py`. Where two causes lead to one outcome, one of them is enough here.

**Deviations from plan:**

- The section differs in two more numbers than the plan expected: the observations logged, and the commits not on the remote. Both count what was committed before the section, as the number of commits does. A typed round commits its observations at the end of each call, a headless one when the drive ends. The docstring lists both and the cases assert them.
- An answered pair is quoted from another path only when its question comes before the digest is written, which no question of the last two steps does. One case therefore starts at the statistics, with their push held.
- "A held push of each commit" is covered for the digest's and the summary's. A push held after a tick committed alone is not, and a tick that landed wrong is covered at `R5c` alone: `tick_entry` and `report_push` serve both steps.
- **Assumption:** the suite gives the planted commit the subject of the round's ledger commit, and commits an observations file after it. Without them the real summary command cannot tell where the round starts, and `R5o` is ticked with no file, which no real round leaves. Reversible: three lines of the suite's own `plant`.
