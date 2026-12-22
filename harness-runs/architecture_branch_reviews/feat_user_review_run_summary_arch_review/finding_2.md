### 2. Flow-host modules import the moved digest names from modules that no longer define them

**Site:**
- `devscene-flow-host/src/devscene_flow_host/host/gates_parks.py` → `from devscene_flow_host.host.agent_prompts import UNTRUSTED_END_MARKER`
- `devscene-flow-host/src/devscene_flow_host/host/loop_answers.py` → `from devscene_flow_host.host.agent_prompts import UNTRUSTED_END_MARKER`
- `devscene-flow-host/src/devscene_flow_host/host/agent_prompts.py` → `import UNTRUSTED_END_MARKER as UNTRUSTED_END_MARKER`
- `devscene-flow-host/src/devscene_flow_host/host/clarification_digest.py` → `import digested_indices as digested_indices`
- `devscene-flow-host/tests/test_clarification_digest.py` → `import append_blocks, digested_indices`

**Grade:** Should Fix

**Problem.** This branch moved `UNTRUSTED_END_MARKER` and `digested_indices` into `devscene-flow-host/src/devscene_flow_host/records/digest_keys.py`. Their old modules now re-export them, and `gates_parks.py`, `loop_answers.py` and `test_clarification_digest.py` still import them from there. Two `host` modules therefore depend on the prompt builder for a constant that `records` owns.

Task 2 chose the re-export "so no other importer changes", citing `host/observations.py`. Earlier re-exports of that form exist in the package, but no conventions document makes them an exception to the rule below. Nothing fails today, because each alias is the same object.

**Rule.** `.claude/context/devscene-flow-host.md` → `## The internal layers`: "no module inside the package imports from the package root: each imports the defining module of what it needs", and "Tests import the same way".

**Fix.**

- In `host/gates_parks.py` and `host/loop_answers.py`, import `UNTRUSTED_END_MARKER` from `devscene_flow_host.records.digest_keys`.
- In the `loop_answers.py` docstring, change `agent_prompts.UNTRUSTED_END_MARKER` to name `records/digest_keys.py` → `UNTRUSTED_END_MARKER`.
- In `host/agent_prompts.py` and `host/clarification_digest.py`, which both use the names themselves, make each a plain import with no `as` alias.
- In `tests/test_clarification_digest.py`, import `digested_indices` from `devscene_flow_host.records.digest_keys`, and keep `append_blocks` from `host.clarification_digest`. Change no test case.

Leave the re-exports that predate this branch (`host/observations.py`, `host/statistics_step.py`, `host/clarification_digest_step.py`, `host/gate_rounds.py`, `host/run_exits.py`) alone: `tests/test_branch_artifacts.py` asserts them.

**Deviations from plan:**
- `devscene-flow-host/README.md` → `## The layers` also changed: its `host` row listed `digested_indices` under `host/clarification_digest.py`, which no longer exports it. The `records` row already lists it under `records/digest_keys.py`.
