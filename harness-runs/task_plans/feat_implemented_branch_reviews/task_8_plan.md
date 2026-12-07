### Task 8 — Build the reviewer's prompt from the core and narrate its dispatch

**Goal:** A review row's generating dispatch gets its prompt and its heartbeat. `LoopPromptBuilder` cuts the reviewer's dispatch block from the orchestration core heading the `generate` node's `promptSource` names (`### A1.5.1` / `### A2.1`) and fills its path placeholders; `EntryLoopExecutor` narrates the core's heartbeat and checks that a `FAIL` names the row's index. `UnitAnswers` reads a park's origin against its own graph, so an answered reviewer escalation reaches only its own row's reviewer.

**Depends on:**
- Task 3: under each of those headings the dispatch block is the **only** fenced block.
- Task 4: `HarnessConfig.default_branch: str`.
- Task 6: `call_failures.origin_node(graph: FlowGraph, raised_by: str | None) -> str` — the second word when the first is `graph.flow` and the second a node id, else the first word.
- Task 7: `entry_loop.GENERATE_NODE == "generate"`, `ReviewGenerator(agent, step, label, review_entry, tokens: tuple[tuple[str, str], ...])` and `LoopRow.generator`.

**Story-wide constraints this task acts on.** The reviewer's dispatch block is cut from the core, never copied into code (`harness-runs/lessons.md` → *"A text template a program renders … ships as its own file of package data"*: the one copy is the core's). The only addition a dispatch may carry is one trailing `context_notes:` line. The reviewers resolve `<reference_impl>` themselves, so no `parity.*` value is filled here.

**Where this task stops.** Constructing the builder with the graph and plugin directory is Task 9's (`host/loop_run.py`); the park whose answer this delivers is written by Task 10; consuming it is Task 7's `on_committed(generator.label)`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_answers.py`
- `devscene-flow-host/tests/test_loop_prompts.py`

**Work:**

- [ ] `LoopPromptBuilder.__init__` gains keyword parameters `graph: FlowGraph | None = None` and `plugin_dir: Path | None = None`. For a row with a generator it reads the `GENERATE_NODE` dispatch node's `promptSource` through `records/prompt_blocks.py` → `parse_prompt_source` / `read_prompt_blocks` at construction, and raises `ValueError` naming the cause when `graph` or `plugin_dir` is `None`, the node is missing or declares no `promptSource`, or the heading carries other than exactly one block (`RecordError` from the reader propagates unchanged).
- [ ] `__call__` for a `Dispatch` at `GENERATE_NODE` whose agent is the generator's: the block with `<default_branch>` replaced by `read_config(repo_root).default_branch` and each `<name>` of `generator.tokens` by its template through `loop_path`, in one pass through `render_loop_template` (`finding_<N>.md` and every other `<…>` stay literal), then — when `notes(generator.label)` is non-empty — a newline and those notes. The agent check admits the generator's agent beside `layer-implementer` and `layer-reviewer`.
- [ ] `EntryLoopExecutor.run` for a dispatch at `GENERATE_NODE`: resolve no unit; narrate `[<row> · <generator.step> · iter <iteration>] → <agent>`; delegate. A `Completed("FAIL")` whose `detail`, made repo-relative as `_repo_relative` does, is not the rendered `row.index` becomes `Failed("agent", "<agent> FAIL names <detail>, not <index>")`; a blank or absent `detail` becomes `Failed("infra", "FAIL carries no findings_file")`; and a `Completed("FAIL")` naming the rendered `row.index` when that index is not a file under the executor's `repo_root` becomes `Failed("agent", "<agent> FAIL named <index> but wrote no file")`, `<index>` repo-relative. Each of these `Failed` results is the `generate` dispatch's own, which Task 1's graph routes through `generate`'s `error` outcome to `<escalate>`: its answered escalation re-dispatches the reviewer, because `generator.review_entry` (`*g`) is still `[ ]`. So a `FAIL` never reaches `commit_review` without its index on disk, and the run never parks at a function node whose re-run cannot succeed (`harness-runs/lessons.md` → *"A park the run cannot honour on resume is not a park"*). Task 7's absent-index refusal in `commit_review` stays as a defensive check this makes unreachable on the ordinary route.
- [ ] `loop_answers.py`: `UnitAnswers` keeps a pair whose origin, read by `call_failures.origin_node(graph, pair.raised_by)`, is a `DispatchNode` of `graph`; `raised_by_node` is no longer imported. Docstrings of both modules state the generate branch and the origin reading.
- [ ] `tests/test_loop_prompts.py`, with the shipped graph `cli/templates/scripts/flows/task_architecture_review.graph.json` and the plugin directory `plugin/` read-only, and a `LoopRow` built in the test with `ReviewGenerator(agent="architecture-reviewer", step="arch-review", label="the architecture review", review_entry="A2g", tokens=(("story_path", "{state_dir}/story_plans/{branch}_story_plan.md"), ("arch_review_path", "{state_dir}/architecture_branch_reviews/{branch}_arch_review.md"), ("arch_review_findings_dir", "{state_dir}/architecture_branch_reviews/{branch}_arch_review/")))`: the prompt equals the A2.1 block with `origin/main`, the three paths and `finding_<N>.md` literal; an answered park raised by `task_architecture_review generate` whose question names `the architecture review` appends its notes block; one raised by `task_implementation implement` is not kept for this graph; the narration line; a `FAIL` naming another path is `Failed` with the exact text; a `FAIL` naming the rendered index with no file planted there is `Failed("agent", "architecture-reviewer FAIL named <state_dir>/architecture_branch_reviews/<branch>_arch_review.md but wrote no file")` with the test's own state dir and branch written out literally, and the same `FAIL` with the index planted is passed through as `Completed("FAIL")`; and a builder with no `plugin_dir` raises.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_prompts.py` passes, every row-`A` case unchanged.
- The test's expected prompt is written out literally in the test from the core's block, never read from the builder.

**Deviations from plan:**
- **Assumption:** the `<detail>` in `"<agent> FAIL names <detail>, not <index>"` is written repo-relative (the form compared against the index), not the raw absolute value the session emits; reversible by passing `detail` instead of `named` in `EntryLoopExecutor._generate`.
- **Assumption:** a builder's `ValueError` messages for a generator row open `LoopPromptBuilder: row <row> has a review generator but …`; the plan fixes their causes, not their wording.
