# Scene integration layer research — the flow host's module map

**Who reads this:** the maintainer deciding where the free / paid line sits (#497), the fork 05 writer, and the planner of #425's extraction milestone. **It owns:** which of `devscene-flow-host`'s modules are generic and which are DevScene's own; what DevScene's free flows need from the flow host today; what wiring a bridge would link, and how deep it goes now; which other parts of `cli/` and `plugin/` could stand alone as packages. **It does not own:** GraphScene against other libraries (fork 01), open-core precedents (fork 03), licence mechanics (fork 04), or the choice of a line (fork 05).

## How this was researched

- **Date and route.** 2026-11-29, this repository only, no web. Working copy on branch `chore_scene_integration_layer_research`, cut from `dev` at `39db386a`. Every module docstring under `devscene-flow-host/src/devscene_flow_host/` was read, with its imports. So were the callers in `cli/templates/scripts/`, `plugin/instructions/` and `plugin/commands/`, the GraphScene protocols it implements (`graphscene/src/graphscene/model/run_control.py`, `adapters/state_file.py`, `model/hooks.py`), issues #425, #494 and #497, and the task prompt `harness-runs/task_prompts/feat_devscene_flow_host_walker_task_prompt.md`.
- **Sizes** are `wc -l` over the files named, comments included. Coupling counts are `grep` counts, a rough measure.
- **Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`. **Documented**: a file in this repository says it, cited `path:line` or `path → heading`. **Inference**: my own conclusion, labelled. **Unverified**: none used. No web source was checked, so there is no outside evidence on adoption.

## 1. The rule that decides "generic"

- **Documented.** "Anything useful without DevScene goes in GraphScene (`graphscene/`), not here" (`devscene-flow-host/README.md:7`; `devscene-flow-host/src/devscene_flow_host/__init__.py:1-7`). #425 → **Extraction**: "Anything in it that turns out to be useful without DevScene moves into GraphScene first."
- **Documented.** GraphScene imports only the standard library, itself and its declared dependencies. It never names a `devscene` module or `devscene.config.json` (`.claude/context/graphscene.md` → `## What it may depend on`). It ships no provider's executor: `ClaudeExecutor` "is DevScene's own, not an adapter an adopter installs" (#425 → **Adopter integration**).
- **Documented.** GraphScene already declares the protocols the flow host fills: `Executor`, `StateStore` with `FileStateStore`, `RunSignals`, `DispatchCounter`, `LaunchSink` and `HookHost` (`graphscene/src/graphscene/__init__.py:1-17`; `graphscene/src/graphscene/model/run_control.py:62-97`).
- **Documented.** A bridge has no place in the flow host under today's rules: "Any other DevScene Python integration gets its own `devscene`-prefixed package rather than a place here" (`devscene-flow-host/README.md:7`; `__init__.py:5-7`). The rule table says the same: "any other harness-side Python integration | its own `devscene`-prefixed package outside `graphscene/` and `devscene-flow-host/`" (`.claude/context/conventions.md:51`). Growing the flow host into a bridge would need a rule change first.
- **The test applied below (Inference).** A module is **generic** when it names no DevScene record, path, plugin contract or Claude Code flag, and an adopter writing its own host would otherwise have to write the same code. It is **split** when a generic mechanism sits inside DevScene-specific parameters. Otherwise it is **own**.

## 2. Every module, classified

Package size: 6,543 source lines in 47 files (42 modules plus five `__init__.py`/`py.typed`), and 12,539 test lines. GraphScene's source is 4,881 lines.

### `host/`: 27 modules

| Module | Lines | Class | Reason and evidence |
|---|---|---|---|
| `session_process.py` | 163 | **Generic** | Runs an argv in its own process group, reads stdout in chunks, drains stderr, kills the group on a stall or any exit path. It imports only the standard library (`:39-46`); its only DevScene names are docstring cross-references to `claude_executor.py`, `SessionUsage.stream` and `node_sessions.py` (`host/session_process.py:34-36`). POSIX only, like `FileStateStore` (`:31-32`). Any subprocess-backed executor needs this. |
| `run_control.py` | 131 | **Split** | `FileRunSignals` (file presence, re-read every call) and `FileDispatchCounter` (one decimal line, atomic replace) are generic mechanisms behind GraphScene's protocols (`host/run_control.py:61-121`). The file names `STOP`, `PAUSE`, `.dispatch_counter` under `stateDir`, the kill switch read through `devscene.config.json` (`:46-49`, `:73`), `planning_limits`, `MAX_CONCURRENT_DISPATCHES = 5` (`:51`, `:124-130`) and `PD_BACKOFF_SECS` are DevScene's. |
| `node_sessions.py` | 365 | **Own**, with a GraphScene gap | Writes DevScene's log layout (`${log%.log}.planning/<seq>-<node>.stream.jsonl`, `node-sessions.jsonl`, the formatter pipe) and DevScene's observation categories (`host/node_sessions.py:1-55`). The launch/usage pairing (`_pair`, `:270-279`) exists only because GraphScene's `Launch` row carries no executor record (`graphscene/src/graphscene/model/run_control.py:78-91`) and `Completed` cannot carry the return document (`host/claude_executor.py` docstring, *"which `Completed` cannot carry"*). Its fallback rule is fitted to `PlanningExecutor`'s rewrite (`node_sessions.py:36-40`). **Inference:** the generic fix is a field on GraphScene's `Launch` or `NodeResult` carrying the executor's report, which removes the pairing. |
| `refusals.py` | 263 | **Split** | The record is DevScene's reviewer-file refusal rule: `ROUND_FILE_ATTEMPTS = 3`, `round.refused.<gate>` keys (`host/refusals.py:1-21`, `:39`). Its `lock()` (`:157-180`) is a near line-for-line copy of `FileStateStore.lock` (`graphscene/src/graphscene/adapters/state_file.py:76-100`). Only the timeout message differs. The lock is generic. |
| `revision_findings.py` | 115 | **Own** | Plays bash's `revision_findings` state key (`host/revision_findings.py:1-21`). It takes no lock of its own (`:15-16`). Its atomic JSON write is a few generic lines. |
| `printed_reads.py` | 231 | **Own** | Plays bash's saved `out=` lines: review indices, `FAIL` counts, index evidence (`host/printed_reads.py:1-19`). |
| `store.py` | 35 | **Own** | Fixes the path `<stateDir>/.flow_walker_state/<quoted branch>.json` over GraphScene's `FileStateStore` (`host/store.py:1-21`). The per-key quoting is generic but is one line. |
| `walking.py` | 28 | **Own** | Composes `Walker` from this host's store and predicate host (`host/walking.py:1-17`). |
| `predicates.py` | 67 | **Own** | Answers `phase_<p>_off` and `run_mode_skips_<id>` from config and ledger (`host/predicates.py:1-22`). |
| `paths.py` | 25 | **Own** (borderline) | Renders `{state_dir}`, `{branch}`, `{round}` in a graph's path templates (`host/paths.py:1-12`). GraphScene keeps `findings_folder` and `prompt_source` as opaque strings (`graphscene/src/graphscene/model/flow_graph.py:118-120`), so the placeholders are the host's convention. **Inference:** if GraphScene ever declares template placeholders in its format, this moves. |
| `reviewers.py` | 44 | **Split** | `round_of_gate` and `round_of_writer` are pure queries over `FlowGraph`: the first round that lists a node (`host/reviewers.py:1-9`, `:22-35`). GraphScene has no such public lookup (`graphscene/src/graphscene/engine/rounds.py` exports `enter_round` and `record_gate` only), though its engine already finds a round by its writer internally (`graphscene/src/graphscene/engine/transitions.py:186`). `review_iteration` reads `review_<n>.md` files, which is DevScene's naming (`:36`). |
| `prompt_variants.py` | 47 | **Split** (small) | `declared_variant` and `dispatch_variant` check a dispatch's variant against the node's declared `prompts`, using GraphScene types only (`host/prompt_variants.py:1-23`, `:29-41`). `findings_files` encodes bash's precedence rule (`:31-33`). |
| `resume.py` | 106 | **Own** | Builds GraphScene's `RoundResume` from DevScene's round files and `git` evidence (`host/resume.py:1-18`). The generic entry it uses is already GraphScene's (#450, cited in the task prompt `:13`). |
| `round_gates.py` | 278 | **Own** | DevScene's four reviewer-file rules. The held-gate order is stated as "the host's, and GraphScene is not changed for it" (`host/round_gates.py:1-18`). |
| `re_entry.py` | 85 | **Own** | `flow-walker.sh`'s `start` / `current` semantics (`host/re_entry.py:1-20`). |
| `session_stream.py` | 217 | **Own** | Judges a `claude -p --output-format stream-json` transcript by the retired `PNL_REAP_JQ` clauses (`host/session_stream.py:1-31`). It is tied to one provider's stream format. |
| `claude_executor.py` | 292 | **Split** (protocols generic, executor own) | `ClaudeExecutor` is DevScene's by decision (#425). The protocols it declares — `StreamSink` / `LiveStream` for live stdout, `UsageSink` (`host/claude_executor.py:109-127`) — are provider-neutral in shape. `SessionUsage`'s fields are Claude's (`total_cost_usd`, cache tokens, `permission_denials`, `:84-106`). **Inference:** the live-stream protocol is the generic piece. |
| `agent_flags.py` | 95 | **Split** (small) | `session_args` and `agent_args` are Claude Code flags (`--add-dir`, `--strict-mcp-config`, `--disallowedTools mcp__*`), DevScene's own (`host/agent_flags.py:5-14`). `session_env` strips the host's own `uv` launch variables and venv `bin` from a spawned session's environment (`:14-17`). **Inference:** any uv-launched Python host that spawns CLI sessions needs that. #425 → "Two host rules every run-mode flow needs" says only that both rules "can be reused". |
| `agent_prompts.py` | 166 | **Own** | Cuts prompts from plugin documents' `promptSource` headings and fills `pnl_prompt`'s tokens (`host/agent_prompts.py:1-20`). |
| `commit_points.py` | 149 | **Own** | Calls `<scriptsDir>/commit-on-branch.sh --artifact …` and flips ledger marks (`host/commit_points.py:1-20`). |
| `observations.py` | 281 | **Own** | Writes `improvement_observations/<branch>.md` in DevScene's categories and commits it (`host/observations.py:1-20`). |
| `planning_entry.py` | 273 | **Own** | Picks the entry from ledger `P1`–`P3`, answered pairs and drafts (`host/planning_entry.py:1-20`). |
| `planning_executor.py` | 90 | **Own** | Wraps an executor with DevScene's findings-file rules for run mode (`host/planning_executor.py:1-20`). **Inference:** the wrapping pattern (an executor that turns a malformed `Completed` into `Failed("infra")` before GraphScene records it) is generic, but the rule it applies is DevScene's. |
| `planning_hooks.py` | 143 | **Own** | Overrides 3–6 of the autonomous planning fork as a `HookHost` (`host/planning_hooks.py:1-18`). |
| `planning_run.py` | 304 | **Own** | Composes one planning drive (`host/planning_run.py:1-20`). |
| `run_exits.py` | 553 | **Own** | Acts on each `RunExit` as the retired `pd_*` functions did: narration, partial commits, parks, pauses (`host/run_exits.py:1-18`). |
| `run_records.py` | 89 | **Own** | Writes DevScene's park and pause files (`host/run_records.py:1-17`). |

### `records/`: 11 modules, all own

Every reader states the bash function it reads as, and reads a DevScene record (`.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth`).

| Module | Lines | What it reads |
|---|---|---|
| `config.py` | 98 | `devscene.config.json`: `stateDir`, `scriptsDir`, `phases` (`records/config.py:1-10`) |
| `ledger.py` | 195 | the flow-progress ledger's run mode and `P1`–`P3` marks (`records/ledger.py:1-10`) |
| `round_files.py` | 123 | reviewer files' verdicts and `review_<n>.md` indices (`records/round_files.py:1-10`) |
| `round_evidence.py` | 129 | a round's files and `git` commit evidence (`records/round_evidence.py:1-10`) |
| `index_evidence.py` | 68 | the story index's `## Rejected findings` and `## Scope register` |
| `clarifications.py` | 123 | `<stateDir>/clarifications/<branch>/` pairs |
| `core_limits.py` | 53 | the planning core's `MAX_TOTAL_DISPATCHES` |
| `plugin_contracts.py` | 117 | `.claude-plugin/plugin.json` and agent `tools:` / return schemas |
| `prompt_blocks.py` | 110 | fenced blocks under a plugin document heading |
| `mcp_servers.py` | 43 | the worktree's `.mcp.json` (Claude Code's file) |
| `errors.py` | 11 | `RecordError`, this layer's one failure |

