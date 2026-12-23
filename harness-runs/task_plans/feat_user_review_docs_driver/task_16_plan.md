### Task 16 — Prove that a failed docs step parks no later launch

**Goal:** Every failure of a round's docs phase is logged, `R5d` is ticked, the round ends `done`, and the next launch does not park on anything left behind.

**Depends on:** Task 14, `tests/review_docs_drive_run.py` → `ReviewDocsRun`: earlier sections and round 2's own section planted by argument, committed; per drive and per artifact kind, the commits to refuse, single ones by number or every one from the k-th on, counted from 1 within that drive with a second try included, and gone once the drive ends; round 3 planted after a drive with the inherited `plant_round` and `tick`. Task 8, by which the docs step returns its modified files to `HEAD` before `R5d` is ticked.

**What "does not park" is checked by:** after the drive, a further launch answers `next: done` with no question. With every ledger entry resolved, that launch's working tree check leaves nothing out, so any modified tracked file would park it.

### Targets

- `devscene-flow-host/tests/test_user_review_docs_failures_drive.py` (new)

**Work:**

- [ ] **The survey fails** on every attempt, and once with a document it wrote left on disk: no section is added, earlier open targets stay open in the list, `R5d` is ticked alone, and the document is back at `HEAD`'s bytes.
- [ ] **The list's commit is refused**, over a list with an earlier section: the list is as `HEAD` holds it and `R5d` is ticked alone.
- [ ] **A document cannot be written**, and **a document's commit is refused twice**: the target is `[-]` with its cause in a commit of the list, its document is as `HEAD` holds it, and the other targets are still written. In a round 3 planted after it the skipped target is not tried again.
- [ ] **Every later commit that carries the list is refused**: the survey's own `docs-targets` commit lands, and every `docs-targets` commit from the second on and every `docs-document` commit is refused, so a closed target's mark never lands: the list goes back to `HEAD`'s, where that target is open, `R5d` is ticked, and round 3 takes the target over.
- [ ] **An agent edits a second tracked document**, and **a review leaves the register modified while every docs commit is refused**, over round 2's own section planted with an open target, so that the drive reaches a document with every `docs-targets` and `docs-document` commit refused from the first: both files are back at `HEAD`'s and one log line names each. The `R5d` commit holds the ledger alone.

**Verification:**

- `tests/test_user_review_docs_failures_drive.py` passes.
- Every case asserts the cause in the run log, no question, `next: done` from the failing drive and from the launch after it, and the later closing entries ticked.
