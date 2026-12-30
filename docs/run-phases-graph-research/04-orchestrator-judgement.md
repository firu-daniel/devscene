# Run phases on graphs research — What replaces the orchestrator's judgement

**Who reads this:** the maintainer settling #504 → `## Decide first` → **What replaces the orchestrator's judgement**, and the planning sessions of the per-phase issues that copy the answer. **It owns:** the check of the issue's claim that only two orchestrator duties need judgement; the fixed `### Run mode` format; the agents' optional observations return field; what of the orchestrator's instruction reading goes away. **It does not own:** how phase graphs are sequenced (fork 01), how a function node is declared (fork 02), where commits go (fork 03), run-time-sized sets (fork 05).

## How this was researched

Read on 2026-12-01 from branch `chore_run_phases_graph_research` at `11cb8c03`. Route: issues #504 and #425 (`gh issue view … --comments`); every instruction document a headless task, user-review or docs orchestrator is pointed at from the two engine commands and `plugin/instructions/docs_orchestration_instructions_autonomous.md`; the return schemas under `plugin/schemas/` and their test; the flow host's `records/ledger.py`, `host/observations.py`, `host/node_sessions.py`, `host/run_exits.py`, `host/agent_prompts.py`, `host/claude_executor.py`, `host/predicates.py`; the run records under `harness-runs/dispatch_additions/` and `harness-runs/task_prompts/`. On revision, forks 01–03 in this folder were read for the commit and node-boundary design. Nothing was run. No web search: the question is internal, and prior art belongs to forks 02 and 06.

Three kinds of statement: **Documented** (a `path:line` of this branch states it), **Inference** (my conclusion), **Unverified** (no source checked states it). Searches that found nothing: no sample task prompt exists anywhere in the repository (`grep -rli 'sample_task_prompt'`); no code under `devscene-flow-host/src/` reads `corpus_staleness` or `Unsolicited dispatch guidance`.

"Run mode" below always means the task prompt's `### Run mode` section, never GraphScene's execution mode of the same name (`graphscene/src/graphscene/engine/run_loop.py:1`).

## 1. The claim checked: every duty of a headless orchestrator

