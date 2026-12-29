### 4. A comment in `unit_commits.py` still says only a session commits the QA fixes

**File:** `devscene-flow-host/src/devscene_flow_host/records/unit_commits.py` (`_ROUND_TOKEN_WORDS`) — "only the session of a flow typed in a"

The comment above `_ROUND_TOKEN_WORDS` reads: "The labels a user-review round commits its units with; only the session of a flow typed in a terminal commits the QA fixes." Since this branch, the flow host commits the QA fixes of a task run typed in a terminal, and `_QA_TOKEN_WORDS`, added just below, exists to read those commits. The sentence still holds for a user-review round alone.

**Fix:** replace the two comment lines above `_ROUND_TOKEN_WORDS` with:

```python
# The labels a user-review round commits its units with. A round's QA fixes are committed by its
# session, and only in a round typed in a terminal.
```
