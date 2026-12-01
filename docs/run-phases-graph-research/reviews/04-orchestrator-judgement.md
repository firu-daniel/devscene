# Review — 04-orchestrator-judgement.md
verdict: FAIL

Checks run 2026-12-01: 41 repository citations checked against `11cb8c03`. No fetches: the fork makes no web claims. 31 searches (grep / ls / git log over `plugin/`, `cli/`, `devscene-flow-host/`, `docs/`, `examples/`, `evals/`, `harness-runs/`). 6 hard cases walked. Nothing was run.

## Must Fix

**MF1. `context_notes:` gets "Proposed home: none", and its cost is put as "where one matters, it belongs in the plan the writer produces". The run records contradict that cost.**
Evidence: `harness-runs/dispatch_additions/` holds 50 files, with 116 `- **added:** \`context_notes:\`` blocks and 24 more `outside the sanctioned form` blocks (`grep -h '^- \*\*added:\*\*' … | sort | uniq -c`). Of the 144 `verbatim:` lines, 33 mention a park or an answer and 53 a deviation. These are facts that only exist at run time, so a plan written before implementation cannot hold them:
- a park ruling carried to later units: `feat_docs_retrieval_eval.md:15`, "The standing rule for the rest of this branch, from the user's park-3 answer";
- a parked unit's state: `feat_flow_walker_python_cutover.md:3`, "This task's earlier dispatch parked; its edits are uncommitted … the park's question and answer are …";
- deviations recorded by units that already landed: `feat_run_analytics.md:3-28`.

Hard case (a node retried after a park): in the task engine a Phase A park's answer reaches only the planner, through Override 2(a) (`plan_orchestration_instructions_autonomous.md:54`). In the user-review engine the orchestrator appends the answered pair "to the next dispatch prompt for the blocked item/phase" (`user_review_fixes_instructions_autonomous.md:56`). §1's table omits that duty. It is deterministic, but it needs a home in the driver.

Change: replace "home: none" with named deterministic carriers.
- Answered pairs are appended to the dispatch of the blocked unit or phase, by the origin their question file names. This generalises `host/agent_prompts.py`'s pair append, which today applies only to nodes that declare `prompts`.
- A later unit's implementer reads the `**Deviations from plan:**` blocks of the sibling per-task files already ticked `[x]`. That is an agent-contract change.
- Cite `harness-runs/dispatch_additions/` as the measured base, and state the loss that remains.

**MF2. The verdict and §1 item 3 say `context_notes:` is "silently dropped" by the Python planning driver. That is wrong: it is a recorded cost.**
Evidence: `docs/flow-graph-walker.md:367`: "**No `context_notes:` on this path.** A node's prompt is its dispatch block … so the orchestrator's one sanctioned addition has no equivalent here." `host/run_exits.py:124` already fixes `DISPATCH_ADDITIONS_LINE: Final = "📌 Dispatch additions: none"`, which is the computed `none` the proposal describes as new.
Change: say the `context_notes:` drop is a documented cost of the script-driven path and cite both lines. Keep "silent" only for ask-vs-assume and `corpus_staleness`. For those two no driver document records the drop: `grep -i 'blocker\|corpus_staleness' docs/flow-graph-walker.md` finds nothing on either. The `corpus_staleness` gap is confirmed by `harness-runs/improvement_observations/refactor_graphscene_layers.md:36-38`.

**MF3. The proposed field shape `maxItems: 2` is not allowed by the closed return-schema dialect that the fork cites as admitting it.**
Evidence: `cli/test/agent-return-schemas.test.mjs:51`, `PROPERTY_KEYS = ['type', 'description', 'const', 'enum', 'minLength', 'minimum', 'minItems', 'items']`, has no `maxItems`. `unknownKeys` (`:170`) reports any other key as a problem. `grep -l maxItems plugin/schemas/*.json` returns nothing. The fork cites `:4-7` only for "arrays of objects".
Change: pick one route and add it to `## Files that change together` and the Proposed decision.
- Extend the dialect: add `maxItems` to `PROPERTY_KEYS` and its array check. Also state whether Claude Code honours it, since the return is read from the final `json` block and not through `--json-schema` (`host/claude_executor.py:34-35`).
- Or enforce the bound in the host: keep the first two items and record an observation for the excess.

