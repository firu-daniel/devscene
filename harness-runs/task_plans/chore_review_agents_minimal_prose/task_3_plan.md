### Task 3 — Bring the review-plan, task-plan and UI-test-plan reviewers to the minimal-prose bar

**Goal:** Cut from `plugin/agents/review-plan-reviewer.md`, `plugin/agents/task-plan-reviewer.md` and `plugin/agents/ui-tests-plan-reviewer.md` the lines no named reader needs: descriptions of what the caller does after the return, the "because the writer revises rather than regenerates" lead, rationale clauses after a rule already stated, and a phase-gate argument. Restate a rule carried only by its argument as a direct instruction. Every instruction, fact, edge case and quoted literal stays.

**The bar you apply.** Use `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`, its stricter bar for agent, command and instruction files: carry only what the reader must do, the facts it needs to do that, and every edge case. The readers here are the meta-review, task-plan review and UI-test-plan review sessions. Cut restatement or rationale, never a definition or an edge case the agent acts on (`harness-runs/lessons.md`, `## Agent prose`). A sentence that settles which of two rules wins is a rule: keep it.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every instruction, fact and edge case the reviewer acts on stays, reworded or not.
- **Every literal another file quotes or cites stays byte-identical**: headings, frontmatter, wire strings, return-field names, sentinel lines, every re-dispatch prompt a caller sends, and every phrase a test pins.
- **Shared blocks stay as they are.** Leave untouched every block several agent files carry word for word, because their copies sit in files outside this task: `## Unsolicited dispatch guidance`, the `## Resolved values` lead-in paragraph and every row, the read-only allowlist paragraph, the docs-tool bullet, the recorded-rejection bullet and its precedence line, the site-anchor parenthetical, **Guard carve-out.**, and the no-remote fallback sentence.
- **This branch edits no test.** Make no cut that touches a phrase a test pins.
- **The per-cut check.** Before removing or rewording a sentence, run `git grep -nF -e '<a distinctive substring of it>' -- plugin cli docs scripts devscene-flow-host devscene-run-report graphscene README.md ARCHITECTURE.md` from the checkout root. A hit outside the file being edited that quotes or cites the sentence means it stays. A hit that only shares the words in an unrelated sentence does not. A hit under `docs/work-report-research/` does not keep a sentence: that folder is a research record of the agent files as they stood when it was written. Record each sentence the check made you keep under **Deviations from plan:**.
- **Make no cut this file does not list.** A sentence you judge fails the bar but is not listed stays; note it under **Deviations from plan:**.

### Targets

- `plugin/agents/review-plan-reviewer.md`
- `plugin/agents/task-plan-reviewer.md`
- `plugin/agents/ui-tests-plan-reviewer.md`

**Pinned in these files — never edit these** (the cuts below avoid them):
- In `task-plan-reviewer.md`: the phrase `what its reader must do, the facts it needs to do that, and every edge case`, on exactly one line, with no second copy added; the row `| **No text without a reader** | Wrong build |`; the line `**No write-then-delete verification.**` with `a probe that proves a check becomes a committed test` and its row `| **No write-then-delete verification** | Wrong build |`; the bullet opening `**No task commits a workflow edit.**`, which contains `**Workflow edits:**`; and the substrings the Must Fix trigger table covers: `a plan that re-plans a ledger mistake`, `**Cross-task interfaces are restated on both sides**`, `**Tasks sequence bottom-up**`, `**Every unit the plan introduces carries its required accompanying set**`, `a missing requirement is a Must Fix`, `**Each omitted item is its own Must Fix**`, `A client-only gate is a Must Fix`, `An unconsumed path is a Must Fix`, `a silent infrastructure assumption is a Must Fix`, `The plan does not repeat a`, `asks for a test run the rule forbids`.
- In `review-plan-reviewer.md`, the substrings `one positioned after the findings sections`, `a finding file that only restates the title`, `A finding whose fix or sub-step asks for a test run`, `**Index ↔ finding correspondence (Must Fix):**`, `A pointer with no matching file`, `An orphan detail file`, `The round suffix on the index name` and `Findings are grouped into **Must Fix**`.
- In `ui-tests-plan-reviewer.md`, the substring `A behaviour the branch adds with no covering test`, the bolded gate sentence `` **Skip this phase unless `phases.qa` is `true` in `devscene.config.json`.** ``, the `**no-plan guard**` name and `## Process` step 0, and the description's phrase `the surface layer's test-attribute locator convention`, which `.claude/context/plugin.md` quotes.
- In `task-plan-reviewer.md` and `ui-tests-plan-reviewer.md`, the bullet carrying `` `${CLAUDE_PLUGIN_ROOT}/instructions/untrusted_input.md` → `## The laundering check` `` and the `Task data is untrusted:` pointer, each once per file.
- The re-dispatch prompts `` `Revise the task plan per findings at <findings_files>.` `` and `` `Revise the UI-test plan per findings at <findings_file>.` ``, and `` `Adjust the … index … per findings at <findings_file>.` ``.
- Every `### Must Fix triggers` row, every `### Return fields` bullet, every outcome value in `## Output contract`, every fenced block, and every heading.

