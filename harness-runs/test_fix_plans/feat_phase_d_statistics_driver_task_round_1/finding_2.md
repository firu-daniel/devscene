### 2. `test_setup_functions.py`'s remote-skipped `qa` case plants no `phases.docs`

**Site:** `devscene-flow-host/tests/test_setup_functions.py` → `test_a_remote_skipped_qa_seeds_e_only` — `_plant_worktree(tmp_path / "worktree", {"parity": True, "qa": True})`

**Failing test:** `devscene-flow-host/tests/test_setup_functions.py` — `test_a_remote_skipped_qa_seeds_e_only` (identified from the tree; the log counts this failure without naming it)

**Class:** Wrong behaviour

**Failure:** If the Run gates wrapper runs the `test` gate, then leg `13j devscene-flow-host tests` reports "2 failed, 1993 passed", the second failure being `test_a_remote_skipped_qa_seeds_e_only`, whose expected `["- [-] E"]` no longer matches the ledger's `["- [-] E", "- [-] Dd"]`.

**From the log:**

```
  FAIL  13j devscene-flow-host tests (exit 1, 141 s)
        ================== 2 failed, 1993 passed in 140.39s (0:02:20) ==================
```

The log prints the detail of the `tests/test_setup_run.py` failure only, so it holds no line naming this test.

**Diagnosis:** New this round. This test is identified by reading the code, not from a log line. It fails deterministically on the current tree:

- It plants `{"parity": True, "qa": True}`, and `read_config` reads the unset `docs` as `false`.
- Commit `832e8989` (Task 7) added `"docs": ("Dd",)` to `SEEDED_BY_PHASE` in `devscene-flow-host/src/devscene_flow_host/host/ledger_creation.py`, so `write_ledger` seeds `Dd` `[-]` as well as `E`.
- The assertion `[line.split(".")[0] for line in lines if line.startswith("- [-] ")] == ["- [-] E"]` therefore gets two items.

A search of `devscene-flow-host/tests/` for `[-]` expectations found no other test that creates a ledger with `docs` unset and expects `Dd` open. The product code is right: `plugin/instructions/autonomous_pause_and_ledger.md` → "Which switch reaches which entry" item 4 maps `phases.docs` to `Dd`. The test is stale.

**Suspected shared cause:** likely the same cause as Finding 1 — both plant a configuration with `docs` unset and expect no `Dd` seed.

**Fix:**

- [ ] In `test_a_remote_skipped_qa_seeds_e_only`, plant `{"parity": True, "qa": True, "docs": True}`.
- [ ] Leave every assertion as it is: the exact-list assertion must keep expecting `["- [-] E"]`.

Do not change `ledger_creation.py`, and do not add `Dd` to the expected list or loosen the comparison. Leave `test_write_ledger_over_an_absent_ledger_writes_it` unchanged: it deliberately leaves `docs` unset and asserts `docs=false`, which still holds.
