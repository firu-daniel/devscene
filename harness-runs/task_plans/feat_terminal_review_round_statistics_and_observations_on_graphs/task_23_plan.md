### Task 23 — Update the maintainer notes on the instruction files

**Goal:** `docs/instruction-files.md` tells a maintainer who runs a round's statistics and observations, where their rules live now, and what a change to one of them reaches.

**Depends on:** Tasks 1 to 5, 9 and 17 to 20 for what moved:

- The flow host runs both steps in every autonomous round, `host/review_statistics_run.py` and `host/review_observations_run.py`, all module paths here being under `devscene-flow-host/src/devscene_flow_host/`. In a typed round `host/closing_files.py` and `host/terminal_closing.py` keep the user's files out, and `host/engine_run.py` decides which round is at work and where it is handed over: after `R5o`.
- The fixes fork flips `R4`, `R5c` and `R5`. Its `Override D` is gone. Its `Override I` writes a notes file, as the task fork's does: `<state_dir>/scratch/session_observations/<branch>/user_review_<n>.md`, `SESSION_ROUND_OBSERVATIONS` in `records/session_notes.py`.
- The verb `observations`, `Observations.hand_over` and the `handed_over` mark are gone.
- `improvement_observations_instructions.md` is the policy for the notes alone. It has no commit section, no longer resolves `<MAIN_REPO>`, and no longer points at the modules its removed sections named. The digest module states the wrapper's exits itself.

### Targets

- `docs/instruction-files.md`

**Work:**

- [x] `## 1. Who cites each shared module`: the observations module leaves the list of `main_repo_resolution.md`; Task 24 then removes the test's allowance for it. Re-derive by grep every other list Tasks 17 to 20 may have changed, that of `autonomous_pause_and_ledger.md` among them where there is one.
- [x] `## 4. The ledger and the pause protocol`: who keeps the ledger when, and who flips which entry.
- [x] `### The clarification digest`: which fork activates which module, and that the digest module no longer borrows the exits.
- [x] `## 7. The user-review families` → `### The fixes loop`: the bullet on what a headless round's driver also runs is split. The statistics and the observations are the flow host's on both routes, with what a change to the D.1 block, to the derived conditions or to the closing summary's fallback rules reaches. The digest and the completion stay the session's in a typed round. The bullet on override letters loses `D`.
- [x] `## 9. The improvement observations`: both notes files with their owners; no hand-over call, no mark and no passages read at the start; that the four derived conditions are `host/round_closing_observations.py`'s alone, while the fork derives those of the interactive tests; and the list of labels other files name.

**Verification:**

- `git grep -nE "flow-walker\.sh observations|hand_over|handed_over|Override D|Retained during the run|from .R5s. to" -- docs/instruction-files.md`: no hit.
- For each list this task touches, the grep that re-derives it over `plugin/` gives the files listed.
- Every module, test, heading and function named exists.

**Deviations from plan:**

- Passages of `docs/instruction-files.md` outside the listed sections also said that a typed round's session takes over after `R5d`, and were corrected: `## 2. The mode contract`, and `next:` under `## 10. Other notes` → `### The docs-catalog loop`. The citer sweep under `### Sanctioned cross-fork anchors` no longer searches for override `D`, which is gone.
- `### The closing files of a task run` is now `### The closing files`, since `host/closing_files.py` and `host/terminal_closing.py` serve a round's statistics and observations too. A grep found no other file that names the old heading.
- `autonomous_pause_and_ledger.md` has no list under `## 1. Who cites each shared module`, so none was re-derived.
