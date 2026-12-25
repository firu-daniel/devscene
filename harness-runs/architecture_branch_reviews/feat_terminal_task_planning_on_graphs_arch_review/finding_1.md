### 1. Point the walker suite's citations at rules that still exist

**Site:** `cli/test/flow-walker-resume.test.mjs` — the header paragraph opening *"Citations abbreviated below"*, the paragraph opening *"Not covered here, deliberately"*, and each comment opening `// core:` or `// setup:`.

**Problem.** `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` states that a rename in `plugin/` is an edit to every file that quotes the string. This branch removed the paragraph **Continuing a saved walk.** from `plugin/instructions/task_plan_writing_instructions_core.md` → `## The walker — routing is its, judgement is yours`, and the **review** and **continue** outcomes from that file's `## Setup (once per session)` step 5. The suite still cites both:

- The header defines *core* as that removed paragraph and *setup* as step 5.
- Cases (1), (2), (4), (5), (6), (7) and (12) quote *core* sentences that are gone, such as *"Issue no `start`"*, *"a dispatch was pending when the last session ended"* and *"any other `binding:` — the walk finished"*.
- Case (7) quotes from *setup* *"**review** (send the existing draft back through its loop's gates, neither rewritten nor skipped)"*, which step 5 no longer holds.
- *"Not covered here"* says the choice between continuing and falling back is the prose of the core. It is now made in `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py` → `decide_planning_entry`.

The header also names a *walker STATE* paragraph of `cli/templates/scripts/flow-walker.sh`. That header has none; its paragraphs include `USAGE`, `ROUNDS`, `OUTPUT` and `EXIT CODES`.

The suite's own rule is that every expected action cites its rule *"by heading and quoted substring"*, so these citations have to resolve. The assertions are right and still pass.

**Fix.** Comments only, in `cli/test/flow-walker-resume.test.mjs`. Change no assertion.

- [ ] Remove the *core* and *setup* abbreviations from the header. Add *walker EXIT CODES* to the listed paragraphs of `flow-walker.sh`.
- [ ] Replace *walker STATE* in the header with `devscene-flow-host/README.md` → `## What it reads, answers and keeps` → **Resuming a round.**, and repoint each `walker STATE:` comment: a comment on how a round reopens from its files goes to that README paragraph, a comment on what `current` prints goes to *walker USAGE* or *walker OUTPUT*. Quote only words the cited place holds.
- [ ] Cases (1), (2), (4) and (12): cite *walker USAGE*, `current` *"re-renders the saved pending step in the form it was printed"*.
- [ ] Case (5): cite *walker USAGE*, *"`binding: <ask>` is `answer`"*.
- [ ] Case (6): cite *walker USAGE*, *"a finished walk, re-printed but continued by nothing"*.
- [ ] Case (7): cite *walker EXIT CODES*, *"`current` with no saved walk"*, for the missing walk, and the README paragraph for the reviewed draft.
- [ ] In *"Not covered here"*, name `decide_planning_entry` in `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py` as what chooses between continuing and falling back.

**Verification:** `npm test --workspace cli -- test/flow-walker-resume.test.mjs` passes, and no comment in the file cites **Continuing a saved walk.** or *walker STATE*.

**Deviations from plan:** Two *walker OUTPUT* quotes the fix list does not name, on `wait` and on the held-outcome `binding` in case (11), no longer matched the header word for word. Each is now split into two quotes the header holds.
