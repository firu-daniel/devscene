### Task 2 — Give `branch-reviewer` and `skeptic-reviewer` a `corpus_staleness` return field

**Goal:** Give both end-of-branch reviewers a way to report a conventions document the branch has made stale. Each reports it as a `corpus_staleness` return entry, in the plan writer's two types and wording, and never as a question or a finding, so it never parks a run and never sends an implementer to edit a conventions document.

**The decision this carries out** (task prompt, quoted): *"`branch-reviewer` and `skeptic-reviewer` report a conventions document that the branch has made stale as a `corpus_staleness` return entry. They use the plan writer's two types and its wording, and never raise it as a question, so it never parks a run. … The bar stays 'the branch's work falsifies a rule the document states'."* Duplicate entries are accepted: neither reviewer reads the plan writer's entries, and the plan writer never reads theirs.

**Where this layer stops.** This task defines the field: its prose, its schema and when the agent emits it. It does not decide what any caller does with it. Later tasks own that:

- Task 5 makes the flow host's drivers record it.
- Task 11 makes an engine session record it and tells the core it never parks.
- Task 3 adds the cli static check that holds the two type sub-bullets byte-identical to the plan writer's.

### Targets

- `plugin/agents/branch-reviewer.md` → `### Return fields`, and one rule in its review procedure.
- `plugin/agents/skeptic-reviewer.md` → `### Return fields`, and one rule in its review procedure.
- `plugin/schemas/branch-reviewer.return.json` → the `returned` variant.
- `plugin/schemas/skeptic-reviewer.return.json` → the `PASS` and `FAIL` variants.

**Work:**

- [ ] `branch-reviewer.md` → `### Return fields`: add a `corpus_staleness` bullet after `questions`:
  - Its head is `` - `corpus_staleness` (array of strings) — `returned`, omitted when none: one entry per conventions document this branch's work falsifies a rule of, or per directory it lands in that no layer describes. Each entry opens with its type, one of exactly two: ``.
  - Then the two indented type sub-bullets, copied **byte for byte** from `plugin/agents/task-plan-writer.md` → `### Return fields` → `corpus_staleness`. These are the two lines beginning `` - **`stale-rule`** — `` and `` - **`undescribed-layer`** — ``, each with two leading spaces. They name `<layer_path_map>`, which this agent's `## Resolved values` already declares.
- [ ] `skeptic-reviewer.md` → `### Return fields`: the same bullet, with its outcome clause `` `PASS` and `FAIL`, omitted when none `` in place of `` `returned`, omitted when none ``, and the same two sub-bullets byte for byte.
- [ ] In each agent's procedure, add one rule where the agent checks the diff against the conventions documents. For `branch-reviewer`, that is Pass 1. For `skeptic-reviewer`, it is `## Process`. The rule, in direct-instruction form:
  - *"When this branch's work falsifies a rule a conventions document states, or lands in a directory only the catch-all row of `<layer_path_map>` covers, return it as a `corpus_staleness` entry — never a question and never a finding: a conventions document is never an implementer's target."*
  - Add no rationale and restate nothing another file owns. `.claude/context/plugin.md` → `## Writing agent prose`, *"An agent's growth is paid for by behaviour"*, binds this edit.
- [ ] Both schema files: add `"corpus_staleness": { "type": "array", "minItems": 1, "items": { "type": "string", "minLength": 1 }, "description": "…" }` to every variant the prose names: `returned` for `branch-reviewer`, and `PASS` and `FAIL` for `skeptic-reviewer`. Leave it out of `required`. Copy the description's style from `plugin/schemas/task-plan-writer.return.json` → `corpus_staleness`.

**Verification:**

- Every tree guard registered over this task's paths passes, as `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 7 runs them. The guards over `plugin/**/*.md` and `plugin/schemas/**` hold each definition's `### Return fields` to its schema.
- Each schema file still parses as JSON: `jq empty plugin/schemas/branch-reviewer.return.json plugin/schemas/skeptic-reviewer.return.json` prints nothing.
- `diff` the two type sub-bullet lines of each reviewer against those of `plugin/agents/task-plan-writer.md`: they are identical.
- `grep -n "corpus_staleness" plugin/agents/branch-reviewer.md plugin/agents/skeptic-reviewer.md` shows the field and the procedure rule in each. Neither rule mentions `questions` as a route for a stale document, except to forbid it.
