### Task 13 — Let the plugin corpus checks admit the cut planning instructions

**Goal:** Three suites pin text in `plugin/instructions/task_plan_writing_instructions_autonomous.md` that Tasks 17 and 18 move or remove. Make them hold before and after those tasks, so that each passes them at its own commit.

**What moves.** `## Override 2 — resumability` goes. What it says about answered pairs of the implementation phases, with both review-question origins, `Phase G test-fix-plan-writer` and the sentence that forbids opening a Phase G answer, is held by `plugin/instructions/plan_orchestration_instructions_autonomous.md` → ``### `<escalate>` — the clarification reroute`` after Task 17. The file's one citation of `untrusted_input.md` → `## The markers` goes with it, and `docs/instruction-files.md` drops the file from that module's list in Task 22, a later commit.

**Where this task stops.** It edits no plugin file and no document.

### Targets

- `cli/test/review-questions-park.test.mjs`
- `cli/test/run-gates-park-answer.test.mjs`
- `cli/test/untrusted-input-corpus.test.mjs`
- `cli/test/flow-walker-resume.test.mjs`
- `cli/test/flow-walker-ui-and-reentry.test.mjs`

**Work:**

- [ ] `review-questions-park.test.mjs`, case (c): require both origins in the core and in the implementation fork, and no longer in the planning file. Its breaking copy changes the implementation fork instead.
- [ ] `run-gates-park-answer.test.mjs`: case (c) drops the planning file. In the case on the no-read sentence, the task flow's carrier is the planning file's `## Override 2 — resumability` or the implementation fork's reroute section, through a function `taskFlowCarries(planning, implementation, sentence)` that also accepts a planning file without that heading. The two user-review sites stay required. Add literal cases: either carrier alone passes, neither fails.
- [ ] `untrusted-input-corpus.test.mjs`: the planning file's markers citation is optional, at most one, in the corpus case, and in the roster check that file may be listed without citing the module. Every other file stays exact. Add literal cases for both tolerances and for a second file, which is refused.
- [ ] `flow-walker-resume.test.mjs` and `flow-walker-ui-and-reentry.test.mjs`: comments only. They test `start`, `next` and `current`, which semi-autonomous planning keeps. Where a comment names an Override of the planning file, name the walker's own rule instead.

**Verification:**

- The five files pass on the tree this task leaves, where the planning file still has all its sections.
- The new literal cases cover the tree after Tasks 17, 18 and 22, with the breaking input held as data; no file is planted in the checkout.
- `cli/test/assumption-line-corpus.test.mjs` and `cli/test/main-repo-resolution-corpus.test.mjs` need no change: the planning file keeps its ask-vs-assume section and its `<MAIN_REPO>` row.
