# Review — 02-flow-host-module-map.md
verdict: FAIL

Checked on 2026-11-29 against `ce21ba5a`. This fork uses the repository only, so check 2 (web claims) is replaced by a deeper code check.

**Counts re-measured.** The counts hold. `find devscene-flow-host/src/devscene_flow_host -type f` gives 47 files: 42 `.py` modules plus four `__init__.py` and `py.typed`. `cat … | wc -l` gives 6,543. There are 27 modules in `host/`, 11 in `records/` and 4 in `commands/`. The tests are 12,539 lines and GraphScene's source is 4,881. Every per-module line count in the section 2 tables matches `wc -l`. The derived figures also hold: section 6's "about 3,300" sums to 3,311, and 163 + 150 = 313 lines, which is 4.7%.

**Citations checked (31).** These hold:
- `run_control.py:46-51`, `:61-121`, `:73`, `:124-130`
- `session_process.py:1-46`, `:31-32`
- `node_sessions.py:1-55`, `_pair` at `:270-279`, `:23-27` (manifest)
- `refusals.py:1-21`, `:39`, `lock` at `:157-180` against `state_file.py:76-100`. The two are byte-identical apart from the timeout message.
- `revision_findings.py:15-16`
- `claude_executor.py:84-127` and the docstring's "which `Completed` cannot carry" (`:36-39`)
- `reviewers.py:22-36` and `rounds.py`, which exports only `enter_round` and `record_gate`
- `prompt_variants.py:29-41`, `store.py`, `paths.py`, `planning_executor.py`, `session_stream.py`, `round_gates.py:1-18`
- `graphscene/model/run_control.py:62-97`, `Launch` at `:78-91`, `graphscene/__init__.py` passages at `:61-90`, `model/hooks.py:1-17`
- `flow-walker.sh:244-249`; `harness-run-lib.sh:7020` and `:7130`, 7,996 lines, 196 `hr_*` functions
- `autonomous-watcher.sh:60-62`, `:189-212`, `:3956`; `run-analytics.sh:24-34`, `:64-78`
- `schemas/devscene.config.schema.json:373-376`; `task_plan_writing_instructions_core.md:81-83`; `user_review_fix_plan_writing_instructions_core.md:19`
- `code_review_instructions.md:46-52`
- `docs/paid-team-layer-research.md:157-158`, `:179`, `:185`, `:274`, `:306`
- the walker task prompt `:10`, `:11`, `:12`, `:13`, `:27`
- #425's quotes ("default for headless runs", "driver per flow", "Two host rules", "is DevScene's own, not an adapter", "moves into GraphScene first") and #494's two quotes
- every section 5 size and `hr_*` / config-mention count (`wc -l`, `grep -o 'hr_[a-z_]*' | sort -u | wc -l`)
- the `devscene--v0.7.1` membership of the section 5 files; `flow-host-provision.sh` is absent from that tag, as stated

The exceptions are listed below.

**Claim: planning already runs through `flow-walker.sh` → `devscene-flow-walker`.** It holds.
- `branch-start-plan-semi-autonomous.md:39` and `branch-start-plan-autonomous.md:65` read their forks.
- Both forks run `task_plan_writing_instructions_core.md` verbatim (`_semi_autonomous.md:3`, `_autonomous.md:3`). The core issues the three `flow-walker.sh` forms (`:81-83`).
- `flow-walker.sh:249` hands off to `hr_flow_host_exec … devscene-flow-walker` with no bash path. It exits 2 when the host is unprovisioned (`:244-247`).
- `branch-start-plan.md` names no walker.
- The only shipped graph is `flows/task_plan_writing.graph.json`.
- Across `cli/templates` and `cli/src`, the only callers of the flow host are `flow-walker.sh`, the watcher and the provisioning code.

