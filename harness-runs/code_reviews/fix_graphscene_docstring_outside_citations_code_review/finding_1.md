### 1. `test_execution_rules.py` still names the lettered cases and the `<ask>` park of the retired suite

**File:** `graphscene/tests/facade/test_execution_rules.py` (module docstring, *"Deliberately not covered:"* list) — "The escalation-resume cases (a)-(d): which gates a resume re-dispatches is the host's." and "The `<ask>` questions park: the host's."

This branch removed the docstring's citation of `cli/test/planning-driver-control.test.mjs`, which was the only thing that said what "cases (a)-(d)" are. The letters are that suite's own test names (*"escalation resume (a): an answered park enters at the writer…"* to *"escalation resume (d)…"*, read in the file's git history). Nothing in `graphscene/` defines them, and the suite no longer exists, so the bullet is still a reference to a document outside the package, and a reader cannot tell what is left uncovered. The next bullet has the same problem: `<ask>` is a DevScene flow binding that GraphScene never defines; `graphscene/tests/test_flow_graph_schema.py` lists it among the harness names the schema must not carry.

The task prompt's goal is that every docstring still makes sense once the package is in a repository of its own. `test_outside_citations.py` cannot catch either bullet, because neither names a path.

**Fix:** replace the two bullets with text that stands on its own, leaving the rest of the docstring unchanged:

```
- Which gates a walk resumed after an agent-reported blocker dispatches again: the host's.
- Pausing a run to put an agent's questions to a person: the host's.
```
