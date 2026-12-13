### 1. Import `IMPLEMENT_NODE` from its defining module, not through `gates_dispatch`

**Grade:** Should Fix

**Sites:**

- `devscene-flow-host/src/devscene_flow_host/host/gates_dispatch.py` — `from devscene_flow_host.host.fix_loop import IMPLEMENT_NODE as IMPLEMENT_NODE`
- `devscene-flow-host/tests/core_agreement.py` — `from devscene_flow_host.host.gates_dispatch import ARCH_NODE, IMPLEMENT_NODE`, and the module docstring's `` `host/gates_dispatch.py` → `IMPLEMENT_NODE` alone ``

**Problem.** `IMPLEMENT_NODE` is defined in `devscene-flow-host/src/devscene_flow_host/host/fix_loop.py`. `gates_dispatch.py` re-exports it with the `X as X` form only so that `tests/core_agreement.py` can import it from there. `.claude/context/devscene-flow-host.md` → `## The internal layers` states that each module "imports the defining module of what it needs" and that "Tests import the same way". `run_gates_run.py` already imports the name from `fix_loop.py`, so the constant is now reached by two routes, and the docstring of `core_agreement.py` names the wrong owner. Task 6's recorded deviation explains the re-export as keeping Task 10's planned import path resolving; that does not waive the rule.

It is not a Must Fix: both routes give the same value, so no wrong result follows.

**Fix.**

- [ ] In `gates_dispatch.py`, change the import to `from devscene_flow_host.host.fix_loop import IMPLEMENT_NODE`. The module uses the name itself, so the import stays.
- [ ] In `tests/core_agreement.py`, import `ARCH_NODE` from `devscene_flow_host.host.gates_dispatch` and `IMPLEMENT_NODE` from `devscene_flow_host.host.fix_loop`, in sorted import order.
- [ ] In the `core_agreement.py` module docstring, change `` `host/gates_dispatch.py` → `IMPLEMENT_NODE` alone `` to `` `host/fix_loop.py` → `IMPLEMENT_NODE` alone ``.
