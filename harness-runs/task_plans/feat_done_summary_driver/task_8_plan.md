### Task 8 — Word the park a failed completion check raises

**Goal:** When the run-complete step's completion check fails, the run parks with a question that names every unresolved ledger entry and every disagreeing `phases.*` value, states the operator's four remedies from §1.8, and asks to re-run the check. Today `host/call_failures.py` → `function_failure_park` words every function-node park as *"A call failed at …"*, which would misreport a failed check as a crash.

**Story-wide facts this task acts on.**
- The run-complete graph (`cli/templates/scripts/flows/task_run_complete.graph.json`) routes the `check` node's `incomplete` outcome to its `<ask>` interrupt, resuming at `check`. The row runner writes that park through `function_failure_park(node, result)` (`host/single_row.py`). `result` is `Completed("incomplete", detail=<text>)`. The detail is `host/completion_check.py` → `completion_detail`'s lines, which Task 10's `check_run_complete` returns, for example `- Ds — Branch statistics resolved (…)` and `- phases.docs: recorded false, live true — gates Dd`.
- §1.8's remedy, which the park must carry: the operator, never the run, picks one of four dispositions over the named ids:
  - the phase did not run and is owed, so re-enter and run it;
  - the phase was switched off before the run began but its marker was never seeded, so correct the recorded block and the markers it seeded;
  - a `phases.*` value was edited mid-branch, so restore the recorded `phases:` line and its markers, or re-seed the ledger deliberately;
  - the entry is stale for a reason the operator names.
  
  The run never edits a marker to clear its own check.
- A park the run cannot honour on resume is not a park (`harness-runs/lessons.md` → *"A park the run cannot honour on resume is not a park"*). This one can: answering re-runs `check`, which passes once the operator has put the ledger or the configuration right, and parks again otherwise.
- New prose a host step writes ships as a `.md` template of package data read through `importlib.resources`, never as joined string literals (`harness-runs/lessons.md` → *"A text template a program renders … ships as its own file of package data"*; `.claude/context/devscene-flow-host.md` → `## Shared code and constants`).

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_complete_park.py` (new).
- `devscene-flow-host/src/devscene_flow_host/host/run_complete_templates/incomplete_park.md` (new).
- `devscene-flow-host/src/devscene_flow_host/host/call_failures.py`: one branch in `function_failure_park`, and its docstring.
- `devscene-flow-host/tests/test_call_failures.py`: new cases.

**Work:**

- [ ] `run_complete_park.py`: a `host` module whose docstring states its rule under *"The rule:"* and lists under *"Deliberately not covered"* what it leaves out: which outcome routes to the park (the graph's), which result picks this text (`host/call_failures.py` → `function_failure_park`), raising, writing and resuming the park (the row runner's), and the check's predicate and detail lines (`host/completion_check.py`).
  - `INCOMPLETE_OUTCOME: Final = "incomplete"`, `RUN_COMPLETE_TEMPLATE_DIRECTORY: Final = "run_complete_templates"` and `INCOMPLETE_PARK_TEMPLATE: Final = "incomplete_park.md"`.
  - `INCOMPLETE_TITLE: Final = "The completion check found the run not complete at {node}"`.
  - `def incomplete_park(node: str, detail: str) -> tuple[str, str]`: returns the title and the template's text, read through `importlib.resources.files("devscene_flow_host.host")` less its one trailing newline, its `<node>` and `<detail>` tokens replaced in one pass. It reads the template the way `host/gates_parks.py` reads `GATES_TEMPLATE_DIRECTORY`'s.
- [ ] `run_complete_templates/incomplete_park.md`:
  - Opening: *"The completion check at `<node>` found the run not complete. Every entry but `D` must be `[x]` or `[-]`, and the ledger's recorded `phases:` line must match the live `devscene.config.json`:"*, then a blank line, then `<detail>`.
  - A paragraph giving the four dispositions above as a list, each in one line, and that the run never edits a marker to clear this check.
  - Last: `## Q1 — Re-run the completion check?`, a blank line, then *"Answering re-runs `<node>` once the ledger or the configuration is put right; with nothing changed it parks again. `D` stays open, and no run summary is written, until it passes."*
  - One trailing newline.
- [ ] `call_failures.py` → `function_failure_park`: for a `Completed` result whose outcome is `INCOMPLETE_OUTCOME`, imported from `host/run_complete_park.py`, return `FunctionPark(raised_by=node.id, title=…, body=…)` from `incomplete_park(node.id, result.detail or NOT_CAPTURED)`. Every other result keeps today's text. Add the arm to the docstring's *"Its text is picked by the result"* sentence. Check the import introduces no cycle: `run_complete_park.py` imports nothing from `host` but the standard library.
- [ ] `tests/test_call_failures.py`: a `Completed("incomplete", detail="- Ds — Branch statistics resolved")` at a function node `check` gives `raised_by == "check"`, the title literal, and a body that contains the detail line verbatim and ends with the `## Q1 — Re-run the completion check?` paragraph, written as literals. A `Completed("incomplete")` with no detail quotes `not captured`. Add the arm to the header's rule.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_call_failures.py` passes.
- `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.
- `grep -n "Re-run the completion check" -r devscene-flow-host/src/` prints only the template's line: the question is not also spelled in code.
