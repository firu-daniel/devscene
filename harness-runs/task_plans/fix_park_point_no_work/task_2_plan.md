### Task 2 — Declare the `park_point_landed` outcome in the layer-implementer contract and schema

**Goal:** `layer-implementer` has a fourth closing outcome, `park_point_landed`, for a park-point unit whose person-made change is already on `HEAD`. It replaces the `implemented` the contract tells such a unit to return today. Today that `implemented` makes the flow host commit with `--require-work`, and the wrapper refuses the index-only commit as `no_work`.

**Background this task acts on.**

- Two park-point kinds exist. A **workflow park point** is a detail file carrying `### Workflow change (applied by hand)`. A **maintainer-step park point** is a detail file whose work waits on something only a person can do: a re-lock, a provisioning step, a symlink or a file mode. Its bullets have you check `HEAD` and change no file. The task prompt's example is `harness-runs/task_plans/refactor_python_workspace_layout/task_3_plan.md`, whose bullet says *"On the branch: change no file and return `implemented`"*. A detail file already written that way must now close on `park_point_landed`.
- Per the task prompt's 2026-12-15 decision, the maintainer-step kind gets **no plan-writer marker and no separate implementer paragraph**. The outcome is defined once, in `### Return fields` → `outcome`, and that definition covers both kinds. The workflow paragraph changes only the outcome it names.
- The wire literals the corpus test `cli/test/workflow-park-point-corpus.test.mjs` holds stay byte-identical: the label `**A workflow park point, in every mode.**`, the heading `### Workflow change (applied by hand)` and the blocker prefix `workflow park point: `. The not-on-tip `blocker` path is unchanged: a park point whose change is not on `HEAD` still parks.
- Name: `park_point_landed`. The prompt's suggestions, `waiting_answer` and `waiting_user_owed`, describe the wait, while this outcome fires only once the wait is over. Spell the token byte-for-byte.
- `.claude/context/plugin.md` → `## Writing agent prose` binds this file: direct instructions, no rationale, every edge case kept, and growth only for the new behaviour.

**Where this layer stops.** This task defines the outcome and its fields. Routing it in the instruction cores is Task 3's. The graph edges are Task 1's. Keeping the commit off `--require-work` and narrating its clause are Task 4's.

### Targets

- `plugin/schemas/layer-implementer.return.json`
- `plugin/agents/layer-implementer.md`

**Work:**

- [ ] `layer-implementer.return.json`: insert a `oneOf` variant after the `already_passing` variant and before `blocker`, in the closed dialect the other variants use:
  - `outcome` `{ "const": "park_point_landed", "description": … }`;
  - `cause` (`type` `string`, `minLength` 1);
  - `flags`, with the same `items` and description as the siblings;
  - `required: ["outcome", "cause"]` and `additionalProperties: false`.

  The variant's `description` is one sentence: a park point whose person-made change is on `HEAD`, with no file changed.
- [ ] `layer-implementer.md` → **A workflow park point, in every mode.**: in *"Every stated change present: change no file and return an `outcome` of `implemented` — the commit step lands the readiness index alone."*, replace `implemented` with `park_point_landed`. Leave the rest of the paragraph byte-identical, blocker line included.
- [ ] `### Return fields` → `outcome`: add `park_point_landed` beside `prohibited` and `already_passing`. The bullet must say all of this:
  - **When it applies.** The unit is a park point and the person's change is on `HEAD`. A park point is either a workflow park point, or a unit whose detail file waits on a change a person makes by hand and has you change no file once that change is on `HEAD`.
  - **What it requires.** This layer changed no file. Return it in place of whatever outcome the detail file names for that case, `implemented` included.
  - **What it never covers.** A unit that changed any file returns `implemented`.

  In the same bullet's closing sentence on mutual exclusion, add that `park_point_landed` is returned only by a layer that changed no file. A park point whose change is missing stays `blocker`, as the bullet already says.
- [ ] `### Return fields` → `flags` and `cause`:
  - In `flags`, list `park_point_landed` beside the other three outcomes.
  - In `cause`, extend the outcome list to `prohibited`, `already_passing` and `park_point_landed`. Add one sentence: a `park_point_landed` cause names the commit on `HEAD` that carries the change, its short hash and subject (`git log -1 --format='%h %s' -- <path>`), or, for a deletion, that the path is absent at `HEAD`.

**Verification:**

- `grep -n park_point_landed plugin/agents/layer-implementer.md plugin/schemas/layer-implementer.return.json` shows the schema variant and every bullet above. The outcomes `### Return fields` names equal the schema's five `outcome` consts: `implemented`, `prohibited`, `already_passing`, `park_point_landed` and `blocker`.
- `git diff -- plugin/agents/layer-implementer.md` shows the workflow paragraph's label, heading literal and `workflow park point: ` blocker line unchanged, and no new bold-labelled paragraph.
- Reading the workflow paragraph and the `outcome` bullet together: the re-lock detail file named above, with its lock on `HEAD`, now closes on `park_point_landed`. With the lock missing, it still returns `blocker` with its exact request.

**Deviations from plan:**

- **Assumption:** the `outcome` bullet's `blocker` clause read *"a workflow park point whose change is not on the branch tip included"*; it now reads *"a park point …"* so the missing-change case covers both park-point kinds the new `park_point_landed` definition names. No file outside `plugin/agents/layer-implementer.md` quotes the old clause (`grep -rln "park point whose change" cli/test cli/src plugin docs`). Reversible by restoring the word `workflow`.
