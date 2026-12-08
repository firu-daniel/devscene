### Task 4 — Name the skeptic review row's ledger entries

**Goal:** `devscene-flow-host/src/devscene_flow_host/records/ledger.py` names Phase C2's three ledger ids once, as `SKEPTIC_REVIEW_ENTRIES: Final = ("C2g", "C2m", "C2f")` — the generating entry, the meta-review entry, then the fix entry — beside `BRANCH_REVIEW_ENTRIES` and `CODE_REVIEW_ENTRY`.

**Why a constant here.** These are the ids of `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`' task engine block. Later tasks import them from this owner rather than retyping them: the skeptic row (Task 8), the phase table row (Task 14), and the watcher's mirror test (Task 5), which reads this file's text with the regex `^SKEPTIC_REVIEW_ENTRIES: Final = \(([^)]*)\)$`. So the declaration is one line, a parenthesised tuple of double-quoted strings, with no type annotation beyond `Final`.

**Where this task stops.** One constant and its test. No reader changes behaviour. These belong to other tasks; do not edit their files:
- the watcher's `PLANNING_DRIVER_REVIEW_ENTRIES` mirror: Task 5;
- the row that owns the ids: Tasks 8 and 14.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/tests/test_ledger.py`

**Work:**

- [ ] `ledger.py`: after `CODE_REVIEW_ENTRY`, add a comment in the shape of the ones above it — Phase C2's ids in the same templates, the generating entry, the meta-review entry, then the fix entry — and `SKEPTIC_REVIEW_ENTRIES: Final = ("C2g", "C2m", "C2f")`.
- [ ] `test_ledger.py`: extend the case that pins the review-entry constants (or add one beside it) to assert `SKEPTIC_REVIEW_ENTRIES == ("C2g", "C2m", "C2f")`, the expected value a literal written from the template.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_ledger.py` passes.
- `grep -n '^SKEPTIC_REVIEW_ENTRIES: Final = ("C2g", "C2m", "C2f")$' devscene-flow-host/src/devscene_flow_host/records/ledger.py` prints one line.
