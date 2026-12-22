### Task 9 — Reopen an `R5c` tick that only the disk holds

**Goal:** A drive killed between the digest commit's ledger tick and the commit itself never lets the next launch commit `R5c` ticked without the digest.

**Depends on:** Task 6: `records/ledger.py` → `REVIEW_DIGEST_ENTRY` (`"R5c"`).

**Why.** The commit wrapper ticks the ledger on disk just before it commits. A kill there leaves `R5c` `[x]` on disk and open in `HEAD`. On the next launch the graph-change gate and the setup row commit the ledger as it is on disk, which would land the tick in a commit of its own, without the digest. `host/engine_run.py` → `run_engine` already calls `reopen_uncommitted_tick` before both, for `R3`, `RU` and `RG`; adding the entry to its table is the whole change. `R5s` and `R5o` are not this branch's work and stay out.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/fix_item_entry.py`
- `devscene-flow-host/tests/test_fix_item_entry.py`

**Work:**

- [ ] **The table.** `_RESOLVED_MARKS` gains `REVIEW_DIGEST_ENTRY`, and the docstring's `reopen_uncommitted_tick` bullet reads *"each of `R3`, `RU`, `RG` and `R5c`"*.
- [ ] **Tests.** In the form of the two `RG` cases: an `R5c` tick on disk that `HEAD`'s ledger holds open is reopened with no other byte changed, `R5o` `[x]` beside it included; an `R5c` mark `HEAD` holds, `x` and `-`, is left alone. The header names the entry.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_item_entry.py` passes.
