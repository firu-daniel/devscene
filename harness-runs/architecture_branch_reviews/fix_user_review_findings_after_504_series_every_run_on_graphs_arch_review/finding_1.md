### 1. Move the observation-entry literals to the shared records module

**Site:** `devscene-run-report/src/devscene_run_report/records/review_round_scope.py` → `ENTRY_HEADING`, `EVIDENCE_PREFIX`; `devscene-run-report/src/devscene_run_report/records/blocked_causes.py` → `from devscene_run_report.records.review_round_scope import ENTRY_HEADING, EVIDENCE_PREFIX`.

**Rule:** `.claude/context/devscene-run-report.md` → `## Records, and how one is read`: what the readers of more than one section share is defined in `devscene-run-report/src/devscene_run_report/records/phase_ledger.py` and imported from there. That module's docstring says the same: it *"holds the forms and source reads every run's readers share"*.

**Problem:** This branch moved `EVIDENCE_PREFIX` from `review_round_phases.py` into `review_round_scope.py`, so that the new `blocked_causes.py` can import it. `blocked_causes.py` serves both sections: `task_run_phases.py` and `review_round_phases.py` each call `read_blocked_tests`. The task run's readers now depend, through it, on the module whose one job is to decide where a user-review round starts. Nothing misbehaves today, so this is a Should Fix.

**Fix:**

- Define `ENTRY_HEADING: Final = "## "` and `EVIDENCE_PREFIX: Final = "- **evidence:** "` in `phase_ledger.py`, and remove both from `review_round_scope.py`. Add one clause to the `phase_ledger.py` docstring naming them as the opening of an observation entry and of its evidence line.
- In `blocked_causes.py` and `review_round_phases.py`, import both names from `phase_ledger`. `review_round_scope.py` imports `ENTRY_HEADING` from there for `added_entries`.
- Leave no re-export behind, and change no value or behaviour.

**Verification:** `grep -rn "ENTRY_HEADING\|EVIDENCE_PREFIX" devscene-run-report/src` shows one definition of each, in `phase_ledger.py`, and `blocked_causes.py` imports nothing from `review_round_scope`. The configured typecheck passes.