### `commands/`: 4 modules, all own

| Module | Lines | Reason |
|---|---|---|
| `flow_walker.py` | 183 | `flow-walker.sh`'s four verbs and exit codes (`commands/flow_walker.py:1-10`) |
| `arguments.py` | 106 | `flow-walker.sh`'s argument grammar and refusal texts (`commands/arguments.py:1-8`) |
| `render.py` | 219 | `flow-walker.sh`'s `OUTPUT` grammar (`commands/render.py:1-10`) |
| `planning_driver.py` | 289 | the watcher's argv and `consumed:` / `stopped:` contract (`commands/planning_driver.py:1-10`) |

GraphScene already has its own generic command line (`check`, `start`, `next`, `current`; #425 → **Adopter integration**, shipped by #460). The flow host's commands are compatibility layers over DevScene's wire format.

### Counts

| Class | Modules | Lines |
|---|---|---|
| Generic | 1 (`session_process.py`) | 163 |
| Split | 6 (`run_control`, `refusals`, `reviewers`, `prompt_variants`, `agent_flags`' `session_env`, the protocols in `claude_executor`) | about 150 of the generic part (Inference, estimated from the line ranges cited) |
| Own | 35 (the rest of `host/`, all `records/` and `commands/`) | the rest |

**The stores beside the walk, as one pattern.** Three modules repeat one mechanism: a per-branch JSON file named `quote(branch, safe="")` under `<stateDir>/.flow_walker_state/`, written through a temporary file and `os.replace` (`host/store.py:25-29`, `host/refusals.py:1-21`, `host/revision_findings.py:1-21`; `printed_reads.py` the same). `refusals.py` adds a copied `flock`. **Inference:** the mechanism is generic: a keyed side store with a lock, beside GraphScene's `FileStateStore`, would absorb the lock copy and the repeated atomic write. What each store holds stays DevScene's.

So of 6,543 lines, about 300 (5%) would move to GraphScene under #425's rule (Inference). #497's candidate list stands as follows (the stores pattern above answers its "stores kept beside the walk"):
- `session_process.py`: confirmed generic.
- `run_control.py`'s file signals and counter: confirmed as a mechanism. The file names and limits stay DevScene's.
- `node_sessions.py`'s pairing: refuted as a thing to move. The generic need is a GraphScene field that would make the pairing unnecessary.
- `refusals.py`: the lock is generic and duplicated. The store is DevScene's.
- `revision_findings.py`: refuted. It is DevScene's bash key, with no lock of its own.

#497's "DevScene's own" list (round files, Claude stream reading, ledger, plugin contracts) is confirmed by `records/round_files.py`, `host/session_stream.py`, `records/ledger.py` and `records/plugin_contracts.py`.

## 3. What DevScene's free flows depend on today

**The two console scripts and their callers (Documented).**

| Entry point | Launched by | Path through | Which flows |
|---|---|---|---|
| `devscene-flow-walker` | `flow-walker.sh` (`cli/templates/scripts/flow-walker.sh:244-249`) via `hr_flow_host_exec` (`cli/templates/scripts/lib/harness-run-lib.sh:7130`) | the orchestrator session runs `flow-walker.sh start/next/current` (`plugin/instructions/task_plan_writing_instructions_core.md:81-83`) | task planning in semi-autonomous and autonomous modes (`plugin/commands/branch-start-plan-semi-autonomous.md`, `plugin/commands/branch-start-plan-autonomous.md`). The user-review fix plan does not walk a graph: its core names `flow-walker.sh` only in a binding row (`plugin/instructions/user_review_fix_plan_writing_instructions_core.md:19`) and counts its own rounds (`:152`) |
| `devscene-planning-driver` | the watcher (`cli/templates/scripts/autonomous-watcher.sh:189-212`, `:3956`) | `hr_flow_host_exec` with `HR_FLOW_HOST_DRIVER` (`harness-run-lib.sh:7020`) | script-driven task planning, opt-in with `scriptDrivenPlanning`, default `false` (`schemas/devscene.config.schema.json:373-376`) |

- **Documented.** On `dev` there is no bash fallback. `flow-walker.sh` exits `2` on an unprovisioned checkout (`.claude/context/conventions.md` → `## The layers`, the `devscene-flow-host/` bullet). `doctor` fails a host without `uv` (`cli/src/doctor/checks.ts:1747-1790`) and checks the provisioning (`:5634`).
- **Documented.** The released version has one. `devscene--v0.7.1`'s `flow-walker.sh` is a 629-line bash walker ("the next step of a declared flow, read off its graph", `git show devscene--v0.7.1:cli/templates/scripts/flow-walker.sh`), under Apache-2.0. It walks that release's `task_plan_writing.graph.json` at `formatVersion` 1; `dev`'s graph is format 5, so it is not the same graph.
- **Documented.** The supervised `/devscene:branch-start-plan` does not read the planning core and does not call `flow-walker.sh` (`plugin/commands/branch-start-plan.md`; grep finds no `flow-walker` there).
- **Documented.** The unit loop, the end-of-branch review, QA and Run gates are not on graphs yet. Only `task_plan_writing.graph.json` exists in `cli/templates/scripts/flows/`. #425 moves them next, "each on GraphScene with the shared executor and patterns", with "a driver per flow in the flow host", and the graph driver becomes "the default for headless runs" (#425 → **The harness's other flows as graphs**, **Script-driven autonomous flow**).

**What closing the bridge would break (Inference, from the table above).**
- Closed today: every semi-autonomous and autonomous planning run of DevScene fails at its first `flow-walker.sh start`, opt-in script-driven planning or not. A fork could fall back to 0.7.1's bash walker and format-1 graph, at the cost of the format 2–5 work since. Only supervised planning and the flows not yet on graphs (user-review fix plan, unit loop, review, QA, Run gates) keep working.
- Closed after #425: once the graph driver is the headless default, every watcher and remote run depends on the flow host.
- There is nothing to "link" in the flow host today. Section 4 shows it holds no retrieval, analytics or statistics code. Closing it closes DevScene's run engine, not an integration.

**A free basic host against a paid linking part (Inference, except where marked).**
- **Documented.** The current rules already send any other DevScene Python integration to its own `devscene`-prefixed package (`devscene-flow-host/README.md:7`; `.claude/context/conventions.md:51`), so a linking part would be a separate package under the present layout.
- The free basic host would be the whole current package: records, predicates, the walk store, the reviewer-file rules, `ClaudeExecutor`, `NodeSessions`, the planning driver and both commands. Every module in section 2 is on the path of a free flow.
- A paid part would be **new code** that does not exist yet. It would subscribe to seams the free host exposes and not import the other way, keeping the one-way rule (`docs/paid-team-layer-research.md:274`, **One-way dependency.**). The seams it could use already exist or are small:
  - `UsageSink`, `StreamSink` and `LaunchSink` (`host/claude_executor.py:109-127`; `graphscene/src/graphscene/model/run_control.py:93-97`). Today `NodeSessions` fills all three in one class (`host/node_sessions.py:1-4`), so a second subscriber needs a fan-out sink.
  - GraphScene's `HookHost` calls (`graphscene/src/graphscene/model/hooks.py:1-17`).
  - The files the host writes: `node-sessions.jsonl`, streams, `.flow_walker_state/`.
- **Documented.** The existing flow-host code is Apache-2.0 on `dev` and in no tag. `devscene--v0.7.1`'s tree has no `graphscene/` or `devscene-flow-host/` (`git ls-tree devscene--v0.7.1`), and the package dates from #457's rename and its predecessors. Any closed part would be a new package or new files under a new licence, with the current code free to fork (#497 → **The constraints**).

## 4. What a bridge would link, and how deep each link is today

| Package | Exists as | Wiring into DevScene today | Wiring into the flow host today | Depth |
|---|---|---|---|---|
| Docs retrieval (`cli/src/retrieval/`, 2,064 TS lines; `docs-retrieval-service/`, 2,669 Python lines) | shipped in 0.7.x (`git ls-tree devscene--v0.7.1`: 129 paths matching `retrieval`) | an MCP server `devscene-docs` with one tool, `search_docs` (`.claude/context/conventions.md` → `## The layers`). 11 agent definitions name `mcp__devscene-docs__search_docs` in `tools:`. The config key `docs.retrieval` gates it (`plugin/agents/task-plan-writer.md:22`) | none by name. `agent_flags.agent_args` passes each agent the `.mcp.json` servers its `tools:` line names (`host/agent_flags.py:11-14`; `records/mcp_servers.py`). That is generic MCP plumbing | **Runtime: thin.** One tool on one wire: "Retrieval is pulled by agents, with no hooks" (`docs/rag-extraction-research/README.md` → `## 1. The answer in brief`). **Packaging: deep.** The TS backend ships inside DevScene's npm package, the one hard coupling item (#8) of fourteen, and the eval harness imports `cli/dist` in 15 modules (same file → `## 2.`, **Coupling**) |
| RagScene | research only (`docs/rag-extraction-research/`), not extracted | would be the same stdio MCP wire with a configurable server name (`docs/rag-extraction-research/README.md` → `## 2.`, **After the cut**) | none | **Thin** by design. "Tuned to DevScene's corpus" (#497 option 3) has no code. It would be index configuration over DevScene's `docs/` and `.claude/context/` (Inference) |
| Run analytics (`run-analytics.sh` 656 lines plus two jq files of 1,669 lines) | shipped in 0.7.x | the watcher calls `record_run_analytics` after every session and commits `run_analytics/<branch>/` (`cli/templates/scripts/autonomous-watcher.sh:60-62`) | **one file contract.** The script reads the planning driver's `node-sessions.jsonl` manifest to tell node sessions from engine sessions (`cli/templates/scripts/run-analytics.sh:64-78`). `NodeSessions` writes it (`host/node_sessions.py:23-27`) | **Thin.** A JSONL file, read by a script. Nothing is imported either way |
| Branch statistics | shipped in 0.7.x as an agent, `statistics-plan-writer` (167 lines) | dispatched at Phase D by the orchestrator (`plugin/instructions/code_review_instructions.md:46-52`) | none (`grep statistic devscene-flow-host/src` finds nothing) | **None** in the flow host. It enters when Phase D moves onto a graph (#425) |
| Run summary (#494) | an open issue | "a file per branch in the run-artifact tree", with entries appended by agents. "A new dispatched agent also means a node in the graphs the flow host walks" (#494 → **Decided**, **Leads**) | none yet | **To be built.** It would be a node and a record, the same shape as the flow host's other records |
| TraceScene | a name only. "Free locally" (`docs/paid-team-layer-research.md:185`) | none | GraphScene records passages (`Passage`, `RoundPassage`, `LedgerPassage`, `SkipPassage`; `graphscene/src/graphscene/__init__.py:61-90`) "but emit no events" (`docs/paid-team-layer-research.md:157-158`). Lead 5 asks for an event callback and a Windows-compatible store (`:306`) | **None.** The nearest seams are `LaunchSink`, `HookHost` and the passages carried on each `Step` |

**Inference.** Every link that exists today is a file or a process wire: MCP stdio, a JSONL manifest, Markdown and JSON under `<stateDir>`. None of them is code inside the flow host. A "bridge" that is closed would therefore be one of:
- (a) code that reads these files across branches or repositories. The 2026-11-24 document already places "combined analytics" there, in the team layer (`docs/paid-team-layer-research.md` → `### The free / paid line`).
- (b) new event wiring, such as a TraceScene sink on `LaunchSink` / hooks, or a run-summary writer.
- (c) configuration of RagScene for DevScene's corpus.

Because the wires are open formats, an adopter or a fork could write (a) and (c) without the bridge (Inference).

## 5. Other parts that could stand alone as packages

Sizes are `wc -l`. "Coupling" counts the shared-library functions each script calls (`grep -o 'hr_[a-z_]*' | sort -u`) and its mentions of `devscene.config.json`. `harness-run-lib.sh` itself is 7,996 lines with 196 `hr_*` functions. Everything in this table except `flow-host-provision.sh` is in `devscene--v0.7.1` (`git ls-tree`), so it is already released under Apache-2.0.

| Candidate | Files and size | Coupling | Who outside DevScene would use it (**Inference**, no adoption evidence searched) |
|---|---|---|---|
| Guard hooks | `plugin/hooks/*.sh`, about 3,580 lines, plus `plugin/hooks/lib/harness-config-lib.sh` (2,031) | each guard sources `harness-config-lib.sh` (`plugin/hooks/git-commit-branch-guard.sh:117`), which loads `devscene.config.json` for protected branches and safe prefixes (`.claude/context/conventions.md` → `### Where a new responsibility goes`, last bullet) | **Plausible.** Any Claude Code user running unattended sessions wants branch, rewrite and trust-file guards. Claude Code specific (`PreToolUse`). The config read would need its own small file |
| Sandbox and permission profile | `cli/src/generators/permissionProfile.ts` (1,885), `sandboxProfile.ts` (249), `writeProtection.ts` (550), `cli/src/doctor/sandboxPrerequisites.ts` (321) | generators inside `init`, writing through `cli/src/core/writer.ts`; mirrors held by the watcher (`cli/src/generators/sandboxProfile.ts:18-28`) | **Plausible** as a profile generator for Claude Code's own sandbox. The 2026-11-24 document ruled paid sandboxing out, because Claude Code's runtime is free (`docs/paid-team-layer-research.md:179`) |
| Gate runner | `run-test-suite.sh` (594), `launch-sandboxed-gates.sh` (509) | 8 and 22 `hr_*` functions; 5 config mentions each | **Weak to moderate.** A detached, labelled, verdict-caching test runner for agent sessions. It is fitted to DevScene's lanes under `<stateDir>/test_run_logs/` |
| Prompt-injection screen | `prompt-injection-screen.sh` (1,278), `plugin/agents/prompt-injection-reviewer.md` (71), `plugin/instructions/prompt_injection_screen.md` (138), `evals/prompt-injection-reviewer/` fixtures | **Low.** One `hr_*` call, `hr_state_dir` (`cli/templates/scripts/prompt-injection-screen.sh:276`). The `prescan` verb is a self-contained byte-class scanner (`:21-40`) | **Plausible.** It is the most separable piece found. The deterministic `prescan` works on any untrusted file. The script calls itself "a tripwire, not a boundary" (`:7-10`) |
| Remote-run layer | `remote-run.sh` (8,272), `cli/src/remote/githubActions.ts` (339), `cli/src/generators/githubWorkflows.ts` (248), four workflow templates | **High.** 47 `hr_*` functions, 22 config mentions; it drives DevScene's labels, rounds and resume | **Weak** as a separate package. It is DevScene's run protocol carried over GitHub Actions |
| Commit and push wrappers, worktrees | `commit-on-branch.sh` (1,181) with `lib/unit-commit-lib.sh` (597), `push-branch.sh` (717), `create-worktree.sh` (583) | **High.** 17, 18 and 22 `hr_*` functions, 14, 12 and 6 config mentions. They build DevScene's fixed commit subjects (`.claude/context/conventions.md` → `## The layers`, "the commit wrapper builds its own subjects") | **Weak.** The idea (agents commit only through a wrapper) is reusable. The code is DevScene's subjects and artifacts |
| Run analytics | 2,325 lines (section 4) | 8 `hr_*` functions. It reads Claude Code's `stream-json` and sub-agent transcripts (`run-analytics.sh:24-34`) | **Plausible** as a cost and timing report over any headless Claude Code stream. Its node split is DevScene's manifest |
| The watcher | `autonomous-watcher.sh` (6,959) | **Highest.** 91 `hr_*` functions | **None** apart from DevScene. It is DevScene's outer loop |

**Inference.** `harness-run-lib.sh` is the shared spine. Lifting any script with more than a handful of `hr_*` calls means lifting part of that library with it. The lightest pieces are the prompt-injection prescan and the guard hooks behind a small config reader, both for Claude Code users.

**How a line would apply to features not yet built (Inference).** Every feature #425 lists for later — the unit-loop, review, QA and Run-gates drivers, the user-review hooks, the run summary (#494) — lands in the flow host as more of its "own" modules, because each reads DevScene records. Each driver also becomes the free path for its flow. A rule that puts "the flow host" on the paid side therefore puts DevScene's future run engine there. A rule that puts "code reading many branches or repositories" on the paid side touches none of these.

## 6. The walker task prompt, re-checked

`harness-runs/task_prompts/feat_devscene_flow_host_walker_task_prompt.md`:
- **Still holds, for part of the package.** The flow host "holds only DevScene's meanings": config, run mode and ledger, `stateDir` paths, reviewer files and documents, the `flow-walker.sh` wire (`:10`). 26 of 42 modules fit that list: all of `records/`, twelve walk, round and store modules of `host/`, and the three `flow-walker.sh` commands, about 2,900 lines (44%).
- **Grown past it, as foretold** (`:11`: the `claude` executor #421, hooks and prompt sources #423, the driver #424). The other 16 modules, about 3,600 lines with `planning_driver.py`, are that code. All of it is DevScene's own or split.
- **Partly changed.** `:10` compares the split to LangGraph's generic stores and patterns. The executor code is where the package's only generic code came from: `session_process.py`, the run-control file mechanisms, `session_env`, and the side-store lock. It belongs to GraphScene's adopter-integration milestone (#425).
- **Settled.** The "committed-ledger state store" lead (`:27`) ended with `FileStateStore` plus resume from round files (`host/store.py`, `host/resume.py`). #425's SQLite / Postgres store lead is GraphScene's.
- **Holds.** "Adopters never import it" (`:12`; `devscene-flow-host/README.md:9`).

## Open questions

1. Should GraphScene's `Launch` or `NodeResult` carry an executor-supplied record, so that `node_sessions.py`'s pairing goes away? This is a GraphScene API decision for #425's adopter-integration milestone, and a TraceScene sink would need it too.
2. Is a POSIX-only process runner (`session_process.py`) acceptable in GraphScene, while lead 5 asks for a Windows-compatible store? The maintainer must say whether the generic modules must run on Windows before they move.
3. Should the keyed side store with its lock (section 2, the stores pattern) become a public GraphScene helper, or should the flow host keep its copies? This is a small API choice.
4. If a paid part subscribes to the host's sinks, `NodeSessions` must fan out to several sinks. Does that change belong in the free host now, whatever the decision?
5. A hands-on count. Section 2's line estimates for the split modules are read from line ranges, not measured after a trial extraction. A spike moving `session_process.py` and the two file mechanisms into GraphScene would confirm the size, and that the flow host's suite still passes.

## Fork verdict

The flow host is almost entirely DevScene's own: of 42 modules, 1 is generic, 6 split a small generic mechanism out of DevScene parameters, and 35 are own. About 300 lines (5%) should move to GraphScene under #425's rule; #497's candidates hold except the usage pairing (fix GraphScene's `Launch` instead) and `revision_findings.py`. The flow host contains no integration code and is the run engine every semi-autonomous and autonomous planning run already needs, so closing it would close DevScene's free path, not a bridge. Its own rules already send any other integration to a separate `devscene`-prefixed package (`devscene-flow-host/README.md:7`). Every existing link to the other packages is an open wire outside it: MCP for retrieval, a JSONL manifest for run analytics, none for statistics or TraceScene. A paid part could only be new code reading those wires across branches or repositories, or subscribing to the host's sinks. **Inference:** the flow host and its graph are also GraphScene's only real adopter in public view, so closing them would remove the showcase of GraphScene in use. I am confident in the classification and dependency map; less in the split-module line counts (Open question 5); and I have no evidence on outside demand for any stand-alone package.

## Review response

Each finding was checked against the working copy before applying.

| Finding | Response |
|---|---|
| Must Fix: `doctor` citation | Applied: `checks.ts:1747-1790` (`uv`) and `:5634` (provisioning), both checked. |
| Must Fix: 11 vs 12 agents | Applied: `grep -l '^tools:.*mcp__devscene-docs__search_docs'` gives 11. |
| Must Fix: "36 of 42 fit `:10`" | Applied, with my own count: 26 modules (about 2,900 lines) fit `:10`'s list, not "about 20"; the other 16 are what `:11` foresaw. |
| Should Fix: separate `devscene`-prefixed package rule | Applied in sections 1 and 3 and the verdict (`README.md:7`, `__init__.py:5-7`, `conventions.md:51`, all checked). |
| Should Fix: 0.7.1 bash walker | Applied in part. The 629-line bash walker is confirmed, but the reviewer's "same graph" is not: 0.7.1's graph is `formatVersion` 1 and `dev`'s is 5. Section 3 says so. |
| Should Fix: retrieval depth | Applied: runtime thin, packaging deep (#8, `cli/dist` in 15 modules). |
| Should Fix: stores as a pattern | Applied in the section 2 summary; Open question 3 folded into it. |
| Should Fix: `claude_executor` class | Applied: row now **Split**. |
| Should Fix: `agent_flags` | Applied: **Split (small)**, `session_env` generic (Inference), the "not outside them" gloss dropped. Counts now 1 / 6 / 35. |
| Should Fix: README line | Applied: `:7`. |
| Nice: 148 paths | Applied: 129 paths matching `retrieval`. (The 148 used `retrieval|run-analytics|statistics-plan-writer`.) |
| Nice: `transitions.py:186` | Applied in the `reviewers.py` row. |
| Nice: `session_process` cross-references | Applied. |
| Nice: verdict length | Applied: shortened. |
| Nice: showcase | Applied as one Inference sentence in the verdict. |
| Nice: length | Partly: section 6, the method bullet and section 5's retrieval row were cut, but the added findings leave the body at about 4,300 words by `wc -w`, tables and paths included. |
