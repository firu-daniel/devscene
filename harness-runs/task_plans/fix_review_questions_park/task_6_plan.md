### Task 6 — Hold the review-question park's literals aligned across the core, both forks, the planning fork and both reviewers

**Goal:** Tasks 1–4 spell one route across six plugin files: the two re-dispatch forms, the `Park answer:` clause, the `live answer` line, the two origins, the `Review park:` line and the `Park answer consumed:` marker. The lessons ledger requires the change that states one rule in several places to ship the static check that holds them aligned (*"When a change makes agent definitions state one rule in two places … the same change ships the static check that holds the two aligned"*). Add that check as a new source-guard suite. Also update the one assertion in `cli/test/run-gates-park-answer.test.mjs` that pins the core bullet Task 2 rewrote.

**Depends on:** Tasks 1, 2, 3 and 4, whose text this suite reads. **This `cli` task ships after the plugin tasks**, against the configured layer order, because each case reads plugin text that must already be on the branch. If it shipped first, its own test run would fail. The literals it asserts, exactly as those tasks write them:

- **The prompt forms.** In `plugin/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every one parks`, and in `## Invocation contract` of `plugin/agents/branch-reviewer.md` and `plugin/agents/skeptic-reviewer.md` respectively:
  - `Adjust the code-review index at <code_review_path> and the per-finding files in <code_review_findings_dir> per the answers to your questions.`
  - `Adjust the skeptic-review index at <skeptic_review_path> and the per-finding files in <skeptic_review_findings_dir> per the answers to your questions.`
- **The clause.** Each agent's form line ends with ` Park answer: <question_file> + <answer_file>.`.
- **The live-answer label.** The text `live answer` appears in that core section and in both agents' `## Invocation contract`.
- **The marker.** `Park answer consumed: ` appears in both agents' `## Invocation contract`, and `Park answer consumed:` in the core section.
- **The origins.** `Phase B review questions` and `Phase C2 review questions` appear in the core section, in `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Override 2 — resumability`, and in `plugin/instructions/plan_orchestration_instructions_autonomous.md` → ``### `<escalate>` — the clarification reroute``.
- **The `Review park: ` line.** It appears in the core section and in the autonomous fork's `## Mode contract — bindings`.
- **The `<ask>` rows.** A row opening ``| `<ask>` |`` appears in the core's `## Mode contract — bindings this file uses` and in both `plugin/instructions/plan_orchestration_instructions_autonomous.md` and `plugin/instructions/plan_orchestration_instructions_semi_autonomous.md` → `## Mode contract — bindings`.
- **The deleted bullet.** The core's `### D.2 Done summary` carries no line opening `- **Review questions:`. Neither `### B.1 Generate the review plan` nor `### C2.1 Generate the skeptic review` contains `retained, not acted on`.
- **The rewritten must-not bullet.** The core's `## What you must NOT do` bullet opening `- Do NOT open a park` is now exactly: ``- Do NOT open a park's question or answer file before Phase D, and never compose a dispatch or a question file from its content. Its paths travel only in G.2's `Park answer:` clause and in a review answer re-dispatch's (`## Review questions — every one parks`).``

**Story-wide constraints this task acts on:**
- **The suite reads a fixed list of files, never a tree.** It is therefore not a tree guard and owes no `treeGuards` entry (`plugin/instructions/unit_loop_core.md` → `## The test-run rule`, point 8, *"a test reading one fixed file is not a tree guard"*). This matches `cli/test/run-gates-park-answer.test.mjs`, which reads seven fixed files and is not registered.
- **Every literal is a constant in the test file, never read from a plugin file.** An edit made to every prose copy at once must still fail the suite (`cli/test/commit-step-calls.test.mjs` header, the `DEFINITION` rationale).
- **No test writes inside this checkout** (`.claude/context/conventions.md` → `## The testing bar`).

### Targets

- `cli/test/review-questions-park.test.mjs` (new)
- `cli/test/run-gates-park-answer.test.mjs`

**Work:**

- [ ] **`review-questions-park.test.mjs`: the header.**
  - Open with the rule it enforces: a review question's park route is spelled identically by every file that writes it and every file that reads it.
  - State that it is a source guard, the last resort `.claude/context/conventions.md` → `## The testing bar` permits, because the route is orchestrator prose that no behavioural test starts.
  - **Deliberately not covered:** whether a live session follows the route. That is tried by hand on a throwaway branch where a reviewer returns a question.
  - Each assertion reads one section, sliced from its heading to the next heading of the same or a higher level. A heading that is not found fails its case by name. Reuse the `section` / `lineStarting` shape `run-gates-park-answer.test.mjs` already uses, copied into this file rather than imported, because that suite exports nothing.
- [ ] **`review-questions-park.test.mjs`: the cases.** Write one `test(...)` per group in **Depends on**, with `node:assert/strict` and `WORKSPACE_ROOT` from `./helpers/fixture.mjs`:
  - (a) the prompt forms and the clause;
  - (b) `live answer` and the marker;
  - (c) the origins;
  - (d) the `Review park: ` line and the `<ask>` rows;
  - (e) the deleted bullet and the `retained` wording.
- [ ] **`review-questions-park.test.mjs`: prove the suite can fail.** For each case, flip one asserted literal in a scratch copy of the text inside the test, never on disk. Assert that the case's check function rejects it, so no case passes vacuously. This follows `cli/test/agent-return-schemas.test.mjs`'s *"each is also run once on an inline bad sample it must reject"*.
- [ ] **`run-gates-park-answer.test.mjs`, case (f).** Case `'(f) the core forbids reading a Phase G answer and quoting one into a question file'` holds the only `assert.equal` on `lineStarting(mustNot, '- Do NOT open a park')`. Replace that assertion's expected string with the rewritten bullet in **Depends on**, byte for byte. Change no other assertion, and no other part of the header; case (f)'s `byPath` assertion on G.2 stays as it is.

**Verification:**

- `npm test --workspace cli -- test/review-questions-park.test.mjs` exits `0`, with a non-zero test count and `fail 0` in the TAP summary.
- `npm test --workspace cli -- test/run-gates-park-answer.test.mjs` exits `0`, with `fail 0`.
- Open `cli/test/review-questions-park.test.mjs`. It has no `writeFile`, `mkdir` or `rm` call, and it reads only the six fixed plugin files named in **Depends on**.
