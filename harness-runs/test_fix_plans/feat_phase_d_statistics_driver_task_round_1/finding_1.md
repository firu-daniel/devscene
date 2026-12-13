### 1. `test_setup_run.py`'s remote-skipped `qa` case plants no `phases.docs`

**Site:** `devscene-flow-host/tests/test_setup_run.py` → `test_a_remote_skipped_qa_with_qa_on_seeds_e_only` — `root = _plant(tmp_path, prompt=True, phases={"parity": True, "qa": True})`

**Failing test:** `devscene-flow-host/tests/test_setup_run.py` — `test_a_remote_skipped_qa_with_qa_on_seeds_e_only`

**Class:** Wrong behaviour

**Failure:** If the Run gates wrapper runs the `test` gate, then leg `13j devscene-flow-host tests` fails at `test_a_remote_skipped_qa_with_qa_on_seeds_e_only` with "Left contains one more item: '- [-] Dd.     Docs phase resolved (docs committed, nothing to write, or failed with the cause logged)'".

**From the log:**

```
>       assert [line for line in lines if line.startswith("- [-] ")] == [
            "- [-] E.      QA passed (UI-test index all [x], or only blocked tests left / no_ui)"
        ]
E       AssertionError: assert ['- [-] E.   ...ause logged)'] == ['- [-] E.   ...eft / no_ui)']
E         
E         Left contains one more item: '- [-] Dd.     Docs phase resolved (docs committed, nothing to write, or failed with the cause logged)'

tests/test_setup_run.py:388: AssertionError
```

**Diagnosis:** New this round. The test is stale; the product code is right. Commit `832e8989` (Task 7) added `"docs": ("Dd",)` to `SEEDED_BY_PHASE` in `devscene-flow-host/src/devscene_flow_host/host/ledger_creation.py`, as `plugin/instructions/autonomous_pause_and_ledger.md` → "Which switch reaches which entry" item 4 requires (`phases.docs` → `Dd`). The test plants `parity` and `qa` only; `read_config` reads the unset `docs` as `false`, so `render_ledger` correctly seeds `Dd` `[-]` beside `E`. The test means to prove that a remote-skipped `qa` seeds `E` alone, so every phase must be on for the assertion to isolate that.

**Suspected shared cause:** likely the same cause as Finding 2 — both plant a configuration with `docs` unset and expect no `Dd` seed.

**Fix:**

- [ ] In `test_a_remote_skipped_qa_with_qa_on_seeds_e_only`, plant `phases={"parity": True, "qa": True, "docs": True}`.
- [ ] Leave every assertion as it is: the exact-list assertion on `- [-] ` lines must keep expecting `E` alone.

Do not change `ledger_creation.py`, and do not add `Dd` to the expected list or loosen the comparison.