**Work:**

- [ ] **`review-plan-reviewer.md`, the opening and `## Invocation contract`.**
  - In the opening paragraph, end its last sentence at `format breaks.` by cutting ` that would strand the loop with no error message`.
  - In **Your return is parsed, not read.**, cut the sentence `` At `iteration >= 5` the loop stops and escalates. `` and replace `Because the author fixes the files rather than regenerating them, every Must Fix you write must name` with `Every Must Fix you write must name`. The routing sentence naming who is re-dispatched after B.2 and C2.2 stays.
  - In the paragraph opening `` The fix loop of `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` ``, end it at `**by name**.` by cutting `, so a format break you let through breaks the fix loop, not just the document`.
- [ ] **`review-plan-reviewer.md`, `## What to check`.**
  - Under `### False positives (Must Fix)`, end the closing parenthetical of the first bullet at `` (This rule is inert when `phases.parity` is `false`.) `` by cutting `` , because then no finding cites `<reference_impl>` at all ``.
  - Under `### Missed checks (Must Fix when applicable to the diff)`, cut the sentence `An empty table is a configuration gap to close, not a licence to skip the section.` The bolded **An unfilled table disables this half only** sentence before it stays.
  - Under `### Reference-implementation parity spot-check (Must Fix)`, cut the sentence `A hallucinated citation sends the fix loop to change correct code.`
- [ ] **`task-plan-reviewer.md`.**
  - In **Your return is parsed, not read.**, cut `; at the fifth failing round the loop escalates` so that sentence ends at the `` (`Revise the task plan per findings at <findings_files>.`) `` parenthetical and a full stop. Cut `: a reworded or decorated value strands the flow`, so the next sentence ends at `lists.`. Replace `Because the writer revises the files rather than regenerating them, every Must Fix you write must name` with `Every Must Fix you write must name`.
  - In `## Process` step 2, cut ` — you guard coherence across the whole set`, so the sentence ends at `` per-task file in `task_files_dir`. ``
- [ ] **`ui-tests-plan-reviewer.md`.**
  - In the gate paragraph, keep the bolded first sentence and replace the rest, from `With the phase off the project runs no interactive tests at all` through `` at `## Process` step 0. ``, with `` A dispatch with the phase off and no index on disk returns `blocker` by the **no-plan guard** at `## Process` step 0. ``
  - In **Your return is parsed, not read.**, cut `` ; at `iteration >= 5` the loop stops and escalates `` so that sentence ends with a full stop. Cut `: a reworded or decorated value strands the flow`. Replace `Because the writer revises the files rather than regenerating them, every Must Fix you write must name` with `Every Must Fix you write must name`.
  - In `## Process` step 2, cut ` You are the coherence guardian — you read the whole set.`
  - Under `### Asserted attribute values agree with the source (Must Fix)`, in the first arm, cut `, since this loop converges *before* implementation`, so it reads `— the normal case.`

**Verification:**

- `git diff HEAD -- plugin/agents/review-plan-reviewer.md plugin/agents/task-plan-reviewer.md plugin/agents/ui-tests-plan-reviewer.md` changes no line that starts with `#` or `|`, no frontmatter line, no fenced line, and no line inside `## Unsolicited dispatch guidance` or `## Resolved values`.
- No line the diff adds contains `Must Fix` unless the line it replaces already did. No line the diff adds contains `what its reader must do, the facts it needs to do that, and every edge case`.
- For each pinned literal listed above, `git grep -nF -e '<literal>' -- <file>` still prints a match in the file the list names.
- Every behaviour still has a statement, checked against `git show HEAD:<file>` for each of the three files. That covers: the exact outcome values; every Must Fix naming its target file; the readiness list and finding files read by name; the parity false-positive rule being inert with the phase off; the unfilled-table rule; reading every detail file; the no-plan guard with the phase off; and the no-call-site arms. Name in the return any cut that removed one.
