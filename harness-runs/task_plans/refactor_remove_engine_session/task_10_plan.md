### Task 10 — Bring the flow host's ledger templates and README in line

**Goal:** the ledger the run driver writes carries the same text as the plugin's template again, and the flow host's README names no engine session.

**Depends on:** Task 5, which changed one annotation in both fenced templates of `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`. The `- remote-skipped:` line there now ends, after three spaces, with

```
(written by the run driver of a headless run, read at this write; `none` for a flow started from a terminal)
```

Copy it from that file: `test_ledger_creation.py` holds the two byte-equal, and has failed since Task 5's commit.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/ledger_templates/task.md`
- `devscene-flow-host/src/devscene_flow_host/host/ledger_templates/user_review.md`
- `devscene-flow-host/tests/test_ledger_creation.py`
- `devscene-flow-host/README.md`

**Work:**

- [ ] The two templates: replace the annotation of the `- remote-skipped:` line, and nothing else.
- [ ] `test_ledger_creation.py`: update the two expected ledgers. Leave the older annotation in `test_ledger.py`, `observed_run.py` and the run report's suites: ledgers committed before this branch carry it, and those cases show that it is still read.
- [ ] `README.md`: `devscene-run-reports` is what the session of a flow typed in a terminal runs. In the Run gates row's answers and in what an interrupted drive left, the other party is that terminal session, which may have raised a park or left a section uncommitted. Correct any other sentence by which a session follows the driver in a headless run.

**Verification:**

- `devscene-flow-host/tests/test_ledger_creation.py` passes.
- `git grep -nE 'engine session|launch prompt' -- devscene-flow-host/README.md devscene-flow-host/src/devscene_flow_host/host/ledger_templates` has no hits.
