### Task 21 — Say in the plugin's flow documents who runs the two steps

**Goal:** The two flow documents say that the flow host drives a typed round through its statistics and its improvement observations, and describe no call that fetches observations.

**Depends on:** Tasks 17 to 20, whose files these documents point to. The facts:

- In a round typed in a terminal the flow host walks the graphs of a headless round up to the tick of `R5o`, but for the interactive tests at `R4`. The session runs the clarification digest, the completion check and the round's section of the run summary.
- The session starts the statistics writer and puts the questions to the user, one before a step would overwrite or commit a change of the user's among them.
- The session notes each problem of the interactive tests in an ignored file when it meets it, in a round as in a task run. The flow host adds the notes to the observations.
- `improvement_observations_instructions.md` is the policy for those notes. Both autonomous forks' `Override I` name the parts they follow. `Override D` is gone.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`

**Work:**

- [ ] `AUTONOMOUS_FLOW.md`, the opening paragraphs and `## The wiring table`: the rows on the routing, the hands-on-review entry point, the fix-implementation core, `terminal_walk.md` and the observations.
- [ ] The same file, the prose: step 6 of the inner loop, the section on a hands-on review, the parks, the pause and the dispatch additions, wherever a round's flow host part ends with its docs phase or its session writes statistics or observations.
- [ ] `## Improvement observations`: who writes and commits the file in a typed round, and what an absent file means there. The paragraph on rules that reach the session before it starts to orchestrate goes, because no session keeps notes in its head any more; its one lasting fact, that a problem is noted when it happens, joins the sentence on the notes file.
- [ ] `AUTONOMOUS_FLOW_WHITEBOARD.md`: the same facts where it says who orchestrates a round and who writes its question files.

**Verification:**

- `git grep -nE "flow-walker\.sh observations|end of its docs phase|after the docs phase|Override D|R5s" -- plugin/docs`: no hit that gives the session either step or offers the call.
- `## ` and `### ` headings of both documents are unchanged.
- The two documents state only the flow. They restate no rule of the files they point to.
