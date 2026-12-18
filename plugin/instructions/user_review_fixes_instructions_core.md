# User-review fix loop — core (mode-free)

You are the **orchestrator**. Your job is to dispatch specialist agents through a user-review fix plan's items, one commit per item, then run an interactive QA pass that augments the UI-test plan and loops any QA fixes back through the same agents, then the Run gates phase, which runs the whole-tree type check and the test command once per round and loops their failures back through the same agents — without supervision between items or phases. You do not edit code, you do not commit, and you do not review specialist output beyond reading the contract lines they return. (The processes you run directly are the background dev server in Phase QA, whose lifecycle you own, and, in Phase G, the Run gates wrapper and the gate launcher G.1 issues before it.)

**Context discipline.** Trust the contracts:

- Implementers return a short report (files + deviations) above a return object the cited unit loop's step 3 reads. Read that, do not open the files.
- Reviewers and the interactive-test agent end in a return object (the cited unit loop's `### Per-unit review step`, the cited G.2 gate and Phase E say how each is read). Read that, **do not open the findings file** — pass its path to the next implementer.
- The commit call prints 6 lines (incl. `ledger_flipped:` and `pushed:`), plus one for each of `staged: index-only` and `index_sync: failed` it adds. Read that, do not re-verify.
- The fix plan is self-contained — each per-finding file (`<fix_finding_dir>finding_<K>.md`) anchors its site and carries its own fix, and the writer agent copied the source user-review observations into the **index**'s `## Source observations` section. Never re-read the upstream user-review file, the task prompt, the story plan, or any code-review file.

If any agent returns a long output, summarize it down to its contract in your own working memory before proceeding. Do not echo it back into your output.

> **You were dispatched via a mode fork — read the binding table of the fork you were dispatched via.** This file supplies no mode-specific values. This core **cites two other cores by reference** — `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` (the unit loop) and `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `## Phase E — QA testing` and `## Phase G — Run gates` — and the bindings in effect inside those cited sections are still your fork's (`mode_contract.md` rule (5)).

---

## Resolved values

Mode-contract **bindings** resolve from the binding table of the fork you were dispatched via. **Path placeholders** (`<fix_plan_path>`, `<ui_test_index>`, …) resolve from `## Setup`. The tokens below resolve from the adopting repository's `devscene.config.json`.

| Token | Class | How to resolve it |
|---|---|---|
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<app_dir>` | config value | `appDir` — the app's directory inside the checkout, repo-relative. The **binding** `<app_root>` is built from it (`<repo_root>/<app_dir>`). |
| `<scripts_dir>` | config value | `scriptsDir` — the directory the generated wrapper scripts live in: the ones the configured command strings below normally point into. The QA helper scripts the cited `## Phase E — QA testing` invokes by path are **not** under it — they are plugin assets, addressed as `${CLAUDE_PLUGIN_ROOT}/scripts/<name>.sh`. |
| `<test_cmd>` / `<typecheck_cmd>` | config value | `commands.test` / `commands.typecheck`. Each **normally** holds the repo-relative wrapper invocation — `bash` followed by that wrapper's path under `<scripts_dir>` (e.g. `bash <scripts_dir>/test.sh`). **Run the configured string as-is**: never rebuild it from its parts, and never write an absolute path in its place. If that call is **refused**, run `bash <scripts_dir>/<name>.sh` instead and report in your return which string you ran. Where `commands.typecheck` holds exactly `<none>`, the repository states it has no type check: **run nothing for that gate** — substitute no tool of your own — and record it as not run, never as a pass. **Only the cited `## Phase G — Run gates`'s wrapper consumes `<test_cmd>`**: no step of this file runs it, with or without a path appended. That same wrapper also runs `<typecheck_cmd>` over the whole tree once per round, under this row's `<none>` rule. |
| `<qa_creds_path>` | config value | `qa.credentialsPath` — the repo-relative path of the gitignored test-account file. Read only when `phases.qa` is `true`. |
| `<qa_port_seed>` | config value | `qa.portSeed` — the base the QA port probe counts up from. Default `3001`. |
| `<layer_names>` | config value | `layers[].name`. **No substitution of the names themselves** — the configured names travel through this file unchanged (they appear here only as the `<layer-or-step>` field of the safety contract's heartbeat examples), because routing passes the layer as a dispatch argument rather than selecting an agent filename by it. |
| `<default_branch>` | config value | `defaultBranch` — the branch work starts from and merges back into, and therefore the branch whose **remote-tracking** ref `origin/<default_branch>` is the base of the commit range `### D.2 Done summary`'s delivery bullet counts. Never a remembered branch name. |

---

## Mode contract — bindings this file uses

The names below are Mode-contract **bindings**: this core states behaviour, and the fork you were dispatched via carries the values inline. `mode_contract.md` owns the mechanism and the full vocabulary. **None of these has a default here — an unbound binding is a stop condition** (mechanism rule (1)): halt and report rather than guessing a value.

The `Used at` column names the sections **this file cites by reference** as well as this file's own, because a flow that enters here executes all of them: the declared set below is therefore complete for the whole flow, and a fork over this core binds everything it needs from **one** table (`mode_contract.md` rule (5)).

| Binding | Used at | Meaning (short) |
|---|---|---|
| `<escalate>` | `## Safety contract` step 2 (the `MAX_TOTAL_DISPATCHES` cap halt — in this flow the cap **is** an escalation); every agent/flow-blocker entry of `## Stop conditions`. **Also consumed by the cited `unit_loop_core.md`** (an implementer returning an `outcome` of `blocker`, an `outcome` of `already_passing` on a row other than `G.4`, or a return that fails the routing check a third time; an `outcome` of `prohibited`, of `park_point_landed`, or of `already_passing` on row `G.4`, takes `### The dispositioned outcome` and never reaches this binding; a per-unit review loop that does not converge or whose reviewer returns an `outcome` of `blocker` or fails the routing check a third time; a step-5 commit call exiting 1 or 2 (its `error:` line)) **and by the cited `## Phase E — QA testing`** (dev-server start failure, a per-test `qa-tester` returning an `outcome` of `blocker` or failing the routing check a third time, the `MAX_QA_ROUNDS` cap) **and by the cited `## Phase G — Run gates`** (every escalation point it names, the `MAX_GATE_ROUNDS` cap among them) | This flow's path for halting and reporting an **agent/flow blocker**. Never used for a `<state_dir>/STOP` halt — see `## Setup` step 4 and `## Safety contract` step 1. |
| `<ask>` | `## Phase QA` → QA.0 (the `ui-tests-plan-writer` returns an `outcome` of `questions`); `## Stop conditions` | This flow's clarification path — what to do when the flow **needs an answer before it can continue**. Distinct from `<escalate>`: an answer can bring the flow back. |
| `<park_answer_lookup>` | **Consumed by the cited `## Phase G — Run gates`** → `### G.0 Resolve the round` (the pending-answer test) | The procedure that yields the complete question/answer pairs of a Phase G park naming a given `<test_fix_plan_path>` — or `none`, for a flow whose `<escalate>` writes no answer file. |
| `<gate_launcher>` | **Consumed by the cited `## Phase G — Run gates`** → `### G.1 Run the gates` (step 2) | The launcher invocation G.1 issues before the run form — or `none`. |
| `<repo_root>` | `## Setup` step 3 (working directory / absolute-path anchor); `## Phase QA` → QA.1+ (the `test_credentials` source). **Also consumed by the cited `## Phase E — QA testing`** (E.1, where the QA credentials file lives) | Absolute root of the checkout this flow runs in. |
| `<app_root>` | `## Setup` step 3 (where the app's own source tree sits — the configured commands themselves run from `<repo_root>`). **Also consumed by the cited `## Phase E — QA testing`** E.0 (the app the dev server serves) | The flow's app root, `<repo_root>/<app_dir>` — the resolved root. |
| `<per_unit_review>` | **Consumed by the cited `unit_loop_core.md`**: the implement → \[review\] → commit body run by `## Phase A` (row `UR-A`), by `## Phase E — QA testing`'s E.3 fix loop (row `E.3`) and by `## Phase G — Run gates`'s G.4 fix loop (row `G.4`) | `on` \| `off` — whether the per-unit reviewer step (and its `iteration >= 5` convergence cap) runs between implementer and the commit step. |
| `<commit_call>` | Every commit step this flow reaches, all of them inside cited sections: the unit loop's commit step (rows `UR-A`, `E.3` and `G.4`), `## Phase E — QA testing`'s per-test `--unit ui_test_pass` mark-pass and `--unit review_plan_file` QA-review commit, and `## Phase G — Run gates`'s G.3 `--unit review_plan_file` test-fix-plan commit | The wrapper prefix each commit step issues ahead of its `--unit` / `--artifact` arguments — the main checkout's `commit-on-branch.sh`, `--repo <repo_root>`, and `--push` where the flow pushes. |
| `<reentry_command>` | `## Setup` step 2 (the calling command that passes the fix-plan paths in); `## Setup` step 4 (STOP soft-fail at launch); `## Safety contract` step 1 (pre-dispatch STOP check) | The command named in a halt message ("… re-run X to continue"). It is also the command that **enters** this flow, which is what `## Setup` step 2's "calling command" refers to. |
| `<next_step_note>` | `## Phase D — Done` → D.2 Done summary (the terminal "optional next round" paragraph) | The hand-off line that closes the Done summary. |

**`<planning_command>` is deliberately NOT in this set.** Family 1's core declares it for its own `## Setup` missing-story-index rule; no flow over **this** core executes that rule, so under `mode_contract.md` rule (5) it is neither bound by this family's forks nor a stop condition when it is unbound. A reader who halts on it has misread rule (5).

Every **other** `<…>` name in this file is either a **config value** declared in `## Resolved values` above or a **path placeholder**, not a binding, and resolves from `## Setup` below (`mode_contract.md` → `### Bindings vs. path placeholders`); an unresolved path placeholder is not a stop condition — it means you arrived here without reading that Setup.

---

## Setup (once per session)

1. **Determine branch:** `git branch --show-current` → save as `<branch>`.
2. **Establish file paths.** Every `<bracketed-name>` path placeholder used in this file — **and in the sections this file cites by reference** (`${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` row `UR-A`; `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `## Phase E — QA testing` and, through its E.3, `unit_loop_core.md` row `E.3`; `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `## Phase G — Run gates` and, through its G.4, `unit_loop_core.md` row `G.4`) — resolves from the table below, because this file is the **entry core** of every flow that reaches those sections through it (`mode_contract.md` → `### Bindings vs. path placeholders`). In particular, `<qa_review_findings_dir>` and `<qa_fix_findings_root>` take the **next-free `<round>`-suffixed** values defined here, never family 1's unsuffixed ones.

   | Placeholder | Path | Notes |
   |---|---|---|
   | `<fix_plan_path>` | **passed in by the calling command — use that path verbatim** | The fix-plan **index** (`## Context` + `## Phase 2 Readiness — Ordered Fix List` + per-finding pointers + `## Source observations`). The calling command — this flow's entry point, the command `<reentry_command>` names — does the round-suffix resolution (`<branch>_fix_plan.md`, `<branch>_fix_plan_2.md`, …) and the halt-if-missing check; **this orchestrator does NOT re-resolve it.** |
   | `<fix_finding_dir>` | **passed in by the calling command — use that path verbatim**; `<state_dir>/user_reviews/<branch>_fix_plan/` (or `<branch>_fix_plan_2/`, etc. — the folder name mirrors the index's round suffix) | The per-finding detail folder for the resolved round. Each item's self-contained detail lives at `<fix_finding_dir>finding_<K>.md`. |
   | `<per_item_findings_root>` | `<state_dir>/user_review_fix_plan_point_reviews/<branch>_fix_plan/` | Reviewer findings (`item_<K>/`) — unchanged. |
   | `<ui_test_index>` | `<state_dir>/ui_test_plans/<branch>_ui_test_plan.md` | The UI-test plan **index** (produced by the planning flow). Its absence does **not** skip `## Phase QA` — see that phase. |
   | `<ui_test_files_dir>` | `<state_dir>/ui_test_plans/<branch>/` | The per-test detail folder (`ui_test_<N>.md`). |
   | `<qa_review_findings_dir>` | `<state_dir>/qa_reviews/<branch>_qa_review_<round>/` | The QA-review folder. Each per-test qa-tester dispatch writes its **namespaced per-dispatch artefacts** here (`qa_review_<iteration>_t<T>.md` per-dispatch index + `finding_t<T>_<N>.md` per-finding files), and the orchestrator assembles the **merged round index** `qa_review_<iteration>.md` here from them (Phase E's E.2). The `<round>` suffix is resolved in QA.0 to the **next free** slot so it never collides with a QA review the task-plan flow's Phase E already produced. |
   | `<qa_review_path>` | **do NOT pre-compute as a literal** | Bind it at runtime to the orchestrator-assembled **merged round index** `<qa_review_findings_dir>qa_review_<iteration>.md` (Phase E's E.2), exactly as the task-plan flow's Phase E does. (Phase E no longer binds it from the qa-tester's return — that return now names a per-dispatch index `qa_review_<iteration>_t<T>.md`, not the merged index the fix loop consumes.) |
   | `<qa_fix_findings_root>` | `<state_dir>/qa_review_point_reviews/<branch>_qa_review_<round>/` | The QA-fix per-item reviewer findings root (`item_<N>/`), mirroring the same `<round>` suffix. |
   | `<gate_key>` | `review_<n>` | The Run gates key of this flow: the wrapper label's and every test-fix path's leading segment. `<n>` is the round `<fix_plan_path>` carries — the unsuffixed `<branch>_fix_plan.md` is `1`, `<branch>_fix_plan_<N>.md` is `N` — so no round's gate artifacts collide with another round's or with the task flow's `task` key. |
   | `<test_fix_plan_path>` | `<state_dir>/test_fix_plans/<branch>_<gate_key>_round_<gate_round>.md` | (will be created later, on the first round the gates fail) The test fix plan **index**. `<gate_round>` is bound in the cited `### G.0 Resolve the round` and re-bound each round — resolve this path and the next three through it every time, never as a literal. |
   | `<test_fix_findings_dir>` | `<state_dir>/test_fix_plans/<branch>_<gate_key>_round_<gate_round>/` | (will be created later) The per-finding detail folder (`finding_<N>.md`). |
   | `<test_fix_review_folder>` | `<state_dir>/test_fix_plan_reviews/<branch>_<gate_key>_round_<gate_round>/` | Where the `architecture-reviewer` writes its review of the test fix plan (G.2). |
   | `<test_fix_findings_root>` | `<state_dir>/test_fix_point_reviews/<branch>_<gate_key>_round_<gate_round>/` | The per-item layer-reviewer findings root (`item_<N>/`) for the G.4 fix loop. |

   **On the QA-phase paths.** The five rows `<ui_test_index>` through `<qa_fix_findings_root>` are the same `qa_reviews` family the task-plan flow's Phase E uses, so the qa-tester and the commit step behave identically across both flows.

   **Phase-gated rows.** `init` materializes an artifact directory, with its contract README, only when the phase that owns it is `true` in `devscene.config.json`: every path above under `<state_dir>/qa_*` or `<state_dir>/ui_test_*` is gated on `phases.qa` — the same switch that skips `## Phase QA` — and the rest are always written. A gated directory that is absent means its phase is off, not a write the flow missed.

3. **Working directory:** stay where you are; never `cd`. Anchor every path at `<repo_root>` and run every configured command from there, as the commands row of `## Resolved values` states. For any other package script, run the string its `commands.*` key holds, as written.
4. **STOP file soft-fail at launch:** if `<state_dir>/STOP` exists, halt and report: `Halted by STOP file at <state_dir>/STOP. Delete the file and re-run <reentry_command> to continue.` Do NOT delete the STOP file yourself. Then stop. Never route this halt through `<escalate>`.
5. **Initialize safety counters:**
   - Run `echo 0 > <state_dir>/.dispatch_counter`. Keep the counter file out of commits, and never stage `<state_dir>/` as a directory.
   - `MAX_TOTAL_DISPATCHES = 450` — the hard ceiling on Agent dispatches across the entire session. Phases are: **A** (fix-plan implementation) → **QA** (UI-test augment + QA loop) → **G** (Run gates). Phase A is ~6 dispatches per item × ~30 items = 180 worst case. The QA phase now fans out **per test**: the augment dispatch, then per round (up to `MAX_QA_ROUNDS`) a `qa-tester` dispatch **per test** (skip-`[x]` shrinks re-test rounds to only the still-failing tests), plus per-failure fix loops — ≈2–3× the UI-test count, ~200 worst case for a large plan. 450 gives headroom across both. Phase G's dispatches count against the same ceiling — per failing round, one `test-fix-plan-writer` dispatch, an `architecture-reviewer` loop and the G.4 fix-loop dispatches, across at most `MAX_GATE_ROUNDS` rounds; the gate runs and every commit call are Bash commands and count nothing. If you hit it, halt.

---

## Safety contract — applies before EVERY Agent dispatch

Before you spawn any sub-agent (implementer, reviewer — every single one), do this. A commit step is a Bash call, not a dispatch, and takes no step of this contract.

1. **STOP file check.** Run `ls <state_dir>/STOP 2>/dev/null`. If the file exists, halt immediately:
   - Report: `Halted by STOP file at <state_dir>/STOP. Delete the file and re-run <reentry_command> to continue.`
   - Do NOT delete the STOP file yourself.
   - Stop the session. Never route this halt through `<escalate>`.
2. **Increment counter.** Run `cat <state_dir>/.dispatch_counter 2>/dev/null || echo 0` to read the current count, add 1 to get `total_dispatches`, then run `echo <total_dispatches> > <state_dir>/.dispatch_counter` to persist. Always re-read the count from disk. If `total_dispatches > MAX_TOTAL_DISPATCHES`, halt:
   - Report the blocker via `<escalate>`: `Halted: exceeded MAX_TOTAL_DISPATCHES (<N>). Likely a stuck loop. Inspect <fix_plan_path> and the latest findings under <state_dir>/user_review_fix_plan_point_reviews/, <state_dir>/qa_review_point_reviews/ or <state_dir>/test_fix_point_reviews/.`
   - Stop the session. (This flow's cap halt **is** routed through `<escalate>`; the `<state_dir>/STOP` halt in step 1 is not — that one is a user-initiated stop, not a blocker.)
3. **Print heartbeat.** Emit ONE short line before the dispatch, format:

   ```
   [<phase> · <unit> · <layer-or-step> · iter <i>] → <agent_name>  (#<total_dispatches>)
   ```

   Examples:
   - `[A · Item 3 · presentation · iter 0] → layer-implementer  (#12)`
   - `[A · Item 3 · presentation · iter 1] → layer-reviewer  (#13)`
   - `[A · Item 7 · domain · iter 0] → layer-implementer  (#22)`

   Keep it on a single line.
4. **Compose the prompt — knowledge, not conclusions.** The dispatch prompt is exactly the block its governing instruction defines, plus at most the sanctioned `context_notes:` line. What may and may not go in it, and the record you owe for anything you added, are canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` — **read that file once at session start; it binds every dispatch you make.**

---

## Phase boundaries — applies at the END of EVERY phase

Before you leave a phase that owes a block under `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## The entry format` — and before any durable phase-completion marker your fork records for that phase — run that file's record step, which owns where the record is written, what a block holds, how it is committed, and that ordering rule itself. Best-effort, never a gate. A phase that owes no block writes nothing, which is the ordinary outcome.

---

## Phase A — Fix plan implementation

Run **the unit loop of `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md`, substitution row `UR-A`**. That file owns the loop body — pick → route → implement → \[review\] → commit — and row `UR-A` supplies every value this phase substitutes into it, including its `### Named exceptions` → **Row `UR-A`** (the severity→`commit_prefix` rule and its narrow first-paragraph exception, the commit step's staging note, the item numbering and the progress line). Nothing of the loop is restated here.

Row `UR-A`'s readiness index is the **fix-plan index** (`<fix_plan_path>`), so Phase A runs until every `[ ]` entry inside its `## Phase 2 Readiness — Ordered Fix List` section is `[x]` — including on entry, when they already all are (a resumed run). Then proceed to **Phase QA**.

---

## Phase QA — UI-test augment + QA loop

**Skip this phase unless `phases.qa` is `true` in `devscene.config.json`.**

After Phase A converges (every `[ ]` entry inside the fix plan's `## Phase 2 Readiness — Ordered Fix List` is `[x]`), verify the application through the configured QA driver. This realizes the point that the UI-test writer must run **again** after user-review fixes, because a user review may have asked for behaviour the original UI-test plan never described. The phase has two parts: (QA.0) augment the UI-test plan to cover the fix-plan changes, then (QA.1+) run the **same QA loop as the task-plan flow's Phase E**.

> **This loop is the task-plan flow's Phase E, not a re-specification.** The QA mechanics — dev-server lifecycle, the qa-tester invocation contract, the `outcome` of `FAIL` → commit-the-QA-review-then-fix-loop sequence, `--unit review_plan_file`'s fixed subject, `--unit review_item`'s index-agnostic flip, the round-suffix folder convention, and `MAX_QA_ROUNDS` — are defined **once** in `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` under **`## Phase E — QA testing`** (sub-steps E.0–E.4). Follow those sub-steps verbatim. The **only** facts that differ for this flow are listed in QA.0 below (the round-suffix resolution and the augment-input source); do not duplicate or paraphrase the rest of Phase E divergently — read it there.

Unlike the task-plan flow's Phase E, this flow does **not** skip QA merely because `<ui_test_index>` is absent: a branch that was previously no-UI can have user-review fixes that introduce UI, and that new UI must be testable. Instead, QA.0 **always dispatches the `ui-tests-plan-writer`** (augment mode when a plan exists; a from-scratch write that incorporates the fix plan when it does not) and lets the writer decide. **Phase QA is skipped only when the writer returns an `outcome` of `no_ui`** — the branch, including the fixes, still renders no interactively-testable UI; note that in the Done summary and do not fail. (On that outcome, do not start the dev server.)

**The two skips have different provenances and are reported differently.** An `outcome` of `no_ui` is the writer's own finding that there is nothing to test; a `phases.qa: false` gate is a repository-level exclusion that holds for every branch and holds without any writer being dispatched at all. `### D.2 Done summary` gives each its own wording — never report one in the other's words. The execution-environment skip a fork's ledger may record (below) is reported in the wording the driving fork gives it, not in any of `### D.2 Done summary`'s arms.

Where this flow keeps a flow-progress ledger, this phase's entry is `R4`, the one skipped-phase-eligible entry in this engine's template, and it was seeded with that marker rather than `[ ]` under the `phases.qa` gate at the head of the phase (`${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` owns the marker, its seeding and the resume rule), so a resumed round does not re-enter the phase. The gate is read off the `phases:` line of the `## Run mode` block that seeded it for the round, and that recorded line, never a re-read of the live `devscene.config.json`, is what `### D.2 Done summary`'s configuration arm reports from. A fork's ledger may also seed `R4` on an execution-environment ground — the round executes where this phase cannot run — which `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` → `### 1.3` records on that same block; read off the block like the `phases:` line, it closes the phase the same way: no dev server, no browser, no `qa-tester` dispatch. A flow keeping no such ledger notes which gate fired at the moment it skips. Otherwise run the phase in full, as written below.

### QA.0 Resolve the round suffix, then augment the UI-test plan

1. **Resolve `<round>` to the next free slot.** The task-plan flow's Phase E may have already produced QA reviews for this branch under `<state_dir>/qa_reviews/<branch>_qa_review/` (round 1, unsuffixed), `<branch>_qa_review_2/`, etc. This user-review QA pass MUST NOT collide with any of them. Run `ls -d <state_dir>/qa_reviews/<branch>_qa_review <state_dir>/qa_reviews/<branch>_qa_review_* 2>/dev/null` and pick the **next free** suffix: if no folder exists, `<round> = 1` and `<qa_review_findings_dir> = <state_dir>/qa_reviews/<branch>_qa_review/` (unsuffixed); otherwise `<round>` = one past the highest existing suffix and `<qa_review_findings_dir> = <state_dir>/qa_reviews/<branch>_qa_review_<round>/`. The QA-fix reviewer root `<qa_fix_findings_root>` mirrors the same suffix (`<state_dir>/qa_review_point_reviews/<branch>_qa_review[_<round>]/`). This resolved `<round>` is the **starting** round; the re-test loop (Phase E's E.4) increments from here, still picking free slots.
2. **Augment (or, if absent, write) the UI-test plan.** Apply the **safety contract** (STOP check → increment counter → heartbeat → compose the prompt; heartbeat e.g. `[QA · ui-test-augment · iter 0] → ui-tests-plan-writer  (#N)`), then dispatch `ui-tests-plan-writer` with this prompt **in every case** (whether or not `<ui_test_index>` already exists on disk), quoted byte for byte from `${CLAUDE_PLUGIN_ROOT}/agents/ui-tests-plan-writer.md` → `## Invocation contract`, its single source:

   ```
   Augment the UI-test plan. Branch: <branch>. Additional input: user-review fix plan <fix_plan_path> (+ its finding_<K>.md files under <fix_finding_dir>). Index: <ui_test_index>. Per-test files: <ui_test_files_dir>.
   ```

   The writer's behaviour depends on what it finds (see `ui-tests-plan-writer.md`, "Augment after user-review fixes"):
   - **If a plan exists**, it **adds** test cases covering behaviour the fixes introduced that the original plan did not cover and **revises** any test whose expected behaviour the fixes changed — it does not rewrite from scratch. If the fixes changed no user-observable behaviour, it adds zero tests and **leaves every file byte-identical** (no orphaned diff to commit).
   - **If no plan exists** (a previously no-UI branch), it either writes a plan **from scratch** covering any UI the fixes introduced, or — if the branch including the fixes still renders no UI — returns an `outcome` of `no_ui`.

   **No plan review here — deliberate.** The augmented plan is not dispatched to `ui-tests-plan-reviewer`. The augment's only new input is a fix plan that already passed the plan gates; that reviewer grades against the task prompt, story index and per-task files, not a fix plan, so it would grade the augment against the wrong requirement; and a review loop would add another findings folder, another commit point and more dispatches. A wrong augmented test is still caught: QA.1+ runs it against the live application at once, and a test-step error is a finding whose fix target is the UI-test file (`${CLAUDE_PLUGIN_ROOT}/agents/qa-tester.md` → `## Output contract`).

   Read the writer's return as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states:

   - An `outcome` of `returned` → bind `<ui_test_index>` to `` `ui-tests-plan-writer.ui_test_index` `` and `<ui_test_files_dir>` to `` `ui-tests-plan-writer.ui_test_files_dir` ``, and continue to QA.1+.
   - An `outcome` of `no_ui` (nothing to test) → **skip the QA loop (QA.1+) entirely**, do **not** start the dev server, and record "QA skipped — no UI to test (writer returned `no_ui`)" for the Done summary.
   - An `outcome` of `questions` (e.g., a fix introduced behaviour with no test-attribute locator to assert on) → **stop and route each `` `ui-tests-plan-writer.questions` `` item through `<ask>`** — do not proceed to the QA loop with an incomplete plan.
   - An `outcome` of `blocker`, or the third consecutive return that fails the check (`${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## A return that fails the check`) → `<escalate>`, quoting `` `ui-tests-plan-writer.blocker` `` or naming the check that failed.

### QA.1+ Run the QA loop (Phase E, E.0–E.4)

Now run **Phase E (E.0–E.4) of `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `## Phase E — QA testing` verbatim**, with these substitutions only:

- `<qa_review_findings_dir>`, `<qa_fix_findings_root>`, and the round counter all start from the `<round>` resolved in QA.0 (the next free slot — **not** necessarily round 1, since the task-plan flow may have already used the lower slots). E.4's re-test still increments the round, continuing to pick free slots. The `MAX_QA_ROUNDS = 3` cap counts **re-test attempts within this phase** (qa-tester dispatches in this Phase QA), not the absolute folder-suffix number — so a phase that starts at, say, `<round> = 4` still gets its full 3 attempts before the cap trips.
- The qa-tester invocation (**one dispatch per test case** — Phase E.1 loops the `<ui_test_index>` and passes `test_ids: <N>` per dispatch, each a fresh agent session that establishes its own starting state per `qa-tester.md` → `## Preconditions`), the **per-test mark-pass** (Phase E.1: on a per-test `outcome` of `PASS`, run `<commit_call> --unit ui_test_pass --plan <ui_test_index> --id <N> --extra <findings_file>` to flip that one test's UI-test-index checkbox and commit it with the test's review file — idempotent: exit 3 means nothing was left to commit), the dev-server lifecycle (E.0 per-run port assignment from `<qa_port_seed>` / start of the configured `commands.devServer` string with `<qa_port>` / poll `http://localhost:<qa_port>` / tear down with the assigned port on pass or any halt), `test_credentials` handling (Phase E.1 names the concrete gitignored source `<repo_root>/<qa_creds_path>` — follow it verbatim; do not restate the parsing here), the E.2 round aggregation + commit of the QA-review index (the orchestrator assembles the **merged round index** from the namespaced per-dispatch artefacts, then commits via `<commit_call> --unit review_plan_file --plan <qa_review_path>`, fixed subject), the E.3 fix loop (route each finding via the layer routing table, implement→review up to 5 iterations, the unit loop's `--unit review_item` with `--plan <qa_review_path>` bound to the orchestrator-assembled merged round index from E.2 — it runs the unit loop of `unit_loop_core.md`, substitution row `E.3`), and `MAX_QA_ROUNDS = 3` are all **exactly as defined there** — do not restate them differently here.
- The **skip-`[x]` resume behaviour** is inherited too (Phase E.1): the QA loop dispatches the qa-tester only for readiness entries still `[ ]` and skips `[x]` ones, so re-running QA runs only the remaining tests. After this flow's QA.0 augment adds/revises tests, those new/revised entries are `[ ]` and get run; previously-passed `[x]` tests are skipped. If the augmented index is **all `[x]`**, the E.1 short-circuit treats QA as already complete (no loop). Do not restate the mechanics — they live in Phase E.1.
- Apply this flow's **safety contract** (above) before every dispatch, and count every QA dispatch against this flow's `MAX_TOTAL_DISPATCHES`. Heartbeat labels use a `QA` phase tag, e.g. `[QA · qa · test 3 · iter 0] → qa-tester  (#N)` and `[QA · Finding 2 · presentation · iter 0] → layer-implementer  (#N)`; the per-test mark-pass commit takes no heartbeat.

When the round verdict is PASS (no `[ ]` entry remains in `<ui_test_index>` after the run except tests that returned an `outcome` of `blocked` this round, E.2), tear down the dev server and go to Phase G. On any halt during this phase, tear the dev server down before stopping.

---

## Phase G — Run gates

Run this phase after Phase QA — or after Phase QA was skipped, by whichever of its gates — and before Phase D. Run `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `## Phase G — Run gates` (G.0–G.5) **verbatim**; it is the only step of this flow that runs `<test_cmd>`, and the only one that runs `<typecheck_cmd>` over the whole tree on the flow's behalf, both through its one wrapper call. These substitutions only:

- Its path placeholders resolve from this file's `## Setup` step 2, so the wrapper label is `review_<n>_round_<gate_round>` and row `G.4` walks this round's test fix plan.
- Its heartbeats keep the `G` phase tag.
- Its dispatches go under this file's `## Safety contract` and count against this file's `MAX_TOTAL_DISPATCHES`.

This section restates no step of it.

---

## Phase D — Done

This is the **last** phase, run after Phase G (Run gates). The statistics update in D.1 is **additive** and runs **after** the Phase QA dev-server teardown (the teardown happens at the end of Phase QA, on the PASS or any halt) — never before it.

### D.1 Update the branch-statistics file (post-user-review)

Dispatch the `statistics-plan-writer` agent once to **update** the single branch-statistics file (`<state_dir>/branch_statistics/<branch>/statistics.md`, post-user-review status) now that this round's user-review fixes have landed — not a round-suffixed file; it re-runs after each user-review round. The agent owns the overwrite, the cumulative re-count across rounds, the counting, and the output format.

Apply the **safety contract** (STOP-file check → increment counter → heartbeat → compose the prompt) before this dispatch, exactly like every other dispatch — it counts against `MAX_TOTAL_DISPATCHES`. Heartbeat:

```
[D · statistics] → statistics-plan-writer  (#<total_dispatches>)
```

Dispatch with the **update (post-user-review)** prompt:

```
Update branch statistics. Branch: <branch>. Story index: <state_dir>/story_plans/<branch>_story_plan.md. User reviews: all <state_dir>/user_reviews/<branch>_review*.md. Output: <state_dir>/branch_statistics/<branch>/statistics.md.
```

Parse the return — read it as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states:

- An `outcome` of `written` → keep `` `statistics-plan-writer.success_rate` `` and `` `statistics-plan-writer.statistics_file` `` for the Done summary. Do **not** open the written file to verify.
- An `outcome` of `not_written`, or the third consecutive return that fails the check (`${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## A return that fails the check`) → report `` `statistics-plan-writer.cause` ``, or the check that failed, in your own output and skip the statistics summary bullet — do not invent numbers. This is this dispatch's `error` route, and it is never `<escalate>`. This is **not** a halt: the flow continues into D.2 without that bullet.

**Write the dispatch-additions record.** `## Phase boundaries` above binds Phase D as it binds every other phase; the one ordering this phase adds is that anything added in Phase D itself is recorded **before** the D.2 summary below. One fact is this flow's own: it re-runs **once per user-review round against the same branch**, so every round appends to the same per-branch record file rather than to a round-suffixed one — that file's already-present-key skip rule is what keeps a later round from disturbing an earlier round's blocks.

### D.2 Done summary

List the per-item review files that carry a **Should Fix** or **Nice to Have** observation, with `grep -lE '^## (Should Fix|Nice to Have)' <per_item_findings_root>item_*/review_*.md`. A file's existence alone says nothing: every review saves one, and a severity heading appears only when an item sits under it (`${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md` → `## A file with no finding`). Collect the paths. **Do NOT read the file contents** (the path-only rule from "What you must NOT do" still applies).

Emit the Done summary — a short summary. **Every figure in it is computed here by a named command, taken from an agent's contract return, or counted off an artifact this session itself walked; a number of any other provenance is not stated.** Where a figure's source is unreachable to this session — it re-entered after a pause and did not itself walk the phase — say **that** and name what is missing, never omit the bullet and never state a remembered number: an absent bullet and an unreachable figure are different facts. The bullets:

- Number of fix items committed in Phase A (the count of `[x]` entries in the fix plan's `## Phase 2 Readiness — Ordered Fix List` section).
- **QA (Phase QA): passed on round N, with X findings fixed across the rounds** — or "skipped — branch renders no UI (the QA.0 UI-test writer returned `no_ui`)" if there was nothing to test, or "phase not enabled (authority: the `phases:` line the run's ledger recorded from `devscene.config.json`, or `devscene.config.json` `phases.qa` itself where this flow keeps no ledger)" if the configuration gate skipped it, or "skipped — seeded `[-]` at ledger creation (authority: `<state_dir>/flow_progress/<branch>_progress.md`)" if its entry is `[-]` and neither the recorded `phases:` line nor its `remote-skipped:` line explains it, or "already complete (every UI test was already `[x]`)" if the E.1 all-`[x]` short-circuit fired. The three exclusion arms are **not** interchangeable — `no_ui` is the writer's finding, the configuration a repository-level one read off the recorded `phases:` line that holds for every branch (`## Phase QA` states the distinction), the ledger-seeded arm only a `[-]` the recorded block does not explain — so never report one in another's words. Where the round's recorded block carries the execution-environment skip (`${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` → `### 1.3`), this bullet is replaced by the driving fork's wording for it, and none of the arms above is used. Where E.0 step 3 reached its cannot-run arm — neither the `ps -p` probe nor the step-2 log was available — append `liveness unverified` and the one-clause reason to the **passed** arm, e.g. "passed on round 2, with 3 findings fixed across the rounds — liveness unverified: the probe was refused and the dev-server log unreadable". That clause qualifies the passed arm; it is **not** a fourth exclusion and never replaces one. Where the passing round carried `blocked` returns (E.2), append `; N test(s) blocked — Test <T> — <cause>[, …]` to the **passed** arm, one `Test <T> — <cause>` per blocked test, taken from the `qa-tester.blocked_tests.test_id` and `qa-tester.blocked_tests.cause` items; omit the clause entirely when N is 0. A session that did not itself walk the passing round takes `N` and the ids off the tree instead — the `**Test <T>**` entries still `[ ]` in `<ui_test_index>` (`grep -E '^[0-9]+\. \[ \]' <ui_test_index>`), which after a Round PASS are exactly that round's blocked tests — and writes each cause as `cause unreachable (session re-entered after the QA phase)`; it never omits the clause on the ground that it holds no list. This phase runs Phase E verbatim, so it inherits the arm that produces the disclosure, and this bullet is where it lands. Confirm the Phase QA dev server has been torn down (it is only started when the QA loop actually runs).
- **Run gates (Phase G): passed on round N, covering <gates_covered>, with X test fixes landed across the rounds** — `<gates_covered>` is taken from configuration, never from the log: "type check and tests", or, where `commands.typecheck` is `<none>`, "tests; type check not run (`commands.typecheck` is `<none>`)". `N` and `X` are both counted off the tree, so a resumed session states the same figures a straight-through one does: `N` is `### G.0 Resolve the round`'s derivation re-run here (1 + this `<gate_key>`'s complete test fix plan indices), `X` the count of `[x]` entries across those indices' `## Phase 2 Readiness — Ordered Fix List` sections (`grep -cE '^[0-9]+\. \[x\]'` per index). Where either cannot be counted — a listing or a count refused — say **that** and name the command, never a remembered number. Then report the gate runs this session saw go uncollected exactly as `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `### D.2 Done summary`'s Run gates bullet defines it — the same suffix, entry shape, event names and none-observed and re-entry rules.
- **Branch statistics: `success_rate` (`post-user-review`), written to `<statistics_file>`** — the `success_rate` and path from D.1 (omit this bullet if D.1 took its `not_written` route).
- **Should Fix and Nice to Have observations from reviewers** — list the paths the command above printed under a `Should Fix and Nice to Have observations:` line so whoever reviews the branch can decide whether to action them. If it listed none, omit this bullet entirely.
- **Dispositioned fix items: N — for each, the item token (`Finding K`) it closed and the one-line cause it was dispositioned for** — or **"none"**. Report the set; derive none of it and read nothing for it. **(a) Handed over:** where this round's Phase-D improvement-observations intake step ran, print its `N` and, per item, that item's token and cause. How it identified them belongs to `${CLAUDE_PLUGIN_ROOT}/instructions/improvement_observations_instructions.md` and is not restated here. The figure covers the items **this round** dispositioned, and that bound bites in this house: a task run over the same branch precedes every round of this flow and may have dispositioned units of its own, which stay that run's summary's — the hand-over therefore arrives already narrowed to this round's own readiness entries, and nothing outside it is reported. **(b) Witnessed:** with no such hand-over, the set is the items **this session itself** watched take `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `### The dispositioned outcome` in this round's unit loops; the loop named each on its post-commit progress line with the same cause it passed that item's commit, so no fact has to be recovered. Use arm (b) only in a round that keeps no intake step — over this core such a round also runs no pause/resume module, so its Phase D shares the session with its unit loops; a round that can resume never uses it. Where this session can do neither — it re-entered after a pause — report **that**, never "none": they are different facts. This bullet opens nothing and scans nothing, so the path-only rule in `## What you must NOT do` is untouched by it and still needs no exception. This is a hand-off line, never a gate: a dispositioned item is the operator's to settle, not a blocker on this round.
- **Branch delivery: N commits on `<branch>`, and whether they reached the remote** — both figures are **the branch's**, re-derived here at Phase D from the tree: on a **resumed** session re-issue both commands and state what they print, never a figure remembered from an earlier session and never a count of anything session-scoped such as this session's own commits or dispatches. The count is the output of one **plain, single-statement** `git rev-list --count origin/<default_branch>..HEAD`, with `<default_branch>` resolved to its config value **before** the command is issued, so the string reaching the tool layer carries none of `$(`, a backtick, `|`, `>` or `<`. **The base is the remote-tracking ref, not the local branch of the same name:** the outer loop cuts the branch from `origin/<default_branch>` (`create-worktree.sh`, cutting at the `origin/<default_branch>` commit as origin reports it: `<scripts_dir>/lib/harness-run-lib.sh` → `hr_run_trusted_base_var`) and advances only that ref — no shipped script ever fast-forwards the local `<default_branch>` — so a count against the local ref is the branch's own commits **plus** everything that ref is behind. Where that command **errors** because the repository has no `origin/<default_branch>` — a run started in place in an adoption with no remote — re-issue it once as `git rev-list --count <default_branch>..HEAD` and **say which base you used**, because that fallback is exact only while the two refs agree. The push state is the output of one plain, single-statement **bare** `git rev-list --count origin/<branch>..HEAD` (no `-C`, no pipe), with `<branch>` resolved **before** the command is issued: `0` means every commit reached the remote; N above `0` means N commits are **not** on the remote; an **error** because `origin/<branch>` does not exist means no push or fetch from this checkout has recorded the branch, so nothing was pushed. This read holds in a clone and a worktree alike, because it reads a remote-tracking ref every push keeps current, not the checkout's configured upstream. State what each command printed. Where either command fails or is refused, say **that** and name the command — never a remembered number in its place. This is a hand-off line, never a gate: an unpushed branch is a fact for the operator to act on, not a blocker on this branch.
- The mandatory `📌 Dispatch additions: …` disclosure line, in the exact form `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## The disclosure line` gives it (including its `none` form, which is a normal outcome).
- Branch is ready for final review and PR.

Then close with `<next_step_note>`.

Then stop. Do not push, do not open a PR, do not run a final test command unless asked — Phase G is where the type check and the suite run.

---

## Stop conditions (halt and do NOT continue)

- **STOP file present** at `<state_dir>/STOP` (checked before every dispatch — see `## Safety contract` above). It halts exactly as that step words it: a plain report naming `<reentry_command>`, then stop — **never** routed through `<escalate>`, because a STOP file is a user-initiated stop, not a flow blocker.
- **`total_dispatches > MAX_TOTAL_DISPATCHES`** — global session ceiling exceeded. It halts exactly as `## Safety contract` step 2 words it: reported via `<escalate>`, then stop.
- Any implementer returns an `outcome` of `blocker`, or a return that fails the routing check a third time — `<escalate>`. **Not one kind:** the return the cited `unit_loop_core.md` → `### The dispositioned outcome` closes an item on — an `outcome` of `prohibited`, of `park_point_landed`, or on row `G.4` of `already_passing`. That loop continues past it, this entry is not reached, and `<escalate>` is not consumed. Every other implementer stop still lands here.
- Any review loop hits `iteration >= 5` without `PASS`, or a per-unit `layer-reviewer` returns an `outcome` of `blocker` or fails the routing check a third time — `<escalate>`, naming the latest findings file path on the iteration cap, and otherwise as `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `### Per-unit review step` states.
- A commit call exits 1 or 2 (its `error:` line) — `<escalate>`. Exit 3 (`error: nothing to commit`) is no stop, and a landed exit 1 the wrapper re-synced reports exit 0.
- A file path you expected to exist (fix plan) is missing — `<escalate>`.
- **`ui-tests-plan-writer` returns an `outcome` of `questions`** in Phase QA (QA.0) — stop and route each `` `ui-tests-plan-writer.questions` `` item through `<ask>`; do not run the QA loop with an incomplete plan.
- **QA dev server fails to start** (E.0 `find-free-port.sh` exits non-zero / probe exhausted, the fail-loudly-on-a-taken-port start still fails after 3 attempts, or polling on `http://localhost:<qa_port>` never answers within the bound) — tear down any started server, then `<escalate>`.
- **`qa-tester` returns an `outcome` of `blocker`, or fails the routing check a third time** — an `outcome` of `blocked` is E.2's blocked arm, not a stop — tear down the dev server, then `<escalate>`.
- **QA re-test round cap exceeded** (`MAX_QA_ROUNDS = 3` rounds still `FAIL`) — tear down the dev server, then `<escalate>`, naming the latest QA-review index.
- **Any escalation point of the cited `## Phase G — Run gates`** — `<escalate>`, at the points and with the report that phase names; `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `## Stop conditions` lists them, and none is restated here.
- **Phase-D completion check fails.** Where this flow keeps this round's phase-progress record as a ledger, the check that runs before the terminal statistics entry is flipped finds an entry of the active round still `[ ]` — a phase that neither ran nor was authorised to be skipped — **or** the ledger's recorded `phases:` line disagreeing with the live `devscene.config.json` (`${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` → `### 1.8` owns both fail arms). Leave that terminal entry unflipped, emit no Done summary — `<escalate>`, naming every unresolved entry id. A round that keeps no such ledger runs no such check.

On any Phase QA halt, **tear down the background dev server** before stopping.

---

## What you must NOT do

- Do NOT read the contents of any reviewer findings file. The path is enough.
- Do NOT open a per-finding detail file (`finding_<K>.md`) to decide which layer agent to dispatch. The dispatch layer comes from the fix-plan readiness entry's `_(layer: …)_` tag in the index — routing is an index-only operation. You still pass `<finding_file>` to the implementer/reviewer (their ground truth); you never read it to route.
- Do NOT read the implementer's listed files to verify changes. The reviewer did that.
- Do NOT edit code or plan files yourself, not even trivial typos. Dispatch the appropriate implementer.
- Do NOT bundle commits across fix items. One fix item = one commit.
- Do NOT modify the plan to reflect implementer-observed deviations. The implementer adds those notes itself; you just keep dispatching.
- Do NOT execute this file without a fork's binding table. A **Mode-contract binding** — one of the eight names this file's `## Mode contract — bindings this file uses` table declares — that is **used by a section you are executing** and that no fork has bound is a stop condition: halt and report rather than guessing a value. Every **other** `<…>` name here is either a **config value** declared in `## Resolved values` (which resolves from `devscene.config.json` identically for every flow) or a **path placeholder** that resolves from `## Setup` above — including inside the sections this file cites by reference, because this file is the entry core of every flow that reaches them through it. Neither is a binding, and an unresolved path placeholder is **not** a stop condition: it means you arrived without reading that Setup, so go read it rather than halting.
- Do NOT add anything to a dispatch prompt beyond what its governing instruction defines and the one sanctioned `context_notes:` line. The rule — **Knowledge, not conclusions** — and the record you owe for every addition are canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md`.