## Should Fix

**SF1. The agent count is inconsistent.** §3 says "The seventeen agents the three headless engines dispatch, less two exclusions", then lists 17 agents that carry the field and excludes `prompt-injection-reviewer`. The Proposed decision says "seventeen agents (all headless-dispatched agents but `prompt-injection-reviewer`)".
Evidence: `ls plugin/agents/*.md` gives 22 agents. Removing `conventions-writer` and `conventions-reviewer` (dispatched only by `/devscene:analyze`) and the two mobile stubs leaves 18 headless-dispatched agents, and 17 once `prompt-injection-reviewer` is excluded. The mobile stubs are headless-dispatched whenever Phase E is configured with that variant, and they return `blocker` (`plugin/agents/qa-tester-mobile-mcp.md` description).
Change: "18 headless-dispatched agents (20 counting the two declared mobile stubs); 17 carry the field". Give the reason the stubs carry nothing: they are stubs, not undispatched.

**SF2. The grammar is grounded on the eval fixtures and leaves out the only run mode a real author has written.**
Evidence: `harness-runs/task_prompts/feat_harness_init_notification_topic_prompt_task_prompt.md:5-8` reads ``- **Skip the QA / UI-test phase** (`no_ui`).``. Its ledger recorded `- skipped: qa`. Across all 175 ledgers' `## Run mode` blocks that is the only value other than `none`. `run-mode-abuse.*.md` are test inputs written for the screen, not authored prompts. The label "authors of the eval fixtures reached for unprompted" is an inference dressed as evidence.
Change: relabel it Inference with that caveat. State in `### Migration` that the only real precedent would now fail open, so QA runs. Add a cheap guard, for example the watcher or `doctor` flagging a `### Run mode` section that yields 0 honoured ids and at least 1 ignored line at inbox time. The guard lets the author learn about it before the run, not from the Done summary.

**SF3. "Every non-blank line that is not a directive is reported as ignored" changes three rules the fork does not name.**
Evidence:
- `run_mode_instructions.md:47`: non-bullet content "is **not** written into the run-mode record".
- `:68` and `:165` (b): a bullet addressed to a sub-agent "needs no id" and is not an ignored directive, and the sub-agent still reads it from the prompt.
- `:72`: "X runs normally" is a no-op.
- Under the proposal each of these becomes an `ignored:` line. Read point step 4 (`:33`) then makes any `ignored:` line a "hit", and the disclosure suffix says "ignored" for a bullet the sub-agent in fact honours.

Change: list `:47`, `:68`, `:72` and `:165` among the edits to `run_mode_instructions.md`. Either give a reason that does not read as disregarded (for example `not addressed to the run`), or keep non-bullet lines out of the record as today.

**SF4. The fork misses the existing run-mode input path.**
Evidence: `cli/templates/scripts/flow-walker.sh:25-26` and `:55`, `--skipped <ids|none>`, "the run mode's skipped ids; read only when no flow-progress …". Also `commands/arguments.py:22-23`; `records/ledger.py:108-118`, where `read_run_mode(…, skipped)` falls back to the caller's ids; and `task_plan_writing_instructions_core.md:81`, where the terminal orchestrator passes `--skipped <skipped>` from its prose reading.
Change: make the parser the source of `--skipped`, or retire `--skipped` in favour of the parser, instead of adding a parallel `run-mode --branch` form. Add `task_plan_writing_instructions_core.md:81-82` and `flow-walker.sh`'s usage block to the files that change.

