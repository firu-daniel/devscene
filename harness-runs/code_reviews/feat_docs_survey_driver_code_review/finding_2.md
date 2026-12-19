### 2. The run-report suite's ledger fixture no longer matches the template it says it copies

**File:** `devscene-run-report/tests/test_task_run_phases.py` (`_TEMPLATE`) — "# Flow progress — {branch}  (engine: task)"

The comment above `_TEMPLATE` says it is `devscene-flow-host`'s `host/ledger_templates/task.md`, "line for line". This branch replaced the fixed branch name with a `{branch}` field and dropped one space on the way. The template's header has three spaces before `(engine: task)`:

```
# Flow progress — <branch>   (engine: task)
```

The fixture now has two. No case reads the header, so nothing fails, but the fixture is no longer the text the ledger writer produces.

**Fix:** put the third space back:

```python
_TEMPLATE: Final = """# Flow progress — {branch}   (engine: task)
```

Then run the one test file this fix edits: `bash scripts/python-service.sh --package devscene-run-report test tests/test_task_run_phases.py`.
