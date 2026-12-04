### 2. Three citations still name the planning core's `## Setup` step 7, which this branch renumbered to step 6

**File:** `cli/test/flow-walker-ui-and-reentry.test.mjs` (the file header, "that file's `## Setup (once per" … "session)` step 7"; and the comment above `const resumed = [{ start: true, entry: 'plan_writer' }, RETURNED];`, "session)` step 7, \"**extend** gives `plan_writer`\""); `docs/flow-graph-walker.md` (the **Cost.** paragraph, "The core's `## Setup` step 7 mapping of **extend** to `ui_writer`")

Task 4 deleted step 6 of `plugin/instructions/task_plan_writing_instructions_core.md` → `## Setup (once per session)` ("Establish the run mode — grep first …"), so the old step 7 ("**Start or continue the walker.** … **extend** gives `plan_writer`, except where … which gives `ui_writer`") is now step 6. The section now has six steps. The branch updated its plugin citers: `task_plan_writing_instructions_autonomous.md` (**Resume-from-ledger (planning).**, "the core's `## Setup` step 6"), `branch-start-plan-autonomous.md` (its `<scripts_dir>` row) and the core's own `## Convergence`. Three citers outside `plugin/` still say step 7:

- `cli/test/flow-walker-ui-and-reentry.test.mjs`'s header names the rule its re-entry cases enforce as "that file's `## Setup (once per session)` step 7". This branch edited this suite (cases `(3)` and `(14)`) and left the header alone.
- The same suite's comment on the answered-cap-park case quotes "**extend** gives `plan_writer`" as step 7's text.
- `docs/flow-graph-walker.md`'s **Cost.** paragraph says, in the present tense, "The core's `## Setup` step 7 mapping of **extend** to `ui_writer` … stays as the fallback". This branch edited that document as well (Task 18).

Each of these points at a step that no longer exists. A maintainer following one lands on nothing, or on `## The walker`. These are a test-file comment and a sentence of record, so this is a Should Fix.

Leave the earlier sentence in `docs/flow-graph-walker.md` that reads "The new `## The walker` section, `## Setup` step 7 and the `<scripts_dir>` row are new text the walker costs" unchanged. It records what the pilot added at the time, and the step was 7 then.

**Fix:** change `step 7` to `step 6` at each of the three sites and change nothing else:

1. `cli/test/flow-walker-ui-and-reentry.test.mjs`, file header: `session)` step 7 and `plugin/instructions/task_plan_writing_instructions_autonomous.md` →` becomes `session)` step 6 and `plugin/instructions/task_plan_writing_instructions_autonomous.md` →`.
2. The same file, the comment above `const resumed = [{ start: true, entry: 'plan_writer' }, RETURNED];`: `// session)` step 7, "**extend** gives `plan_writer`", through `start`.` becomes `// session)` step 6, "**extend** gives `plan_writer`", through `start`.`.
3. `docs/flow-graph-walker.md`, the **Cost.** paragraph: `The core's `## Setup` step 7 mapping of **extend** to `ui_writer`` becomes `The core's `## Setup` step 6 mapping of **extend** to `ui_writer``.

The test-file edits change comments only, and no assertion changes.