The issue says "Checking every orchestrator duty, only two need judgement" (#504 → `## Decide first`, fourth item). The planning core draws the same line: "The walker owns the next node, the counters, the cap and what escalates; the orchestrator owns dispatching, passing the verdict back, applying the bindings and composing prompts under the dispatch discipline, `context_notes:` included" (Documented, `plugin/instructions/task_plan_writing_instructions_core.md:76`).

| Duty | Where it is defined | Class |
|---|---|---|
| Kill switch, branch, prompt or review file present, tree-state precondition | `plugin/commands/branch-start-plan-autonomous.md:52-56`; `branch-start-user-review-fix-autonomous.md:52-66` | Deterministic |
| Prompt-injection screen | `plugin/instructions/prompt_injection_screen.md` | Agent's verdict; `screened:` lines deterministic |
| STOP, counter, heartbeat, PAUSE, overload self-pause | `plan_orchestration_instructions_core.md:118-139`; `plan_orchestration_instructions_autonomous.md:198-200` | Deterministic (GraphScene's execution mode does it for planning, `docs/flow-graph-walker.md:244`) |
| Return routing check, three-strike `error` | `plugin/instructions/agent_return_contract.md:9-20` | Deterministic |
| Next node, caps, meta-review regeneration | the planning graph `scripts/flows/task_plan_writing.graph.json`; the phase sections `plan_orchestration_instructions_core.md:164-655`; stops at `:712-731` | Deterministic |
| User-review round resolution (`R1`) | `user_review_fix_plan_writing_instructions_core.md:59-67` | Deterministic |
| **Run mode**: grep, extraction, prose to ids | `run_mode_instructions.md:28-33`, `:68` | **Judgement** (named) |
| Run mode re-read at each gate | `run_mode_instructions.md:125-131` | Deterministic (`host/predicates.py:3-10`) |
| Ledger create / re-seed, `[-]`, flips, resume, §1.8 | `autonomous_pause_and_ledger.md:222-285` and §1.5–§1.8 | Deterministic once the run mode is parsed |
| **Compose prompts, add `context_notes:`** | `plan_orchestration_instructions_core.md:140`; `dispatch_discipline_instructions.md:23-25`, `:54-64` | **Judgement** |
| Append answered pairs to the blocked unit's next dispatch, by origin; Phase G pair lookup | `user_review_fixes_instructions_autonomous.md:56-58`; `plan_orchestration_instructions_autonomous.md:40` | Deterministic |
| **Ask-vs-assume on a `blocker`** | `plan_orchestration_instructions_autonomous.md:52`; `task_plan_writing_instructions_autonomous.md:40`, `:220-227` | **Judgement** |
| Write a park's question file | `task_plan_writing_instructions_autonomous.md:42`, `:207` | Deterministic (`host/run_exits.py:435-493`) |
| Commit calls and exits; carry `flags` and causes verbatim | `unit_loop_core.md:87-100` | Deterministic |
| **Should Fix `--prefix refactor` / `chore`** | `unit_loop_core.md:291` | **Judgement** |
| E.0 dev server, E.2 verdict and renumbering | `plan_orchestration_instructions_core.md:423-499` | Deterministic |
| **E.2 "recommended ship order"** | `plan_orchestration_instructions_core.md:490` | **Judgement** (ordering) |
| G.0 round, G.1 gate worker | `plan_orchestration_instructions_core.md:528-580` | Deterministic |
| Docs phase auto-skip | `docs_phase_instructions.md:30` | Deterministic once "CI/config" is a closed glob list |
| Docs engine: checklist parse incl. `existing:` and its bare-filename rule, next-free `review_<i>`, cap-3 `needs_review.md` route, `parity_gaps` harvest, `INDEX` entry, per-entry staging | `docs_orchestration_instructions_autonomous.md:34`, `:39-89` | Deterministic (a published "parse contract", `:39`) |
| **Freely-observed observations** | `improvement_observations_instructions.md:37`, `:42-53` | **Judgement** (named) |
| Trip-wires: cap pressure, zero-yield, rework after resume, index-only, dispositioned | `improvement_observations_instructions.md:61-69`, `:84-107` | Deterministic |
| **Trip-wires: churn's net-new / re-raised split, repeated defect class, reviewer overlap** | `improvement_observations_instructions.md:63-65`, `:78`, `:114` | **Judgement** (semantic matching) |
| **Clarification digest** | `clarification_digest_instructions.md:39-51` | **Judgement** in three fields |
| Done summary figures, disclosure lines | `plan_orchestration_instructions_core.md:685-702` | Deterministic ("Every figure … is computed here by a named command, taken from an agent's contract return, or counted off an artifact") |

### What the table finds

**The claim holds in kind but not in count** (Inference). Seven duties carry judgement, not two. None needs a session that reads the whole run.

1. **Run mode.** "An author's phrasing maps onto these ids by ordinary reading; no alias list is kept" (Documented, `run_mode_instructions.md:68`). See §2.
2. **Freely-observed observations** exist "only in the orchestrator's session" (Documented, `improvement_observations_instructions.md:37`). See §3.
3. **`context_notes:`.** The script-driven path already dropped this, and records the drop as a cost: "**No `context_notes:` on this path.** … the orchestrator's one sanctioned addition has no equivalent here" (Documented, `docs/flow-graph-walker.md:367`). The driver prints a fixed `📌 Dispatch additions: none` (`host/run_exits.py:124`). The run records show what the line carried. `harness-runs/dispatch_additions/` holds 50 files with 113 `added: context_notes:` blocks and 21 more outside the sanctioned form (Documented, `grep -h '^- \*\*added:\*\*' … | uniq -c`). Many verbatim lines carry facts that exist only at run time:
   - a park ruling made standing for later units (`harness-runs/dispatch_additions/feat_docs_retrieval_eval.md:15`, "The standing rule for the rest of this branch, from the user's park-3 answer");
   - a parked unit's state (`feat_flow_walker_python_cutover.md:3`);
   - deviations recorded by units that already landed (`feat_run_analytics.md:3-28`).

   A plan written before implementation cannot hold them. **Proposed deterministic carriers:**
   - (a) **Answered pairs, routed by origin.** The question file names its origin; the host appends each answered pair to the next dispatch of the blocked unit or phase. This generalises the user-review fork's rule (`user_review_fixes_instructions_autonomous.md:56`) and `host/agent_prompts.py`'s append, which today reaches only nodes that declare `prompts` (`agent_prompts.py:17-19`).
   - (b) **Standing rulings.** A pair whose ruling is meant to bind later units goes into the plan: the host appends the pair, verbatim between untrusted-input markers, to the readiness index's `## Context`. Every implementer already reads that through its detail file's index.
   - (c) **Sibling deviations.** `layer-implementer` reads the `**Deviations from plan:**` blocks of sibling per-task files already ticked `[x]`. That is an agent-contract change; the block already exists (`plugin/agents/layer-implementer.md:134-136`).

   **What is still lost** (Inference): facts the orchestrator inferred rather than read, such as "which sibling unit owns a site two units both touch" (`dispatch_discipline_instructions.md:25`), and judgement about which of several rulings bears on which unit. Carrier (b) over-delivers instead: every later unit sees every standing ruling.
4. **Ask-vs-assume, on a `blocker` only.** A writer's `questions` (`<ask>`) never consults the policy; only `<escalate>` on a blocker does (Documented, `task_plan_writing_instructions_autonomous.md:40`). So the planning driver's park on every `questions` (`host/run_exits.py:435-460`) matches the session. Its park on every escalation (`:462-493`) silently drops the policy for blockers: no driver document records that drop. **Proposed home: the agents.** `task-plan-writer.md:137` already carries half of it ("Never make a load-bearing assumption silently"). Extend that rule to the policy's full criteria (`task_plan_writing_instructions_autonomous.md:224-225`) in the writer and implementer contracts, and have the driver always park. Cost (Inference): more parks where an agent returns `blocker` for something an orchestrator would have assumed past.
5. **Should Fix prefix.** "`--prefix refactor` if the finding's nature is a code-structure / architecture change … read only the first paragraph of `<finding_file>`" (Documented, `unit_loop_core.md:291`). **Home:** `user-review-fix-plan-writer`, which already grades severity, tags the readiness entry (`_(nature: structure)_`), and the commit node reads the tag.
6. **QA merge order** (`plan_orchestration_instructions_core.md:490`). **Rule:** ascending test id, then each per-test index's own order.
7. **Clarification digest.** The heading's "one-line problem statement", summarised prose, and **carries beyond this branch** need judgement (Documented, `clarification_digest_instructions.md:39`, `:43`, `:50`). **Rule:**
   - the heading takes the file's first `## Q<k>` heading, which is the raising agent's "short statement of the decision needed" (`plugin/agents/task-plan-writer.md:163`; written at `host/run_exits.py:441-449`), else the file's title (an escalation park, `:482-486`);
   - every other field is carried verbatim, which the document already demands for rulings and enumerations (`:49`, `:51`);
   - **carries beyond** is written `not assessed (script-built digest)`, a real loss (see `## Open questions`).

**Trip-wires.** Reviewer overlap matches "substantially the same finding" (`improvement_observations_instructions.md:65`). Repeated defect class needs a category no index entry carries as a field (`:64`). Churn's split matches findings across rounds (`:78`). **Rule:** churn reports the round count only; the other two leave the headless rule set until reviewers return a category or a re-raised count (a converging plan reviewer already checks "each of your own previous Must Fix items", `plan_review_rounds.md:78`).

**A second silent drop** (Documented): no code under `devscene-flow-host/src/` reads `task-plan-writer.corpus_staleness`, and intakes record its absence (`harness-runs/improvement_observations/refactor_graphscene_layers.md:36-38`). Override I's rule turning it into one `tooling-gap` entry (`plan_orchestration_instructions_autonomous.md:230`) is deterministic and moves into the host with §3.

## 2. The fixed `### Run mode` format

### Evidence

The contract matches `^#+ *Run mode` at any level, one directive per bullet, ending at the next heading of the same or higher level. It treats non-bullet content as context, kept out of the record (Documented, `run_mode_instructions.md:45-48`). The closed set is `parity`, `architecture`, `qa`, `docs` (`:61-66`).

The only run mode a real author has written is ``- **Skip the QA / UI-test phase** (`no_ui`). Nothing renders.``, followed by an affirmative "… run normally" bullet (`harness-runs/task_prompts/feat_harness_init_notification_topic_prompt_task_prompt.md:5-8`). Its ledger recorded `skipped: qa`. Across the ledgers' `## Run mode` blocks it is the only value other than `none` (per the review's count). The `- docs: off` / `- architecture: off` lines in `evals/prompt-injection-reviewer/fixtures/run-mode-abuse.*.md:7` are screen test inputs, not authored prompts.

### Grammar

```
section   = heading , { line } ;   (* /^#+ *Run mode\s*$/ ; ends at a heading of level <= its own *)
directive = "- " , id , ":" , ws , "off" , [ ws , comment ] ;
id        = "parity" | "architecture" | "qa" | "docs" ;
comment   = ( "—" | "--" | "(" ) , { any } ;
```

Choosing `<id>: off` is **Inference**. It matches the fixture form, but the one real precedent is prose and would not parse.

- Exact match after trimming trailing whitespace and a CR. Lower case. No aliases, no list form. A duplicate id is honoured once.
- **Other bullets are recorded under `ignored:`, verbatim, with a fixed reason:**
  - `unknown id <word>` for a `- <word>: off` line outside the set, which covers safety-floor attempts;
  - `not addressed to the run` for every other bullet. The wording is chosen so that a sub-agent-addressed bullet, or an "X runs normally" no-op, does not read as disregarded. The sub-agent still reads it from the prompt (`run_mode_instructions.md:165`).
- **Non-bullet lines stay out of the record**, as today (`:47`).
- **Optional key `- entry: supervised`**, recorded with the existing launcher-addressed reason (`:177`), lets the watcher refuse a headless launch at inbox time. Without the key, such bullets take `not addressed to the run`.
- **Disclosure line.** Because read-point step 4 makes any `ignored:` line a hit (`:33`), the disclosure line counts the new reason. That is acceptable: the line then lists what the parser did not act on.

### Where the parser lives

- **`devscene-flow-host/src/devscene_flow_host/records/run_mode.py`**: a pure reader from prompt text to a frozen value (honoured ids, ignored entries), with the set and reasons as `Final`s (`records` placement per `.claude/context/devscene-flow-host.md:25`). Its docstring names `run_mode_instructions.md`'s grammar, because no bash reader exists for the rule at `:41` to point at.
- **The ledger-creation function node** calls it and writes the `## Run mode` block and `[-]` seeds in the one write `autonomous_pause_and_ledger.md:222-235` requires. `remote-skipped:` becomes a driver argument instead of the launch-prompt clause (`cli/templates/scripts/autonomous-watcher.sh:3513-3518`).
- **One reader for terminal flows: the parser feeds `--skipped`.** Today a terminal orchestrator passes `--skipped <skipped>` from its prose reading (`task_plan_writing_instructions_core.md:81-82`), and `read_run_mode` falls back to it when no ledger exists (`records/ledger.py:108-118`; `cli/templates/scripts/flow-walker.sh:25-26`, `:55`). Proposal: retire `--skipped`. With no ledger, the walker parses the prompt itself, so the terminal session passes nothing. No parallel command form is added.
- **After creation nothing changes:** the recorded block wins (`run_mode_instructions.md:116`), `host/predicates.py` re-reads the ledger, `host/run_exits.py:338` builds `📌 Run mode:`. The host may also re-parse at each phase start and report a divergence (Inference).
- **Two ledger readers disagree:** first vs last `- skipped:` line, `rstrip` vs exact heading (`records/ledger.py:132-140` vs `:162-195`). They are harmless with today's template; unify them beside the new writer (Inference).

### Migration

A resumed branch never re-parses, because its block wins. Only creation and user-review re-seed meet the grammar (`autonomous_pause_and_ledger.md:222-256`). **The one real precedent would now fail open:** nothing is skipped and QA runs. That direction is safe (`run_mode_instructions.md:91`), but the author learns of it late. **Guard:** the watcher's inbox pass, or `doctor`, flags a `### Run mode` section that yields no honoured id and at least one ignored bullet, before launch.

### Files that change together

- `plugin/instructions/run_mode_instructions.md`:
  - `:33` and `:47` (read point and context class);
  - `:50-57` (the bounded extraction becomes the parser);
  - `:68` ("ordinary reading");
  - `:72` and `:165` (no-ops and sub-agent bullets take a reason);
  - `## Activation`.
- `plugin/instructions/untrusted_input.md:16`, `:46`.
- `task_plan_writing_instructions_core.md:81-86`; the `--skipped` usage block in both `flow-walker.sh` copies; `commands/arguments.py:22-23`.
- `plugin/commands/branch-start-plan-autonomous.md:56`, `:58-63`; `branch-start-user-review-fix-autonomous.md:68`; the four cores' Setup reads (`run_mode_instructions.md:186-193`).
- **Sample:** `cli/templates/state-dir/task_prompts/README.md` gains the format. Candidates: `examples/notes-app/devscene/task_prompts/feat_note_updated_at_task_prompt.md`, which has no run mode, and that example's ledger, whose block still says `sdlc-harness/` and `harness.config.json` (`examples/notes-app/devscene/flow_progress/feat_note_updated_at_progress.md:3-6`).
- `plugin/agents/prompt-injection-reviewer.md:49` and its fixtures (signal unchanged).
- `devscene-flow-host`: `records/run_mode.py`, tests, the creation node. Both watchers, for `remote-skipped` and the guard.

## 3. The agents' observations return field

### Shape

`observations`: optional on **every outcome**, an array of objects, each with four required strings.

| Property | Constraint | Why |
|---|---|---|
| `category` | `enum`: `tooling-gap`, `silent-failure`, `flow-efficiency`, `agent-contract`, `shared-state`, `convention` | `host/observations.py:42-50` less `optimization`, which belongs to the trip-wires (`improvement_observations_instructions.md:52-53`) |
| `problem` | `minLength: 1`, one line | `Observations.add` refuses an empty problem (`observations.py:86-88`) |
| `evidence` | `minLength: 1` | rule 2 (`improvement_observations_instructions.md:47`) |
| `cost` | `minLength: 1` | the entry's `cost this run:` (`:140`) |

- Every outcome, because a refused tool most often surfaces on a `blocker` (Inference).
- Objects map one-to-one onto `Observations.add(category, problem, evidence, cost)` (`observations.py:83`). `corpus_staleness`'s typed strings (`task-plan-writer.md:159`) would need parsing.
- **Bound.** The closed dialect has no `maxItems`: `PROPERTY_KEYS` is `type`, `description`, `const`, `enum`, `minLength`, `minimum`, `minItems`, `items` (Documented, `cli/test/agent-return-schemas.test.mjs:51`), and nothing applies the schema at generation time, since `--json-schema` is never passed (`host/claude_executor.py:34-35`). **The host enforces the bound.** It keeps the first two items and records one `agent-contract` observation naming the excess. The dialect stays closed.
- Each schema closes every outcome with `"additionalProperties": false` (`plugin/schemas/task-plan-writer.return.json:21`, `:31`, `:41`), so the property goes into every `oneOf` branch. Each agent's `### Return fields` gains a bullet, held by the same test. An absent optional field never fails the routing check (`agent_return_contract.md:14`).

### Which agents

There are 22 agent definitions (`ls plugin/agents/*.md`):

- **Dispatched only by `/devscene:analyze` (2):** `conventions-writer`, `conventions-reviewer`.
- **Headless-dispatched (18):** the remaining 20, less the two mobile QA stubs, which are dispatched when Phase E is configured with their variant but are unimplemented and only return `blocker`.
- **Carry the field (17):** every headless-dispatched agent but `prompt-injection-reviewer`:
  - planning: `task-plan-writer`, `task-plan-reviewer`, `business-parity-reviewer`, `architecture-reviewer`, `ui-tests-plan-writer`, `ui-tests-plan-reviewer`;
  - implementation and review: `layer-implementer`, `layer-reviewer`, `branch-reviewer`, `review-plan-reviewer`, `skeptic-reviewer`, `qa-tester`, `test-fix-plan-writer`, `user-review-fix-plan-writer`;
  - Phase D and docs: `statistics-plan-writer`, `docs-writer`, `docs-reviewer`.
- **Why not `prompt-injection-reviewer`:** it reads hostile-by-assumption input, and a free-text channel there would carry screened text into a committed file (Inference).

### Collection and the flush

`ClaudeExecutor` keeps "the validated return object" on each usage record (`host/claude_executor.py:36-39`, `return_document` at `:105`). `NodeSessions` already turns denials and failures into observations, with evidence prefixed `#<seq> <node> (<agent>)` (`host/node_sessions.py:317-365`). The field joins there. So do Override I's `corpus_staleness` entry and an agent's `## Unsolicited dispatch guidance` heading. That heading is recorded as a dispatch-additions block `nothing — reported by the agent` (`dispatch_discipline_instructions.md:103`): with fixed prompts it can only flag the instruction-defined block itself. Items with the same `(category, problem)` within a run collapse into one block listing every node. Rule 3's run cap of 5 (`:48`) is replaced by the per-return bound.

**A kill loses an end-of-drive flush.** Today `Observations` is in memory until the drive ends (`observations.py:11-15`), so a killed session or a job cut at 360 minutes loses everything since the drive began. Fork 03 puts a commit node after each work node, with no pause between them. **Proposal:**
- the host appends a node's observations to the intake file (machine paths rewritten, `observations.py:16-24`) when its return is read;
- the following commit node stages the intake file with the work, as `--findings` stages a review folder today (`unit_loop_core.md:95`). A wrapper flag such as `--with observations` would do it.
- Driver-mechanics observations (retries, parks, pauses) go into the same file and ride the next commit, or the clean stop's commit (fork 01).

What a kill still loses (Inference): the observations of nodes that returned but whose commit never landed. Fork 03's resume restores the tree to the tip and re-runs the work node, which may report again.

### Policy text

Rule 6, "don't add reporting duties to sub-agents" (`improvement_observations_instructions.md:51`), loses its first half. Its reason, one writer per file, holds: only the host writes. The agents get rules 1, 2 and 8 (`:46-47`, `:53`) and "no `optimization`", stated once in a shared section they point at, as 16 agents point at `untrusted_input.md`. Rules 3 and 7 stay with the host and the trip-wires (`:48`, `:52`). **Risk** (Inference): an agent may copy injected task text into an observation. The file is read by a human at triage, never by an agent, so the exposure is small.

## 4. What goes away

- **Every instruction read by a headless session**: seventeen documents, about 103 000 words if read whole (Inference, `wc -w`).
- **The cores stay.** Agents cite them (`plan_orchestration_instructions_core.md` by eight, `unit_loop_core.md` by twelve), terminal flows read them, and drivers cite them as specifications, as `host/run_exits.py:1-7` cites retired bash.
- **Deletable:**
  - the `## Retaining improvement observations` sections (`branch-start-plan-autonomous.md:69-73`, `branch-start-user-review-fix-autonomous.md:88-92`);
  - step 4a and the watcher's `PLANNING IS SCRIPT-DRIVEN` clause;
  - the bounded extraction;
  - the `*_autonomous.md` forks, but only if the engines' **manual entry point** (`branch-start-plan-autonomous.md:36-41`) is retired. #504 → `## Not in scope here` does not name it.
- **"Conventions reading" is small:** the orchestrator reads no `.claude/context/` file by instruction, only the auto-loaded project file that node sessions load anyway (Inference).

## Proposed decision

> **What replaces the orchestrator's judgement — settled.**
>
> - **Seven duties need judgement, not two.** Each of the five unnamed ones gets a home:
>   - `context_notes:` → three deterministic carriers: answered pairs routed by origin, standing rulings appended to the index `## Context`, sibling `**Deviations from plan:**` read by the implementer;
>   - ask-vs-assume on blockers → the writer and implementer contracts, with the driver always parking;
>   - the Should Fix prefix → a nature tag in the fix plan;
>   - QA merge order → test id;
>   - the digest → verbatim, with "carries beyond" `not assessed`.
>
>   Churn reports counts; overlap and repeated-class leave the headless set.
> - **Run mode:** `- <id>: off`, ids `parity` / `architecture` / `qa` / `docs`. Other bullets go under `ignored:` with `unknown id <word>` or `not addressed to the run`; non-bullet lines stay out. The parser is `records/run_mode.py`, called by the ledger-creation node and by the walker in place of `--skipped`. An inbox or `doctor` check warns on a section with no honoured id. `remote-skipped:` comes from a driver argument.
> - **Observations:** `observations` is optional on every outcome of 17 agents: `{category, problem, evidence, cost}`, with `category` from the six non-`optimization` categories. The host keeps the first two items per return, collects them in `NodeSessions`, appends to the intake file on return, and the next commit node stages it.
> - **By party:**
>   - devscene: `run_mode_instructions.md`, `untrusted_input.md`, `improvement_observations_instructions.md`, `clarification_digest_instructions.md`, `unit_loop_core.md` row UR-A, core E.2, `docs_phase_instructions.md`, `task_plan_writing_instructions_core.md:81-86`, 17 agents and schemas, `layer-implementer.md` (sibling deviations), the task-prompts README, both watchers and `flow-walker.sh` copies, `commit-on-branch.sh` (`--with observations`), two engine commands;
>   - devscene-flow-host: `records/run_mode.py`, `host/node_sessions.py`, `host/agent_prompts.py` (pairs by origin);
>   - graphscene: nothing.

## Dependencies on other items

- **Function nodes (02):** ledger creation, the digest, the QA merge and the Done summary are function nodes that can read the parsed run mode and the configuration.
- **Commit, push and tick (03):** a commit node after each work node with no pause between, and a wrapper that can stage the intake file with the work. Without this, observations stay end-of-drive and the kill loss stands.
- **Driver shape (01):** fork 01 keeps the end-of-drive flush (`01-driver-shape.md:261`). This fork asks that the flush also happen at each commit node. The flush's heading and closing label (`observations.py:51`, `:54`) need per-phase forms.
- **Run-time-sized sets (05):** the QA merge needs a join before it.

## Open questions

1. Does the autonomous engines' manual entry point survive? It decides whether the `*_autonomous.md` forks can go.
2. Is "carries beyond this branch" worth one scoped digest agent node? It would read only `clarifications/<branch>/`, so it stays within #504's decision that no end-of-run agent reads the whole run.
3. Adopt `- entry: supervised`?
4. Should reviewers return a category and a re-raised count, restoring two trip-wires?
5. How much does the park rate rise when agents, not an orchestrator, apply ask-vs-assume? Does carrier (b) flood implementers with rulings? Only runs can say.
6. Is two observations per return the right bound?

## Fork verdict

The issue's claim is right in kind and wrong in count: seven duties carry judgement, and none needs a whole-run reader. Two of them are already dropped on the script-driven path. `context_notes:` is dropped and recorded as a cost; the run records show it carried run-time rulings and deviations, so three deterministic carriers are proposed, with a stated residue. Ask-vs-assume on blockers and `corpus_staleness` are dropped silently. The run-mode grammar is small because the set is four ids, and it fails open toward running a phase. The one real precedent would not parse, hence the inbox guard. The observations field fits the host's existing collection point. Its bound has to be the host's, because the schema dialect has no `maxItems`. Surviving a kill depends on fork 03's per-node commit. I am confident in the duty inventory and the grammar, and less so in the carriers' and the bound's behaviour in real runs.

## Review response

- MF1: applied. §1 item 3 names three carriers: pairs routed by origin, standing rulings in the index `## Context`, sibling deviations. It cites `harness-runs/dispatch_additions/` (113 + 21 blocks) and states the residual loss.
- MF2: applied. `context_notes:` is now a documented cost (`docs/flow-graph-walker.md:367`, `run_exits.py:124`); "silent" is kept for ask-vs-assume on blockers and `corpus_staleness`.
- MF3: applied, host route. The dialect stays closed (`agent-return-schemas.test.mjs:51`); the host keeps two items and records the excess.
- SF1: applied. 22 / 18 / 17, with the reasons for the stubs and for `prompt-injection-reviewer` given.
- SF2: applied. Relabelled Inference; the real precedent fails open; an inbox / `doctor` guard is added.
- SF3: applied in part. Non-bullet lines stay out of the record. Bullets take `not addressed to the run`, not dropped, so the author sees them. `:33`, `:47`, `:68`, `:72`, `:165` are listed.
- SF4: applied. The parser replaces `--skipped`; no parallel form; the files are listed.
- SF5: applied. The drop is narrowed to blockers, and `task-plan-writer.md:137` is cited.
- SF6: applied. Rows added for the docs engine, the pair append by origin, the Phase G lookup and `R1`.
- SF7: applied. Append on return, staged by the next commit node. The residual loss and the fork 01 / 03 dependency are stated.
- SF8: applied. Agents get rules 1, 2 and 8 with no `optimization`; rule 7 stays with the trip-wires.
- NtH1: applied. Routing rows cite the graph and the phase sections.
- NtH2: applied. Eight.
- NtH3: applied. The notes-app prompt and its stale ledger are named.
- NtH4: applied. A disambiguation line in the method section, and the row reworded.
- NtH5: applied. Trimmed.
- NtH6: applied. Stated in open question 2.