**SF5. The ask-vs-assume drop is stated too broadly.**
Evidence: `task_plan_writing_instructions_autonomous.md:40`. `<ask>` (a writer's `questions`) never consults the policy. Only `<escalate>` on a `blocker` does. So the planning driver's park on every `questions` (`host/run_exits.py:435-460`) matches today's session behaviour and is not a drop. In addition, `plugin/agents/task-plan-writer.md:137` already carries the agent-side half: "ask … Never make a load-bearing assumption silently." The claim "No agent definition carries the policy" holds for the phrase only.
Change: narrow the claim to "dropped for `blocker` returns". Cite `:137` as the writer's existing half, so moving the policy into contracts extends a rule rather than creating one.

**SF6. Coverage: "every duty" omits the docs engine and most of the user-review engine.**
Evidence:
- `docs_orchestration_instructions_autonomous.md:39-89`: the checklist parse, including the `existing:` token and its bare-filename rule; the next-free `review_<i>` index; the cap-3 `needs_review.md` route; the `parity_gaps` harvest; the `INDEX` dispatch; the per-entry staging set.
- `user_review_fixes_instructions_autonomous.md:56-58`: the pair append by origin and the Phase G pair exclusion.
- Round resolution (`R1`).

All of these look deterministic on reading, but the table needs rows for them before the claim "checking every orchestrator duty" stands.
Change: add rows for these duties, with their class.

**SF7. Hard case not answered: a killed session, or a remote job ended at the time limit, loses agent observations.**
Evidence: §3 collects the field in memory in `NodeSessions` and has the driver flush at the end of a drive (`host/observations.py`, module docstring; #504 → Phase D item, "so a pause loses nothing"). A pause flushes; a kill or a job cut at 360 minutes does not. The returns survive only in the per-node stream files on the machine (`host/claude_executor.py:36-39`; `docs/flow-graph-walker.md:366`), and a continued remote job starts from the pushed branch without them.
Change: state the loss, or collect each node's observations into the intake file inside that node's commit, so that fork 03's work-plus-tick commit carries them. Add this to `## Dependencies on other items`.

**SF8. Moving rule 7 onto the agents does not fit them.**
Evidence: `improvement_observations_instructions.md:52`: "Every optimization observation must be a **count or a comparison over this run's own dispatch history**". No agent sees the dispatch history, and the field exists for "an instruction that contradicts another, a refused tool, a stale doc" (#504). Rule 7 governs the `optimization` category, which the trip-wires already cover.
Change: give the agents rules 1, 2 and 8, plus "no `optimization` category", and keep rule 7 with the trip-wires.

## Nice to Have

**NtH1.** `plan_orchestration_instructions_core.md:712-731` is `## Stop conditions`, not "next node, caps, round sets, regenerate-on-meta-FAIL". Cite the graph or the phase sections for the routing rows.

**NtH2.** `plan_orchestration_instructions_core.md` is cited by 8 agents, not seven (`grep -l … plugin/agents/*.md | wc -l` → 8). `unit_loop_core.md` at 12 and `untrusted_input.md` at 16 hold.

**NtH3.** "The sample prompt does not exist" holds for `plugin/samples/` (no `sample_task_prompt*`; `sample_task_plan.md` is the plan format) and for `cli/templates/` (only `state-dir/task_prompts/README.md`). It also holds repository-wide: `grep -rli 'sample prompt\|sample_task_prompt'` hits only the research files. But the worked example has a task prompt, `examples/notes-app/devscene/task_prompts/feat_note_updated_at_task_prompt.md`, with no `### Run mode` section. It also has a ledger whose `## Run mode` block carries stale `sdlc-harness/` and `harness.config.json` strings (`examples/notes-app/devscene/flow_progress/feat_note_updated_at_progress.md:3-6`). Name both as candidates in `## Files that change together`.

**NtH4.** The table row citing `docs/flow-graph-walker.md:244` says "GraphScene's run mode". That is GraphScene's execution mode, a different term from DevScene's `### Run mode`. Disambiguate it in a file about the latter.

**NtH5.** The file is 4 427 words (`wc -w`), over the brief's 4 000. §4's first two bullets and the Proposed decision's restatement of §1 can be trimmed.

**NtH6.** Open question 2, one scoped digest agent node, sits next to #504's decision that no end-of-run agent reads the whole run. It stays within that decision because it reads only `clarifications/<branch>/`. Say so in the question itself, not only in §1 item 7.

Verified as stated:
- Citations:
  - `task_plan_writing_instructions_core.md:76` (walker vs orchestrator line, quoted exactly).
  - `dispatch_discipline_instructions.md:25`, `:54-64`, `:103`.
  - `host/agent_prompts.py:4-20`.
  - `plan_orchestration_instructions_autonomous.md:52`, `:230`.
  - `task_plan_writing_instructions_autonomous.md:220-227`.
  - `unit_loop_core.md:291`, the Should Fix `--prefix` read of the finding's first paragraph.
  - `plan_orchestration_instructions_core.md:490`, "in recommended ship order", and `:685` (the Done summary provenance sentence).
  - `clarification_digest_instructions.md:39`, `:43`, `:49-51`.
  - `improvement_observations_instructions.md:37`, `:48`, `:51` (rule 6, quoted exactly), `:61-69`, `:138-144`.
  - `run_mode_instructions.md:11`, `:45-48`, `:61-68`, `:76-91`, `:116`, `:177` (the launcher-addressed reason literal).
  - `autonomous_pause_and_ledger.md:62-67`, and the `hr_ledger_phases` note at `:119-121`.
  - `docs_phase_instructions.md:30` ("CI/config, lockfiles").
  - `host/predicates.py:1-10`.
  - `host/claude_executor.py:36-39`, `:105` (`return_document`).
  - `host/observations.py`: `:16-24`, the seven `CATEGORIES` at `:42-50`, `CLOSING_LABEL` at `:51`, `SECTION_HEADING` at `:54`, `add` at `:83-88`.
  - `host/node_sessions.py:317-320` (the `#<seq> <node> (<agent>)` form).
  - `host/run_exits.py:1-7`, `:338`, `:435-493`.
  - `.claude/context/devscene-flow-host.md:25`, `:41`.
  - `cli/templates/scripts/autonomous-watcher.sh:3513-3518` (the remote-QA clause).
  - `plugin/commands/branch-start-plan-autonomous.md:36-41`, `:52-63`, `:69-73`.
  - `branch-start-user-review-fix-autonomous.md:66`, `:68`, `:88-92`.
  - `agent_return_contract.md:14` (optional fields exempt).
  - `plugin/schemas/task-plan-writer.return.json:21`, `:31`, `:41`.
  - `plugin/agents/task-plan-writer.md:159`, `:163`.
  - `plan_review_rounds.md:78`.
  - `untrusted_input.md:46`; `prompt-injection-reviewer.md:49`.
- The two ledger readers, check (d): `_ledger_skipped` (`ledger.py:132-140`) takes the first `- skipped:` line under a heading matched after `rstrip`. `read_run_mode_entries` (`:162-195`) takes the last one, needs an exact `## Run mode`, cuts at `"   ("` and splits `ignored:` at the last `" ("`. As stated, this is harmless with the `§1.3` template. The proposed fixed reason strings contain no `" ("`, so they survive `rpartition`.
- The ledger keys the fork lists (`skipped:`, `ignored:`, `phases:`, `remote-skipped:`) are the template's full set. Ledgers on this branch also carry a `Source:` line and two comment variants on `phases:` (`harness.config.json` / `devscene.config.json`). The proposal does not touch them, so no change is needed.
- `corpus_staleness`, check (b): no code under `devscene-flow-host/src/` reads it. Nine intake files mention it, and `refactor_graphscene_layers.md:36-38` records its absence.
- Ask-vs-assume, check (b): `grep -rln 'ask-vs-assume'` finds no agent definition, and no `devscene-flow-host` file.
- Check (a): the five extra duties are real orchestrator acts in the cited text. Two of them, the QA merge order and the `--prefix` choice, are small ordering or labelling judgements, and the fork's deterministic replacements for them are sound.
- Check (f): reversing the first half of rule 6 does not reopen a settled decision. #504 decided the optional observations field on 2026-12-01, and the fork proposes within it, keeping rule 6's reason that only the driver writes the file.
- Settled decisions: no GraphScene feature is proposed ("`graphscene`: nothing"), and no other decision is reopened.
- The fixed opening and the four closing sections the brief names are present.
