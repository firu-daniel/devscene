### Task 30 — Hold the reviewers' definitions and schemas to the one saving and verdict rule

**Goal:** A static suite fails when a reviewer's definition, its return schema and `review_files.md` stop stating the same verdict and saving rule.

**Depends on:** Tasks 5–18, whose final text it reads.

**Why it exists.** The rule is stated once, in `plugin/instructions/review_files.md`, and repeated in machine form by ten schemas. `harness-runs/lessons.md` → *"When a change makes agent definitions state one rule in two places …, the same change ships the static check that holds the two aligned."* This is a source guard, the last resort `.claude/context/conventions.md` → `## The testing bar` permits: no behavioural test starts a reviewer session.

**Registration.** This test reads a tree of repository files. Task 33 adds its `treeGuards` entries to `devscene.config.json`.

### Targets

- `cli/test/review-files-corpus.test.mjs` (new)

**Work:**

- [ ] Open with a header stating the rule the suite enforces, that it is a source guard and why, what it deliberately does not cover (whether a live reviewer follows its definition; whether the prose around a rule is right), and its registration. Write each check as a function over text, and run each once more on an inline bad sample it must reject, so none can pass vacuously.
- [ ] The schema check, from a literal table in the test. `PASS` and `FAIL` both require the saved file's field: `index_path` for `skeptic-reviewer`; `findings_file` for `architecture-reviewer`, `business-parity-reviewer`, `docs-reviewer`, `layer-reviewer`, `qa-tester`, `review-plan-reviewer`, `task-plan-reviewer` and `ui-tests-plan-reviewer`. `must_fix_count` on `FAIL` has `minimum` `0` for `architecture-reviewer`, `business-parity-reviewer`, `skeptic-reviewer` and `qa-tester`, `1` for the other graded ones, and is absent for `docs-reviewer`. `branch-reviewer`'s `returned` requires `index_path` and has no `PASS` or `FAIL`. `blocker` and `qa-tester`'s `blocked` declare no saved-file field.
- [ ] The citation check: the plugin files that name `review_files.md` — itself, the directory's `README.md`, and the two modules whose rosters list it (`agent_return_contract.md`, `plan_review_rounds.md`) excluded — equal its `## Who may cite this` roster, both ways; and each agent on that roster names `## The saving rule`, `## The verdict` or `## A file with no finding`.
- [ ] The stale-text check: no file under `plugin/agents/` or `plugin/instructions/` carries `when PASS.`, `must not touch disk`, `touches no disk`, `agent wrote no file`, or `only when it has findings to write` / `only when you have findings to write`, reported as `<file>: <literal>`.

**Verification:**

- `npm test --workspace cli -- test/review-files-corpus.test.mjs` passes.
- Each bad sample fails for the reason its case names.
- The suite creates nothing in the checkout.

**Deviations from plan:**

- **Assumption:** the schema check holds each reviewer to a closed outcome list, so `docs-reviewer`'s `phase_disabled`, which the plan does not name, is listed with `blocker` as declaring no saved-file field, per `review_files.md` → `## The saving rule` (*"its phase is off"*). Reversible: it is one cell of the test's literal table.
