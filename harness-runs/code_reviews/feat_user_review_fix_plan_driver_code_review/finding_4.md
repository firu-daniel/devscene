### 4. Restore two missing spaces in the agreement checks' docstring

**File:** `devscene-flow-host/tests/core_agreement.py`, the module docstring — "- 7`cap-matches-core`" and "edge —`COMMIT_DOCS_TARGETS`"

This branch's edit of the docstring dropped a space in two places. The other checks in the list are written with one, as in "- 10 `prompt-source-in-core`".

**Fix:** in the module docstring, change

- "- 7`cap-matches-core`: `counters.iteration.cap` equals" to "- 7 `cap-matches-core`: `counters.iteration.cap` equals"
- "`LANDED_WRONG_OUTCOME` edge —`COMMIT_DOCS_TARGETS`," to "`LANDED_WRONG_OUTCOME` edge — `COMMIT_DOCS_TARGETS`,"

Both lines stay within the 100-column limit.

**Verify:** `bash scripts/python-service.sh --package devscene-flow-host lint`