**Claim: no link code lives in the flow host.** It holds.
- `grep -rniE 'retriev|analytic|statistic|ragscene|tracescene|search_docs|devscene-docs|run.summary' devscene-flow-host/src` returns nothing.
- The package's only non-stdlib import is `graphscene`, 21 times.
- The one cross-package contract is the `node-sessions.jsonl` file (`node_sessions.py:76`), which `run-analytics.sh` reads.

**Modules re-classified independently (12).** I read each module's source, not only its docstring.

| Module | My verdict | Agrees with the fork? |
|---|---|---|
| `session_process` | generic | yes |
| `run_control` | split | yes. `FileRunSignals` is generic once the file names are parameters; the kill switch and `planning_limits` are DevScene's |
| `node_sessions` | own | yes |
| `refusals` | split | yes |
| `revision_findings` | own | yes |
| `claude_executor` | split, protocols only | yes, but see Should Fix |
| `reviewers` | split | yes |
| `prompt_variants` | split, small | yes |
| `store` | own | yes |
| `paths` | own, borderline | yes |
| `planning_executor` | own, generic pattern | yes |
| `agent_flags` | split, small (`session_env`) | no. The fork says own; see Should Fix |

## Must Fix

- **The `doctor` citation is broken (section 3, first bullet: "`doctor` fails a host without `uv` and checks the provisioning (`cli/src/doctor/checks.ts:173-186`)").** Lines 170-188 of `checks.ts` are `import` statements. The `uv` check is `id: 'uv'` at `cli/src/doctor/checks.ts:1747-1790`; an absent `uv` is a `fail` at `:1749` and `:1761-1763`. The provisioning check is at `:5634-5636`. Change: cite `:1747-1790` and `:5634`.
- **The count of agents naming the docs tool is wrong (section 4, docs-retrieval row: "12 agent definitions name `mcp__devscene-docs__search_docs` in `tools:`").** `grep -l '^tools:.*mcp__devscene-docs__search_docs' plugin/agents/*.md | wc -l` gives 11. Change: "11".
- **Section 6, "Section 2 finds 36 of 42 modules fit that list exactly", misreads the task prompt and contradicts the next bullet.** The list at `feat_devscene_flow_host_walker_task_prompt.md:10` names config, run mode and ledger, `stateDir` paths, reviewer files and documents, and the `flow-walker.sh` wire. Several of the 36 "own" modules fit none of these: `claude_executor` (its Claude half), `session_stream`, `agent_flags`, `node_sessions`, `observations`, `commit_points`, `run_exits` and `planning_*`. The next bullet itself counts them as "grown past" `:10`, about 3,300 lines. Change: say that about 20 modules (roughly half the lines) fit `:10`'s list, and that the rest are the executor, driver and run-exit code `:11` foresaw. All of it is DevScene's own.

## Should Fix

- **A documented rule that bears directly on "`devscene-flow-host` grown into a bridge" is missing.** The rule:
  - `devscene-flow-host/README.md:7`: "Any other DevScene Python integration gets its own `devscene`-prefixed package rather than a place here."
  - The same rule in the package docstring (`devscene-flow-host/src/devscene_flow_host/__init__.py:5-7`).
  - The rule table: "any other harness-side Python integration | its own `devscene`-prefixed package outside `graphscene/` and `devscene-flow-host/`" (`.claude/context/conventions.md:51`).

  Under these rules a bridge cannot grow inside the flow host without a rule change. That backs the verdict's "new code … a separate paid part" with a Documented source, where it now rests on Inference. Change: add it to section 1 and section 3's "free basic host against a paid linking part", and cite it in the verdict.
