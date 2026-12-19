### 5. The flow document says `Dd` stays open in two cases only, and leaves out a third

**Site:** `plugin/docs/AUTONOMOUS_FLOW.md` → the table row **Routing of the planning loop**, "hands the engine session off there in two cases only"; and **6. The closing phase (Phase D).**, "except in the two cases the **Routing of the planning loop** row names"

**Problem.** The row names a list with another run's section and a docs phase found off. The driver also leaves `Dd` open when the committed list's section for this run does not parse (`devscene-flow-host/src/devscene_flow_host/host/docs_survey_step.py` → `_unreadable`, which answers `LISTED_OUTCOME`). `devscene-flow-host/README.md` and `docs/flow-graph-walker.md` both name that third case. The sentence describes the tool and no step fails on it, hence Should Fix.

**Fix.**

1. In the routing row, replace "The driver leaves `Dd` open and hands the engine session off there in two cases only: the list holds another run's section that this run's section does not come before, or the docs phase was found off" with:

   "The driver leaves `Dd` open and hands the engine session off there in three cases only: the committed list's section for this run does not parse, the list holds another run's section that this run's section does not come before, or the docs phase was found off"
2. In **6. The closing phase (Phase D).**, replace "except in the two cases the" with "except in the three cases the".

**Verification:** `grep -n "two cases" plugin/docs/AUTONOMOUS_FLOW.md` finds neither sentence.
