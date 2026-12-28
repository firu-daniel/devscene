### 1. Record in the README that the flow host's tests run the run-report package in a child process

**Site:** `devscene-flow-host/README.md` → `## What it may depend on`, the bullet *"The tests stay inside the same boundary, widened only by the `dev` dependency group."*

**Grade:** Should Fix.

**Problem.** `devscene-flow-host/tests/round_planning_run.py` → `_SUMMARY_SCRIPT` plants a `run-summary.sh` that runs `python -m devscene_run_report.commands.run_summary`, with `_SUMMARY_SOURCES` putting `devscene-run-report/src` on `PYTHONPATH`. This branch adds that. It is the first time this suite runs another Python layer's source.

`.claude/context/devscene-flow-host.md` → `## What it may depend on` keeps a module under `devscene-flow-host/tests/` off *"another layer's source"*, and allows reading another layer's tracked file as test input. The README bullet says the same. Both state the rule for imports, and no test module imports `devscene_run_report`, so the boundary is not crossed. But the package dependency points the other way (`devscene-run-report` depends on `devscene_flow_host.records`), a change in `devscene-run-report` can now fail this suite, and the README, which says the tests' rule is held by review, does not mention the case. The plan's architecture reviews raised this twice as a Should Fix, and it was not taken up.

**Fix.** In that README bullet, after the sentence that ends *"is not an import and stays allowed."*, add one sentence with this content: a planted script may run another layer's command in a process of its own, as `tests/round_planning_run.py` runs `devscene-run-report`'s `write-round`, so that the section compared is the real one; no test module imports that package, and a change to its command or its section can fail this suite.

Do not edit `.claude/context/devscene-flow-host.md`: a conventions document is never a target of a run.

**Verification:** `git grep -nE "^[[:space:]]*(from|import) devscene_run_report" -- devscene-flow-host/tests` prints nothing, and the README bullet names the child-process use.
