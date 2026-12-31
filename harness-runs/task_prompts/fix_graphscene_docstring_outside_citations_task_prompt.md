## Goal

Remove the citations of DevScene's documents from the docstrings of GraphScene's source and tests, so that every docstring still makes sense once the package is in a repository of its own.

Three engine docstrings, in `set_execution.py`, `safety.py` and `breaker.py`, cite `docs/flow-graph-walker.md`. Two test docstrings, in `test_run_mode.py` and `test_execution_rules.py`, cite `.claude/context/graphscene.md`. Neither document moves with the package.

## Done when

- No docstring or comment in GraphScene's source or tests cites a document outside the package.
- Where a citation carried the reason for a rule, the docstring states that reason itself.
- A test fails when a citation of a document outside the package is added to GraphScene's source or tests.
- GraphScene's behaviour is unchanged.

