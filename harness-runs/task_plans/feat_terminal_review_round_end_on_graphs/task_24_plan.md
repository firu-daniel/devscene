### Task 24 — Update the maintainer notes on the instruction files

**Goal:** `docs/instruction-files.md` tells whoever edits the plugin that the flow host runs the last two steps of every autonomous round, and what a change to them reaches.

**Depends on:**

- Task 13: `host/clarification_digest.py` owns the digest's form, `records/digest_keys.py` its key, `host/completion_check.py` the check and `host/run_complete_park.py` its remedy.
- Tasks 18 to 21: the digest's module, the ledger document's `### 1.8` and the fork's Overrides J, K, L and M are gone. The fork is its core's QA.1+ alone and flips `R4` alone. It writes `<state_dir>/scratch/session_report/<branch>/user_review_<n>.md`, which `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` has shown at the round's end.

### Targets

- `docs/instruction-files.md`

**Work:**

- [ ] Section 1: take the removed module off every list. Correct the entry of every file whose citations Tasks 18 to 21 changed.
- [ ] Section 2: the fixes fork serves one part, the interactive tests; what of its core the flow host and the semi-autonomous fork use; and what the session's part in the fix-plan-writing file covers.
- [ ] Section 4: who keeps the ledger when, the fork's one flip, the completion check as the flow host's, and the closing files, all four of which the flow host writes on every route.
- [ ] Section 6: `### The clarification digest` keeps what still guides a change, such as that it is built from files and what a missing digest means, and names the owning modules. What only the module's activation needed goes.
- [ ] Section 7: the last two steps in the form the statistics and the observations have there, with the modules and suites a change reaches: `host/review_digest_run.py`, `host/review_complete_run.py`, `host/round_at_work.py`, `host/closing_files.py`. Add the report file with its two owners. The items on Overrides J to M go.

**Verification:**

- `git grep -nE "clarification_digest_instructions|Override [JKLM][^A-Za-z]|### 1\.8|until \`R5o\` is resolved" -- docs/instruction-files.md`: no hit but a dated record.
- Every path, heading and suite named exists, and each closed list equals what `git grep` of its module finds.