- **"There is no bash fallback" is true only on `dev`. The released version has one.** `git show devscene--v0.7.1:cli/templates/scripts/flow-walker.sh | wc -l` gives 629. Its header reads "flow-walker.sh — the next step of a declared flow, read off its graph". It runs the same `flows/task_plan_writing.graph.json`, under Apache-2.0. So a free planning route over the same graph already exists in a release, and a fork could revive it if the host were closed. Change: add this to section 3, "What closing the bridge would break". It weakens "closed today: every … planning run fails" for forks, not for DevScene itself.
- **Docs retrieval is called "Thin" for its runtime wire only.** The cited RagScene research also lists packaging coupling:
  - fourteen coupling items, one hard: "#8, the TS backend inside the harness npm package";
  - an eval harness that "imports `cli/dist` in 15 modules" (`docs/rag-extraction-research/README.md` → `## 2. How retrieval works today, and where it cuts`, **Coupling**).

  That matters for "integrations made team-only", because retrieval's TypeScript backend ships inside DevScene's own package. Change: split the Depth cell into "runtime: thin (one MCP tool)" and "packaging: the TS backend sits in `cli/`, hard to cut (#8)".
- **#497's "the stores kept beside the walk" is answered one module at a time, not as a pattern.** Three modules repeat the same mechanism: a per-branch JSON file named `quote(branch, safe="")` under `<stateDir>/.flow_walker_state/`, written through a temporary file and `os.replace`. They are `store.py:25-29`, `refusals.py:1-21` and `revision_findings.py:1-21`, and one of them adds a copied `flock`. A generic "keyed side store with a lock" helper would absorb the lock copy (Open question 3) and the repeated atomic write. Change: evaluate the pattern once in the section 2 summary. Classify it generic or own with a reason, and fold Open question 3 into it.
- **`claude_executor` has two classes.** The section 2 table says "**Own**, protocols split". The Counts table and the verdict list it under Split, which is how 1 + 5 + 36 = 42 is reached. Change: label the table row **Split** (protocols generic, executor own), so the table matches the counts.
- **The `agent_flags` reason overstates #425.** The fork writes that #425 "calls this reusable across DevScene's flows, not outside them". #425 → "Two host rules every run-mode flow needs" says only "Both live in the flow host and can be reused; a new flow that skips them repeats bugs planning already met". "Not outside them" is not in the source. On the code, `session_env` drops the host's own `uv` launch variables (`VIRTUAL_ENV`, `PYTHONPATH`, the venv `bin` on `PATH`) before a subprocess session (`host/agent_flags.py:14-17`). Any uv-launched Python host that spawns CLI sessions needs that. Change: classify `agent_flags` as **Split (small)**, with `session_env` generic and the Claude flags own. Otherwise drop the "not outside them" gloss and label the classification an Inference. The counts become 6 split and 35 own.
- **The "useful without DevScene" quote is cited to the wrong line.** It is cited to `devscene-flow-host/README.md:5`, which is the `## What it is` heading. The sentence is on `:7`. Change: cite `:7`, or `→ ## What it is`.

## Nice to Have

- **"148 matching paths" (section 4) gives no pattern.** `git ls-tree -r --name-only devscene--v0.7.1 | grep -c retrieval` gives 129. Change: state the pattern used.
- **`reviewers.py`: GraphScene already looks rounds up internally.** It finds a round by its writer in `graphscene/src/graphscene/engine/transitions.py:186` (`review_loops(graph)`, `lp.writer == node.id`). That strengthens "split": the public lookup would expose what the engine already computes. Change: cite it.
- **`session_process.py` names more than one other module.** "Its only names outside the standard library are a docstring cross-reference to `claude_executor.py`" undercounts. The docstring also names `ClaudeExecutor`'s `SessionUsage.stream` and `host/node_sessions.py` (`:34-36`). The conclusion is unaffected. Change: "only docstring cross-references".
- **The Fork verdict runs to about 12 sentences plus a list, against the brief's 3–8.** Change: drop the restated counts and the sentence about the Apache-2.0 grant, which is covered in section 3.
- **The showcase goal is not mentioned.** One line would do: the flow host, graph and walker are the most visible free demonstration of GraphScene in use, and closing them removes GraphScene's only real adopter from public view. Fork 05 needs this. Mark it as an Inference.
- **Length.** `wc -w` gives 4,157 words, slightly over the 2,000–4,000 target.
