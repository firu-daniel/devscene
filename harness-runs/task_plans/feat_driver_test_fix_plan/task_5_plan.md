### Task 5 — Add `host/gates_parks.py` and its templates: the driver's Phase G park texts

**Goal:** Render the title and body of every park the driver raises for G.2 and G.3, each from a package-data template. This covers the `fixable: 0` park, which offers only routes the flow can carry out, and the writer's and the gate's escalations. Under the `Park answer:` clause, each names the index by its repo-relative path, so the engine's lookup and `resolve_gate_round`'s pending test find the pair.

**Depends on:** Task 1, which states the `fixable: 0` park's two routes in `plan_orchestration_instructions_core.md` → `### G.2 Write and review the test fix plan` → **The `fixable: 0` park's routes.**, one bullet line each, followed by two one-line sentences: stopping the run is not an answer (a park left unanswered runs nothing; a run is stopped through `<state_dir>/STOP` or the kill switch), and going on to Phase D is not a route. This task's template carries those two bullet lines and two sentences byte for byte; Task 9 holds the bullets equal. "Stop the run" is not offered as an answer: every answer relaunches the driver and reaches `test-fix-plan-writer` in answer mode, which has no stop outcome.

**Where this layer stops.** This module returns text. Writing the question file, choosing the raising node and deciding when a walk parks are **Task 7**'s, through `host/run_records.py` → `write_park`, which adds the `# <title>` line and the `Raised by:` line itself. The reasons it renders are Task 2's `<escalate>` reasons: `not_fixable`, `questions`, `blocker`, `error` and `cap`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/gates_parks.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/gates_templates/not_fixable_park.md` (new)
- `devscene-flow-host/src/devscene_flow_host/host/gates_templates/writer_park.md` (new)
- `devscene-flow-host/src/devscene_flow_host/host/gates_templates/gate_park.md` (new)
- `devscene-flow-host/tests/test_gates_parks.py` (new)

**The contract this task produces** (consumed by Tasks 7 and 9): `gates_park(reason: str, *, node: str, gate_round: int, index_path: str, under_clause: bool, questions: Sequence[str], blocker: str | None, findings_file: str | None, cap: int) -> GatesPark`, a frozen dataclass `GatesPark(title: str, body: str)`. `GATES_TEMPLATE_DIRECTORY = "gates_templates"`, `NOT_FIXABLE_TEMPLATE`, `WRITER_TEMPLATE` and `GATE_TEMPLATE` are module `Final`s. An unknown reason, or a node outside `write`/`revise`/`arch`/`unfixable_push`, is a `ValueError`.

**Work:**

- [ ] Templates, read through `importlib.resources` as `host/loop_prompts.py` → `loop_template` reads `loop_templates/` (less one trailing newline), with `<…>` tokens replaced in one pass:
  - `not_fixable_park.md` (reason `not_fixable`, node `unfixable_push`). Title: `Phase G round <gate_round>: nothing on the test fix plan is the branch's to fix`. Body lines, in order: `Origin: Phase G test-fix-plan-writer`; `Test fix plan: <index_path>`, always present, which is the string the answer lookup greps; a sentence naming that index's `## Not fixable on this branch` section; a `## Q1 — <title>` section whose body is Task 1's two route bullets verbatim, then Task 1's two sentences verbatim — stopping is not an answer, and Phase D is not a route.
  - `writer_park.md` (reasons `questions`, `blocker` and `error` at `write` or `revise`). Origin `Phase G test-fix-plan-writer`. Each `questions` item becomes `## Q<k> — <its first line>` with its remaining lines (leading blank lines dropped) as the body, as `host/run_exits.py` renders an ask park's items. `blocker` quotes the blocker text. `error` names the third failed check, worded `the writer's return failed its check three times`.
  - `gate_park.md` (reasons `cap`, `blocker` and `error` at `arch`). Origin `Phase G architecture-reviewer gate`. `cap` names the latest `findings_file` and the index's `## Rejected findings` section; `blocker` quotes the blocker; `error` names the failed check.
- [ ] The clause line. On the writer and gate parks, the line `Test fix plan: <index_path>` is present exactly when `under_clause` is true. Without the clause the planner wrote no index, so naming it would make a park that ought to be read by no agent look pending (`plan_orchestration_instructions_core.md` → **Which Phase G answers G.0 consumes.**). The not-fixable park always carries it.
- [ ] No answer or question file is opened or quoted: a later park names an earlier one only by its paths (`### G.2` → **The `Park answer:` clause**). Agent-returned `questions` and `blocker` text goes in as written. It is agent output, not task data, so no untrusted-data markers apply. Text containing `=== END UNTRUSTED DATA` is still never inlined: render `the writer's text contains a reserved marker; see the run log` in its place (`plugin/instructions/untrusted_input.md` → `## The markers`).
- [ ] Docstring: *"The rule:"* naming `### G.2`'s six return routes and **The `fixable: 0` park's routes.** as the text it renders. Under *"Deliberately not covered"*: writing the file, the raising node and consuming a pair.
- [ ] `tests/test_gates_parks.py`, with the header rule; every expected body written out literally:
  - the not-fixable park, with the two route lines, the two sentences after them and the `Test fix plan:` line;
  - a writer `questions` park with two items, with and without the clause;
  - a `blocker` park;
  - the gate `cap` park naming the findings file;
  - the reserved-marker case;
  - the `ValueError` for an unknown reason.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_gates_parks.py` passes.
- The not-fixable body offers exactly two routes, no third: nothing in any template offers stopping the run as an answer, and nothing offers going on to Phase D. The task prompt's decision of 2026-12-11 is that the park offers only routes the flow can carry out.
- The templates sit under the package directory the wheel packages (`devscene-flow-host/pyproject.toml` → `[tool.hatch.build.targets.wheel]` packages `src/devscene_flow_host` whole, as it ships `host/loop_templates/`). Task 10's drive loads them through the installed package.

**Deviations from plan:**
- **Assumption:** the three templates carry the bodies only; the titles are module `Final` format strings (`NOT_FIXABLE_TITLE`, `WRITER_TITLE`, `GATE_TITLE`), since `write_park` adds the `# <title>` line itself. The not-fixable title is the plan's literal text. Reversible: move each title into its template's first line.
- **Assumption:** the plan sets no title or closing question for writer and gate parks. Writer: `Phase G round <n>: test-fix-plan-writer escalated (<reason>)`. Gate: `Phase G round <n>: the architecture gate escalated (<reason>)`. A `blocker`, `error` or `cap` park ends with `## Q1 — How should Phase G continue?`, and a `questions` park ends with its own `## Q<k>` sections. Reversible: the wording lives in the module's `Final`s.
- **Assumption:** on a gate `blocker` holding the reserved marker, the stand-in reads `the gate's text contains a reserved marker; see the run log`, so the text never calls the gate a writer. The writer stand-in is the plan's literal text. Reversible: one `Final`.
- **Assumption:** a reason the node does not raise is a `ValueError`. So are `questions` with no item, `blocker` with none, and `cap` with no `findings_file`. These are added refusals beyond the plan's unknown-reason / unknown-node pair. `under_clause` is ignored on the not-fixable park, which always names the index.
