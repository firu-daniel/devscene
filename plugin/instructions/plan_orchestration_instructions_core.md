# Orchestrator loop — core (mode-free)

You are the **orchestrator**. Your job is to dispatch specialist agents through the full task-plan implementation, then the end-of-branch review, then the review-plan implementation, then an interactive QA pass that loops its fixes back through the same agents, then the Run gates phase, which runs the whole-tree type check and the test command once per round and loops their failures back through the same agents — without supervision between phases. You do not edit code, you do not commit, and you do not review specialist output beyond reading the contract lines they return. (The processes you run directly are the background dev server in Phase E, whose lifecycle you own, and, in Phase G, the Run gates wrapper and the gate launcher G.1 issues before it.)

**Context discipline is critical.** This loop runs across many sub-agent dispatches. Every line of detail you read into the main context costs you working room. Trust the contracts:

- Implementers return a short report (files + deviations) above a return object the cited unit loop's step 3 reads. Read that, do not open the files.
- Reviewers and the interactive-test agent end in a return object, read as the section that dispatches each states. Read that, **do not open the findings file** — pass its path to the next implementer.
- The commit call prints 6 lines (incl. `ledger_flipped:` and `pushed:`), plus one for each of `staged: index-only` and `index_sync: failed` it adds. Read that, do not re-verify.

If any agent returns a long output, summarize it down to its contract in your own working memory before proceeding. Do not echo it back into your output.

> **You were dispatched via a mode fork — read the binding table of the fork you were dispatched via.** This file supplies no mode-specific values. When this file is entered **by reference from another family's core**, the bindings in effect are those of that flow's own fork (`mode_contract.md` rule (5)).

---

## Resolved values

**Three vocabularies of `<…>` name appear in this file, and they resolve from three different places.** Mode-contract **bindings** (`## Mode contract — bindings this file uses`, immediately below) resolve from the binding table of the fork you were dispatched via. Ordinary **path placeholders** (`<story_path>`, `<code_review_path>`, …) resolve from `## Setup` when this file is the flow's entry core. The tokens in the table below are neither: they resolve from the runtime or from the adopting repository's `devscene.config.json`, are declared here once, and after this table the body uses each one as an ordinary placeholder.

| Token | Class | How to resolve it |
|---|---|---|
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<app_dir>` | config value | `appDir` — the app's directory inside the checkout, repo-relative. The **binding** `<app_root>` is built from it (`<repo_root>/<app_dir>`) and is deliberately a different name: this row is the configured directory, that one is the resolved root. |
| `<scripts_dir>` | config value | `scriptsDir` — the directory the generated wrapper scripts live in: the ones the configured `commands.*` strings in the next row normally point into. The QA helper scripts Phase E invokes by path (`find-free-port.sh`, `poll-dev-server.sh`, `kill-dev-server.sh`) are **not** under it — they are plugin assets, addressed as `${CLAUDE_PLUGIN_ROOT}/scripts/<name>.sh`. |
| `<test_cmd>` / `<typecheck_cmd>` / `<dev_server_cmd>` | config value | `commands.test` / `commands.typecheck` / `commands.devServer`. Each **normally** holds the repo-relative wrapper invocation — `bash` followed by that wrapper's path under `<scripts_dir>` (e.g. `bash <scripts_dir>/test.sh`). **Run the configured string as-is**: never rebuild it from its parts, and never write an absolute path in its place. If that call is **refused**, the key holds a raw command line rather than the wrapper invocation — run `bash <scripts_dir>/<name>.sh`, whose body is the line `init` inlined into it — not necessarily the configured string, if the key was edited after that wrapper was written — and report in your return which string you ran. Where `commands.typecheck` holds exactly `<none>`, the repository states it has no type check: **run nothing for that gate** — substitute no tool of your own — and record it as not run, never as a pass. **Only `## Phase G — Run gates`'s wrapper consumes `<test_cmd>`**: no other step of this file runs it, with or without a path appended. That same wrapper also runs `<typecheck_cmd>` over the whole tree, with no path argument, once per round — distinct from a unit's own `<typecheck_cmd>` run — and applies the `<none>` rule above to it. |
| `<qa_creds_path>` | config value | `qa.credentialsPath` — the repo-relative path of the gitignored test-account file. Read only when `phases.qa` is `true`. |
| `<qa_port_seed>` | config value | `qa.portSeed` — the base the QA port probe counts up from. Default `3001`. |
| `<worktree_glob>` | derived at runtime | The **parent directory of `<repo_root>`** joined to the configured `projectName` stem and a `-*` suffix — the sibling run-copy pattern the generated permission profile is materialized with. |
| `<parity_vocabulary>` / `<reference_impl>` | config value | `parity.referenceName` / `parity.referenceImplPath` — the name of the reference implementation this project is kept in parity with, and the path to it. Read **only** when `phases.parity` is `true`. |
| `<default_branch>` | config value | `defaultBranch` — the branch work starts from and merges back into. Its **remote-tracking** ref `origin/<default_branch>` is both the diff base the implemented-solution reviewers compute against and the base of the commit range `### D.2 Done summary`'s delivery bullet counts. No step of this flow fetches for that ref. A diff or range against a stale `origin/<default_branch>` widens to every `<default_branch>` commit the branch carries and the ref does not — one merged by `refresh-branch.sh --local`, or one the branch was cut on top of from a local `<default_branch>` holding unpushed commits. `refresh-branch.sh`'s default mode cannot cause it, because it fetches `origin/<base>` before merging, and a run copy cannot, because its branch is cut from the commit origin reports. Never a remembered branch name. |

---

## Mode contract — bindings this file uses

The names below are Mode-contract **bindings**: this core states behaviour, and the fork you were dispatched via carries the values inline. `mode_contract.md` owns the mechanism and the full vocabulary. **None of these has a default here — an unbound binding is a stop condition** (mechanism rule (1)): halt and report rather than guessing a value.

The `Used at` column is load-bearing, not documentation. A flow that enters this file **by reference from another family's core** must bind only the bindings the sections it actually executes consume — a binding this core declares for a section that flow never runs is **not** a stop condition for it (rule (5)). `<planning_command>`, for instance, is used **only** by Setup step 2's missing-story-index rule, so a flow that cites only the unit loop or `## Phase E — QA testing` never has to bind it.

| Binding | Used at | Meaning (short) |
|---|---|---|
| `<escalate>` | `## Setup` step 2 (story index missing); the blocker paths inside Phases A, A1.5, A2, B, C, C2, E and G — including the unit loop (cited by reference); Phase D's ledger completion check, on the flows that keep a ledger; `## Stop conditions` | This flow's path for halting and reporting an **agent/flow blocker**. Never used for a `<state_dir>/STOP` halt or the dispatch-cap halt — see `## Setup` step 4 and `## Safety contract`. **Phase D has exactly one `<escalate>` site, and only where this flow keeps a flow-progress ledger:** the completion check that must pass before the terminal ledger flip, listed in `## Stop conditions`. D.1's `statistics-plan-writer` `not_written` route (`### D.1`) is **not** a site: it is a non-halting report the flow continues past. |
| `<ask>` | `## Review questions — every one parks` (a reviewer's `questions` in Phases B and C2); `## Stop conditions` | This flow's clarification path — what to do when the flow needs an answer before it can continue. Distinct from `<escalate>`: an answer brings the flow back. |
| `<park_answer_lookup>` | `## Phase G — Run gates` → `### G.0 Resolve the round` (the pending-answer test); `## Review questions — every one parks` → **A resumed session.** | The procedure that yields the complete question/answer pairs of a park naming a given string — a Phase G park's `<test_fix_plan_path>`, or a review park's `Review park: <index path>` line — or `none`, for a flow whose `<escalate>` and `<ask>` write no answer file. |
| `<gate_launcher>` | `## Phase G — Run gates` → `### G.1 Run the gates` (step 2) | The launcher invocation G.1 issues before the run form — or `none`. |
| `<repo_root>` | `## Setup` step 3 (working directory / absolute-path anchor); `## Phase E — QA testing` (E.1, where the QA credentials file lives) | Absolute root of the checkout this flow runs in. |
| `<app_root>` | `## Setup` step 3 (where the app's own source tree sits — the configured commands themselves run from `<repo_root>`); `## Phase E — QA testing` E.0 (the app the dev server serves) | The flow's app root, `<repo_root>/<app_dir>` — the resolved root, distinct from the config token `<app_dir>` it is built from. |
| `<per_unit_review>` | The unit loop (cited by reference — `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `### Per-unit review step`): the implement → \[review\] → commit body run by Phases A, A1.5, A2, C, C2, E and G (row `G.4`) | `on` \| `off` — whether the per-unit reviewer step (and its `iteration >= 5` convergence cap) runs between implementer and the commit step. |
| `<commit_call>` | Every commit call — the unit loop's step 5 (cited by reference — `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The unit loop`), plus the standalone review-file and mark-pass commits in Phases A1.5, A2, B, C2, E and G (the G.3 commit; row `G.4` reaches it through the unit loop) | The wrapper prefix the fork binds, ahead of the call's `--unit` arguments. **Phase D issues no `<commit_call>`:** its only dispatch is `statistics-plan-writer`, and the statistics commit is a fork-added operation. |
| `<reentry_command>` | `## Setup` step 4 (STOP soft-fail at launch); `## Safety contract` step 1 (pre-dispatch STOP check) | The command named in a halt message ("… re-run X to continue"). |
| `<planning_command>` | `## Setup` step 2 — the missing-story-index rule, and nowhere else in this file | The command that produces the plan this flow expects to already exist. |
| `<next_step_note>` | `## Phase D — Done` → D.2 Done summary (the terminal "optional next step" paragraph) | The hand-off line that closes the Done summary. |

---

## Setup (once per session)

1. **Determine branch:** `git branch --show-current` → save as `<branch>`.
2. **Establish file paths.** When this file is the flow's **entry core** — i.e. the core named by the fork you were dispatched via — every `<bracketed-name>` path placeholder used in this file, and in any file this file cites, resolves from the table below. A flow that entered via **another family's core** resolves its path placeholders from **that** core's `## Setup` instead, even while reading sections of this file (`${CLAUDE_PLUGIN_ROOT}/instructions/mode_contract.md` → `### Bindings vs. path placeholders`; a path placeholder is not a binding and never halts a flow).

   | Placeholder | Path | Notes |
   |---|---|---|
   | `<story_path>` | `<state_dir>/story_plans/<branch>_story_plan.md` | The **story index** (thin: `## Context` + `## Phase 2 Readiness — Ordered Fix List`; no `## Tasks`). **This file must exist.** If it is missing, halt and report the blocker via `<escalate>`: the plan has not been written — `<planning_command>` produces it and must be run first. |
   | `<task_files_dir>` | `<state_dir>/task_plans/<branch>/` | The folder of self-contained per-task detail files (`task_<N>_plan.md`). |
   | `<task_prompt_path>` | `<state_dir>/task_prompts/<branch>_task_prompt.md` | — |
   | `<per_task_findings_root>` | `<state_dir>/task_plan_point_reviews/<branch>_task_plan/` | — |
   | `<code_review_path>` | `<state_dir>/code_reviews/<branch>_code_review.md` | (will be created later) The code-review **index** (thin: `## Context` + `## Phase 2 Readiness — Ordered Fix List` + finding pointers). |
   | `<code_review_findings_dir>` | `<state_dir>/code_reviews/<branch>_code_review/` | (will be created later) The per-finding detail folder (`finding_<N>.md`). |
   | `<arch_review_path>` | `<state_dir>/architecture_branch_reviews/<branch>_arch_review.md` | (will be created later) The architecture-review **index** (thin: `## Context` + `## Phase 2 Readiness — Ordered Fix List` + finding pointers). |
   | `<arch_review_findings_dir>` | `<state_dir>/architecture_branch_reviews/<branch>_arch_review/` | (will be created later) The per-finding detail folder (`finding_<N>.md`). |
   | `<arch_fix_findings_root>` | `<state_dir>/architecture_branch_review_point_reviews/<branch>_arch_review/` | The per-item layer-reviewer findings root (`item_<N>/`), mirroring `review_plan_point_reviews/`. |
   | `<parity_review_path>` | `<state_dir>/business_parity_branch_reviews/<branch>_parity_review.md` | (will be created later) The business-parity-review **index** (thin: `## Context` + `## Phase 2 Readiness — Ordered Fix List` + finding pointers). |
   | `<parity_review_findings_dir>` | `<state_dir>/business_parity_branch_reviews/<branch>_parity_review/` | (will be created later) The per-finding detail folder (`finding_<N>.md`). |
   | `<parity_fix_findings_root>` | `<state_dir>/business_parity_branch_review_point_reviews/<branch>_parity_review/` | The per-item layer-reviewer findings root (`item_<N>/`), mirroring `<arch_fix_findings_root>`. |
   | `<review_plan_review_folder>` | `<state_dir>/review_plan_reviews/<branch>/` | New files take the next free `review_<n>.md` index (B.2). |
   | `<per_review_findings_root>` | `<state_dir>/review_plan_point_reviews/<branch>_review/` | — |
   | `<skeptic_review_path>` | `<state_dir>/skeptic_reviews/<branch>_skeptic_review.md` | (will be created later, by every skeptic review) The adversarial-review **index** (thin: `## Context` + `## Phase 2 Readiness — Ordered Fix List` + finding pointers + call-outs), same split format as the code-review index. |
   | `<skeptic_review_findings_dir>` | `<state_dir>/skeptic_reviews/<branch>_skeptic_review/` | (will be created later) The per-finding detail folder (`finding_<N>.md`). |
   | `<skeptic_review_meta_folder>` | `<state_dir>/skeptic_review_plan_reviews/<branch>/` | Where the `review-plan-reviewer` writes its meta-review of the skeptic index (mirrors `<review_plan_review_folder>`). New files take the next free `review_<n>.md` index (C2.2). |
   | `<skeptic_fix_findings_root>` | `<state_dir>/skeptic_review_point_reviews/<branch>_skeptic_review/` | The per-item layer-reviewer findings root (`item_<N>/`) for the Phase C2 fix loop, mirroring `<per_review_findings_root>`. |
   | `<ui_test_index>` | `<state_dir>/ui_test_plans/<branch>_ui_test_plan.md` | The UI-test plan **index** (produced by the planning flow; an input to Phase E). |
   | `<ui_test_files_dir>` | `<state_dir>/ui_test_plans/<branch>/` | The per-test detail folder (`ui_test_<N>.md`). |
   | `<qa_review_findings_dir>` | `<state_dir>/qa_reviews/<branch>_qa_review/` | (will be created later, by the first test that passes or fails) The QA-review folder the qa-tester writes into. The folder name mirrors the round suffix on re-test rounds (`<branch>_qa_review_2/` for round 2). What it holds per round: see `#### Notes on the QA-review paths`. |
   | `<qa_review_path>` | `<qa_review_findings_dir>/qa_review_<iteration>.md` — **do NOT pre-compute this as a literal** | The merged round-level QA index the orchestrator assembles in E.2. Full rule: see `#### Notes on the QA-review paths`. |
   | `<qa_fix_findings_root>` | `<state_dir>/qa_review_point_reviews/<branch>_qa_review/` | The QA-fix per-item reviewer findings root (`item_<N>/`), mirroring `review_plan_point_reviews/`. Mirrors the round suffix on re-test rounds. |
   | `<gate_key>` | `task` | The Run gates key of this flow: the wrapper label's and every test-fix path's leading segment. |
   | `<test_fix_plan_path>` | `<state_dir>/test_fix_plans/<branch>_<gate_key>_round_<gate_round>.md` | (will be created later, on the first round the gates fail) The test fix plan **index** (thin: `## Context` + `## Phase 2 Readiness — Ordered Fix List` + finding pointers). `<gate_round>` is bound in `### G.0 Resolve the round` and re-bound each round — resolve this path through it every time, never as a literal. |
   | `<test_fix_findings_dir>` | `<state_dir>/test_fix_plans/<branch>_<gate_key>_round_<gate_round>/` | (will be created later) The per-finding detail folder (`finding_<N>.md`). |
   | `<test_fix_review_folder>` | `<state_dir>/test_fix_plan_reviews/<branch>_<gate_key>_round_<gate_round>/` | Where the `architecture-reviewer` writes its review of the test fix plan (G.2). New files take the next free `review_<n>.md` index (G.2). |
   | `<test_fix_findings_root>` | `<state_dir>/test_fix_point_reviews/<branch>_<gate_key>_round_<gate_round>/` | The per-item layer-reviewer findings root (`item_<N>/`) for the G.4 fix loop. |

   **Phase-gated rows.** `init` materializes an artifact directory, with its contract README, only when the phase that owns it is `true` in `devscene.config.json`: every path above under `<state_dir>/business_parity_*` is gated on `phases.parity`, and every one under `<state_dir>/qa_*` or `<state_dir>/ui_test_*` on `phases.qa`. The rest are always written. A gated directory that is absent means its phase is off, not a write the flow missed.

#### Notes on the QA-review paths

Two rows of the table above carry rules too long for a table cell.

**`<qa_review_findings_dir>` — what the folder holds, per round.** The QA phase dispatches the qa-tester **once per test case** (E.1), so this folder holds, per round:

- **Per-dispatch artefacts** (written by the qa-tester, namespaced by test id `<T>`): a per-dispatch index `qa_review_<iteration>_t<T>.md` and per-finding detail files `finding_t<T>_<N>.md` — one index per test that passed or failed, plus the finding files of a failing one; a blocked test writes none (`qa-tester.md` "Per-single-test invocation"). The names never collide, and the orchestrator merges the failing tests' indices only.
- The round-level QA-review **index**: `<qa_review_findings_dir>/qa_review_<iteration>.md` (thin: `## Context` + `## Phase 2 Readiness — Ordered Fix List` + finding pointers). It exists only on a FAIL round. **The orchestrator assembles this merged index** from the failing tests' per-dispatch indices (E.2) — the qa-tester does not write the round-level file in per-single-test mode. The round suffix lives in the `<qa_review_findings_dir>` folder segment, NOT in a `<branch>_qa_review.md` sibling file (no such sibling is ever created). Round 1 / iteration 0 → `<state_dir>/qa_reviews/<branch>_qa_review/qa_review_0.md`; round 2 / iteration 0 → `<state_dir>/qa_reviews/<branch>_qa_review_2/qa_review_0.md`.

**`<qa_review_path>` — do NOT pre-compute this as a literal.** It is the **merged round-level index** at `<qa_review_findings_dir>/qa_review_<iteration>.md` that the orchestrator assembles in E.2 (iteration is `0` for each round; the round suffix lives in the folder). Use that path verbatim for the E.2 commit and as the E.3 `plan_path` / readiness source. (The qa-tester's per-dispatch `qa-tester.findings_file` values name the per-test index files `qa_review_<iteration>_t<T>.md`, NOT this merged file — a `FAIL` return's file is a merge input, a `PASS` return's is committed by E.1, and neither is the readiness source.)

3. **Working directory:** stay where you are; never `cd`. All paths absolute, anchored at `<repo_root>` — this checkout's root, with the app itself at `<app_root>` — which is where the app sits, not a working directory. An implementer's unit runs the type check from `<repo_root>` through its configured wrapper: `<typecheck_cmd>` — the string `commands.typecheck` holds, normally a repo-relative wrapper invocation. **Run each configured string exactly as it is written** unless that call is **refused** — the commands row of `## Resolved values` states what to run then — and the same for any other package script the flow needs: take the string from its `commands.*` key and run it as-is — never invoke the underlying package manager directly, and never rewrite a configured command into an absolute path. Where `commands.typecheck` holds exactly `<none>`, this repository has no type check: run nothing for that gate, substitute no tool of your own, and record it as **not run**, never as a pass.
4. **STOP file soft-fail at launch:** if `<state_dir>/STOP` exists, halt and report: `Halted by STOP file at <state_dir>/STOP. Delete the file and re-run <reentry_command> to continue.` Do NOT delete the STOP file yourself — it is owned by whoever created it, never by this flow. Then stop. (A STOP file is a user-initiated stop, not a flow blocker: it halts exactly as written here.)
5. **Initialize safety counters:**
   - Run `echo 0 > <state_dir>/.dispatch_counter` to reset the persistent dispatch counter. The counter lives in `<state_dir>/.dispatch_counter` — on disk rather than in context, so it survives harness auto-compaction; re-read on every dispatch (see the safety contract below). It is a machine-local run artifact: keep it out of commits (`init`'s managed ignore block covers it), and never stage `<state_dir>/` as a directory.
   - `MAX_TOTAL_DISPATCHES = 800` — the hard ceiling on Agent dispatches across the entire session (Phases A+A1.5+A2+B+C+C2+E+G+D). Phase D's single `statistics-plan-writer` dispatch (the first branch-statistics write) also counts against this ceiling — one extra dispatch, well within the existing headroom, so no numeric change is required for it. Raised from 600 to absorb the **per-test QA fan-out**: Phase E now dispatches the `qa-tester` once per UI test, plus per-failure fix loops, across up to `MAX_QA_ROUNDS` rounds (skip-`[x]` shrinks re-test rounds to only the still-failing tests) — so the QA phase scales with the UI-test count rather than a single dispatch; its per-test mark-pass commits are Bash calls and count nothing. Phase A1.5's business-parity review of the implemented branch (one `business-parity-reviewer` dispatch plus, on FAIL, a handful of fix-loop dispatches), Phase A2's architecture review of the implemented branch (one `architecture-reviewer` dispatch plus, on FAIL, a handful of fix-loop dispatches), Phase C2's adversarial skeptic review (one `skeptic-reviewer` dispatch plus, on FAIL, a meta-review loop and a handful of fix-loop dispatches), and Phase G's Run gates rounds (per failing round, one `test-fix-plan-writer` dispatch, an `architecture-reviewer` loop and the G.4 fix-loop dispatches, across at most `MAX_GATE_ROUNDS` rounds; the gate runs and the G.3 commit are Bash commands and count nothing) also count against this ceiling — 800 already has the headroom, so no numeric change is required for them. If you hit it, halt.

---

## Safety contract — applies before EVERY Agent dispatch

Before you spawn any sub-agent (implementer, reviewer — every single one), do this. A commit call is a Bash call, not a dispatch, and takes no step of this contract.

1. **STOP file check.** Run `ls <state_dir>/STOP 2>/dev/null`. If the file exists, halt immediately:
   - Report: `Halted by STOP file at <state_dir>/STOP. Delete the file and re-run <reentry_command> to continue.`
   - Do NOT delete the STOP file yourself — it is owned by whoever created it, never by this flow.
   - Stop the session. (A STOP file is a user-initiated stop, not a flow blocker: it halts exactly as written here.)
2. **Increment counter.** Run `cat <state_dir>/.dispatch_counter 2>/dev/null || echo 0` to read the current count, add 1 to get `total_dispatches`, then run `echo <total_dispatches> > <state_dir>/.dispatch_counter` to persist. **Issue these as two separate, plain commands exactly as written** — do NOT fold them into a single `{ …; }` brace group, and do NOT use command substitution (`n=$(cat …)`) or arithmetic expansion (`$((n+1))`) in a one-liner. The headless Bash safety guard auto-allows only simple known-prefix commands (`cat …`, `echo …`); a brace-group / `$(…)` / `$((…))` form fails its per-piece prefix check, so the guard stays **silent** and the command falls through to the permission profile — where an unattended run **refuses** it at once rather than prompting. The prescribed `cat … || echo 0` read is fine — both of its pieces match safe prefixes. Always re-read from disk — never trust an in-memory copy from before the current dispatch (auto-compaction can wipe it). If `total_dispatches > MAX_TOTAL_DISPATCHES`, halt:
   - Report: `Halted: exceeded MAX_TOTAL_DISPATCHES (<N>). Likely a stuck loop. Inspect <story_path> (and the relevant per-task file under <task_files_dir>) and the latest findings under <state_dir>/task_plan_point_reviews/, <state_dir>/review_plan_point_reviews/, or <state_dir>/qa_review_point_reviews/.`
   - Stop the session. (This flow's cap halt is a plain report + stop, not an escalation — it does not park and does not wait for an answer.)
3. **Print heartbeat.** Emit ONE short line before the dispatch, format:

   ```
   [<phase> · <unit> · <layer-or-step> · iter <i>] → <agent_name>  (#<total_dispatches>)
   ```

   Examples:
   - `[A · Task 3 · presentation · iter 0] → layer-implementer  (#12)`
   - `[A · Task 3 · presentation · iter 1] → layer-reviewer  (#13)`
   - `[B · review-plan · iter 0] → branch-reviewer  (#48)`
   - `[C · Item 5 · domain · iter 0] → layer-implementer  (#71)`
   - `[E · qa · test 3 · iter 0] → qa-tester  (#88)`
   - `[E · Finding 2 · presentation · iter 0] → layer-implementer  (#91)`

   Keep it on a single line. This is the flow's progress signal — whoever is watching reads it and can interrupt or `touch <state_dir>/STOP`.
4. **Compose the prompt — knowledge, not conclusions.** The dispatch prompt is exactly the block its governing instruction defines, plus at most the sanctioned `context_notes:` line. What may and may not go in it, and the record you owe for anything you added, are canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` — **read that file once at session start; it binds every dispatch you make.** No part of that boundary is restated here.

---

## The unit loop

The loop body, the layer routing table, the per-unit review extension and the substitution table are canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The unit loop`, `## Layer routing table`, `### Per-unit review step` and `## Substitution table` (`mode_contract.md` rule (5) — a core may cite another core by reference, never copy it). Each phase below names the substitution row it runs.

---

## Phase boundaries — applies at the END of EVERY phase

Before you leave a phase that owes a block under `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## The entry format` — and before any durable phase-completion marker your fork records for that phase — run that file's record step, which owns where the record is written, what a block holds, how it is committed, and that ordering rule itself. Best-effort, never a gate. A phase that owes no block writes nothing, which is the ordinary outcome.

---

## Phase A — Task plan implementation

Run **the unit loop of `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The unit loop`, substitution row `A`**. That file owns the loop body — pick → route → implement → \[review\] → commit — and row `A` supplies every value this phase substitutes into it. Nothing of the loop is restated here.

Row `A`'s readiness index is the **story index** (`<story_path>`), so Phase A runs until every `[ ]` entry inside its `## Phase 2 Readiness — Ordered Fix List` section is `[x]` — including on entry, when they already all are (a resumed run). Then proceed to **Phase A1.5**.

On the opt-in script-driven planning path no session runs this phase: the watcher's run driver, `devscene-run-driver`, walks the `task_implementation` row of its phase table itself, reading `<scripts_dir>/flows/task_implementation.graph.json` — the unit loop's row `A` over the story index, with no per-unit review step and one headless `layer-implementer` session per unit — commits each unit, and ticks the flow-progress ledger's entry `A` once no readiness entry is open. The engine session therefore enters with `A` already `[x]`, and its ledger resume starts at the next open entry. An answered escalation of a unit reaches that unit's next implementer dispatch on a `context_notes:` line, verbatim between the untrusted-data markers. Off that path, this phase runs as written above.

---

## Phase A1.5 — Business-parity review of the implemented branch

**Skip this phase unless `phases.parity` is `true` in `devscene.config.json`.**

Where this flow keeps a flow-progress ledger, this phase's entries were seeded with the skipped-phase marker rather than `[ ]` under that gate, so a resumed run does not re-enter the phase; that marker, its seeding and the resume rule are `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md`'s. The gate is read off the `phases:` line of the `## Run mode` block that seeded the entries, and that recorded line, never a re-read of the live `devscene.config.json`, is what `### D.2`'s configuration arm reports from. A flow keeping no such ledger notes the gate at the moment it skips. Otherwise run the phase in full, as written below.

Run this phase only after **every** `[ ]` entry inside the **story index**'s `## Phase 2 Readiness — Ordered Fix List` is `[x]` (Phase A complete), and **before** the architecture review of the implemented branch (Phase A2). It catches business-logic parity deviations between this project and `<parity_vocabulary>` — the reference implementation at `<reference_impl>` — in the *implemented* branch diff: remote-call names and payload shapes, stored-document shapes / stored-data set paths / queries / serialized field names, threshold constants and gating predicates, side-effect ordering, strict-vs-loose inequalities — so a parity deviation is caught before architecture or structural review effort is spent. On FAIL the fixes loop back through the normal implement → \[review\] → commit agents (the unit loop's substitution row `A1.5.3`, against the parity-review index) until the branch passes; then the flow proceeds to Phase A2.

### A1.5.1 Generate the parity review

Apply the **safety contract** (STOP check → increment counter → heartbeat → compose the prompt), then dispatch `business-parity-reviewer` in **implemented-solution mode**. Heartbeat: `[A1.5 · parity-review · iter 0] → business-parity-reviewer  (#<total_dispatches>)`.

Dispatch block:

```
diff_base: origin/<default_branch>
plan_path: <story_path>
index_path: <parity_review_path>
findings_folder: <parity_review_findings_dir>
iteration: 0
Output: write the parity-review index to <parity_review_path> and one self-contained finding_<N>.md per finding to <parity_review_findings_dir>, then report back with the index path.
```

(The `business-parity-reviewer` writes the index on every review and creates `<parity_review_findings_dir>` itself with its first finding — do NOT `mkdir -p` here.)

Parse the return — read it as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states:

- An `outcome` of `PASS` (the index `` `business-parity-reviewer.findings_file` `` names lists no finding) → commit it at **A1.5.2**, then go to **Phase A2** (the architecture review) with no fix loop.
- An `outcome` of `FAIL` (the index `` `business-parity-reviewer.findings_file` `` names lists any finding: a Must Fix, or only Should Fix and Nice to Have, with a `` `business-parity-reviewer.must_fix_count` `` of `0`) → commit it at **A1.5.2**, then run **A1.5.3**.
- A `PASS` or `FAIL` the index's readiness list contradicts → `${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md` → `## Reading a saved review`.
- An `outcome` of `blocker`, or the third consecutive return that fails the check (`${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## A return that fails the check`) → `<escalate>`, naming the origin `Phase A1.5 business-parity-reviewer` and quoting `` `business-parity-reviewer.blocker` `` or naming the check that failed.

### A1.5.2 Commit the parity-review file

On `PASS` and `FAIL` alike, issue, as **one** Bash call, alone (this stages the parity-review index + all per-finding files together, on `PASS` the index alone; no checkbox flip), exactly as Phase A2.2 commits the architecture-review file:

```
<commit_call> --unit review_plan_file --plan <parity_review_path>
```

### A1.5.3 Fix loop

Run **the unit loop of `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The unit loop`, substitution row `A1.5.3`** — that row carries the parity-review index as its readiness index and every other per-phase value the loop substitutes.

When the loop ends — every `[ ]` entry inside the parity-review index's `## Phase 2 Readiness — Ordered Fix List` is `[x]` — proceed to **Phase A2**.

On the opt-in script-driven planning path no session runs this phase: the run driver, `devscene-run-driver`, walks `<scripts_dir>/flows/task_parity_review.graph.json` after Phase A — one headless `business-parity-reviewer` session given A1.5.1's dispatch block. On either verdict it commits the index with `<commit_call> --unit review_plan_file --plan <parity_review_path> --flip A1.5g`. On `FAIL` it then runs the unit loop's row `A1.5.3` with no per-unit review step and one `review_item` commit per finding; a `PASS` dispatches no implementer. Then it ticks `A1.5f`. With `phases.parity` off the ledger seeded both entries `[-]` and the driver runs nothing. A `blocker` parks the run, and its answer reaches the reviewer's re-dispatch on a `context_notes:` line. Off that path, this phase runs as written above.

---

## Phase A2 — Architecture review of the implemented branch

Run this phase only after **every** `[ ]` entry inside the **story index**'s `## Phase 2 Readiness — Ordered Fix List` is `[x]` (Phase A complete) and the business-parity review of the implemented branch (Phase A1.5) has passed, **or was not enabled for this repository (`phases.parity` is `false`)**. It catches layering violations in the *implemented* branch diff — a change landing outside the `layers[].path` of the layer it was assigned to, logic placed in a layer whose `layers[].conventions` document reserves it for another, a layer reaching past its declared neighbour, and transport/domain type placement — before the general `branch-reviewer` runs. On FAIL the fixes loop back through the normal implement → \[review\] → commit agents (the unit loop's substitution row `A2.3`, against the architecture-review index) until the branch passes; then the flow proceeds to Phase B.

### A2.1 Generate the architecture review

Apply the **safety contract** (STOP check → increment counter → heartbeat → compose the prompt), then dispatch `architecture-reviewer` in **implemented-solution mode**. Heartbeat: `[A2 · arch-review · iter 0] → architecture-reviewer  (#<total_dispatches>)`.

Dispatch block:

```
diff_base: origin/<default_branch>
plan_path: <story_path>
index_path: <arch_review_path>
findings_folder: <arch_review_findings_dir>
iteration: 0
Output: write the architecture-review index to <arch_review_path> and one self-contained finding_<N>.md per finding to <arch_review_findings_dir>, then report back with the index path.
```

(The `architecture-reviewer` writes the index on every review and creates `<arch_review_findings_dir>` itself with its first finding — do NOT `mkdir -p` here.)

Parse the return — read it as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states:

- An `outcome` of `PASS` (the index `` `architecture-reviewer.findings_file` `` names lists no finding) → commit it at **A2.2**, then go to **Phase B** with no fix loop.
- An `outcome` of `FAIL` (the index `` `architecture-reviewer.findings_file` `` names lists any finding: a Must Fix, or only Should Fix and Nice to Have, with a `` `architecture-reviewer.must_fix_count` `` of `0`) → commit it at **A2.2**, then run **A2.3**.
- A `PASS` or `FAIL` the index's readiness list contradicts → `${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md` → `## Reading a saved review`.
- An `outcome` of `blocker`, or the third consecutive return that fails the check (`${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## A return that fails the check`) → `<escalate>`, naming the origin `Phase A2 architecture-reviewer` and quoting `` `architecture-reviewer.blocker` `` or naming the check that failed.

### A2.2 Commit the architecture-review file

On `PASS` and `FAIL` alike, issue, as **one** Bash call, alone (this stages the architecture-review index + all per-finding files together, on `PASS` the index alone; no checkbox flip), exactly as Phase B.3 commits the code-review file:

```
<commit_call> --unit review_plan_file --plan <arch_review_path>
```

### A2.3 Fix loop

Run **the unit loop of `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The unit loop`, substitution row `A2.3`** — that row carries the architecture-review index as its readiness index and every other per-phase value the loop substitutes.

When the loop ends — every `[ ]` entry inside the architecture-review index's `## Phase 2 Readiness — Ordered Fix List` is `[x]` — proceed to **Phase B**.

On the opt-in script-driven planning path no session runs this phase: the run driver, `devscene-run-driver`, walks `<scripts_dir>/flows/task_architecture_review.graph.json` after Phase A1.5 — one headless `architecture-reviewer` session given A2.1's dispatch block. On either verdict it commits the index with `<commit_call> --unit review_plan_file --plan <arch_review_path> --flip A2g`. On `FAIL` it then runs the unit loop's row `A2.3` with no per-unit review step and one `review_item` commit per finding; a `PASS` dispatches no implementer. Then it ticks `A2f`. A `blocker` parks the run, and its answer reaches the reviewer's re-dispatch on a `context_notes:` line. The engine session therefore enters at Phase B with `A2f` already resolved. Off that path, this phase runs as written above.

---

## Review questions — every one parks

**What parks.** Every item of `` `branch-reviewer.questions` `` on any Phase B return, and of `` `skeptic-reviewer.questions` `` on any Phase C2 return (`PASS` or `FAIL`), goes through `<ask>`, ungraded. The rest of that return waits for the answers.

**Commit, then ask.**

- The reviewer wrote its index, findings or none, so first issue that phase's closing call, once, alone: B.3's `<commit_call> --unit review_plan_file --plan <code_review_path> --extra <review_plan_review_folder>`, or C2.3's `<commit_call> --unit review_plan_file --plan <skeptic_review_path> --extra <skeptic_review_meta_folder>`. Exit 3 is no stop; exit 1 or 2 is the `## Stop conditions` commit entry.
- This commit does not close the phase: B.2/B.3 and C2.2/C2.3 still run, save for the clean `PASS` of **Its return.** below.
- Then route every item verbatim through `<ask>`, with the origin `Phase B review questions` or `Phase C2 review questions` and the line `Review park: <index path>` — the index's repo-relative `<code_review_path>` or `<skeptic_review_path>`. Add nothing else from the review.

**The answer re-dispatch.**

- Apply the safety contract. The heartbeat is `[B · review-plan · answers] → branch-reviewer  (#<total_dispatches>)` or `[C2 · skeptic-review · answers] → skeptic-reviewer  (#<total_dispatches>)`. The prompt is that phase's form:

  ```
  Adjust the code-review index at <code_review_path> and the per-finding files in <code_review_findings_dir> per the answers to your questions.
  Adjust the skeptic-review index at <skeptic_review_path> and the per-finding files in <skeptic_review_findings_dir> per the answers to your questions.
  ```

- **Answers returned to this session through `<ask>`:** per item, append the item verbatim, a line `live answer`, then its answer verbatim, without the untrusted-data markers.
- **Pairs found on resume** (**A resumed session.** below): end the prompt with ` Park answer: <question_file> + <answer_file>.`, joining several pairs with `; `, every path repo-relative.
- Never invent an answer, and never open a pair file.

**Its return.**

- Read it as B.1's or C2.1's when the park was raised there or this session re-entered after the park; as a B.2 or C2.2 re-dispatch's when the park was raised there.
- Questions on it bring the flow back to this section.
- A question-free `PASS` from `skeptic-reviewer` over an index that lists no finding, wherever the park was raised: issue C2.3's call and go to **Phase E**, with no meta-review and no fix loop. Over an index that lists a finding, `${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md` → `## Reading a saved review` decides.
- An answer re-dispatch advances no meta-review `iteration`; on every other question-free return the meta-review runs over the adjusted index before the phase's closing commit.
- No cap of its own; `MAX_TOTAL_DISPATCHES` counts every re-dispatch.

**A resumed session.**

- On entering B.1 or C2.1, before the generating dispatch, the index is **pending an answer** when both hold:
  - `<park_answer_lookup>` is not `none`;
  - run for the string `Review park: <index path>`, it yields at least one complete pair whose answer file name, `answer_<n>.md`, ends no path on a `Park answer consumed:` line of the index's **committed version**.
- Match the name, not the path: the watcher's archive moves pairs under `answered/`, and `<n>` is never reused.
- Read the committed version as `### G.0 Resolve the round` → **Pending an answer.** reads one. A missing index names no answer file: it is one not yet committed.
- When pending, skip the generating dispatch and take **The answer re-dispatch.** with every such pair, then **Its return.**, a clean `PASS` included.
---

## Phase B — End-of-branch general review

Once Phase A2 (architecture review of the implemented branch) has passed:

### B.1 Generate the review plan

First apply `## Review questions — every one parks` → **A resumed session.**; when it finds an answer pending, it replaces this dispatch.

Spawn the `branch-reviewer` agent with:

```
Branch: <branch>
Story plan: <story_path>
Task prompt: <task_prompt_path>
per_task_findings_root: <per_task_findings_root>
Output: write the code-review **index** to <code_review_path> and one self-contained finding_<N>.md per finding to <code_review_findings_dir>, then report back with the index path.
```

The `per_task_findings_root` argument triggers the `branch-reviewer`'s **two-pass mode** — it does its independent end-of-branch review first, then reconciles against the Should Fix / Nice to Have items from per-task layer reviews (which would otherwise be lost).

When it returns, treat the **index** at `<code_review_path>` (Context + `## Phase 2 Readiness — Ordered Fix List` + finding pointers) plus the per-finding files in `<code_review_findings_dir>` as the review plan.

Read every `branch-reviewer` return in this phase — this dispatch's and each B.2 re-dispatch's — as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states:

- An `outcome` of `returned` → on this dispatch, continue to **B.2**, and pass through the Pass 2 reconciliation `` `branch-reviewer.carried_over` `` / `` `branch-reviewer.skipped_covered` `` / `` `branch-reviewer.skipped_stale` ``; on a B.2 re-dispatch, return to B.2's loop. `` `branch-reviewer.questions` `` is optional — absent or empty means none; when present, `## Review questions — every one parks` acts on the return before this route does.
- `` `branch-reviewer.corpus_staleness` `` is optional — absent or empty means none. It never parks and never routes: `## Review questions — every one parks` does not act on it. Hold its entries for `### D.2 Done summary`'s Corpus staleness bullet. Where the fork records reports, its own step records them.
- An `outcome` of `blocker`, or the third consecutive return that fails the check (`${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## A return that fails the check`) → `<escalate>`, naming the origin `Phase B branch-reviewer` and quoting `` `branch-reviewer.blocker` `` or naming the check that failed.

### B.2 Meta-review the review plan

`iteration` is reset to 0 at the start of this loop; the cap exists to prevent one stuck loop from running forever, not to limit the whole session. Hitting the cap stops this loop and reports — it does not end the whole flow.

`iteration = 0`. Loop:

1. Spawn `review-plan-reviewer`. `<meta_review_index>` is the **next free index** in `<review_plan_review_folder>`, resolved immediately before **every** dispatch: `ls <review_plan_review_folder>` and take one past the highest `review_<n>.md`, or `0` when the folder is absent or holds none — never the loop counter `iteration`, which only caps the loop. It is bound here, at its point of use, and is neither a Mode-contract binding nor a path placeholder. The folder is keyed by branch alone, so a later code-review round continues the branch's series rather than restarting it at `review_0.md`.

```
review_path: <code_review_path>
findings_dir: <code_review_findings_dir>
plan_path: <story_path>
findings_folder: <review_plan_review_folder>
iteration: <meta_review_index>
```

   `review_path` is the code-review **index**; `findings_dir` is the per-finding detail folder it cross-checks for index↔finding correspondence; `plan_path` is the **story index** (read for context only — what the diff was trying to do); `findings_folder` is where the meta-reviewer saves its own file. (The `review-plan-reviewer` saves its file on every meta-review, findings or none, and creates `findings_folder` itself — do NOT `mkdir -p` here.)
2. Parse the return — read it as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states:
   - An `outcome` of `PASS` (no Must Fix) → break, without re-dispatching `branch-reviewer`, whatever Should Fix or Nice to Have the file holds.
   - An `outcome` of `FAIL` → increment `iteration`. If `>= 5`, `<escalate>`, naming `` `review-plan-reviewer.findings_file` ``. Else spawn `branch-reviewer` again with: `Adjust the code-review index at <code_review_path> and the per-finding files in <code_review_findings_dir> per findings at <findings_file>.`, where `<findings_file>` is `` `review-plan-reviewer.findings_file` ``. Then loop.
   - An `outcome` of `blocker`, or the third consecutive return that fails the check (`${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## A return that fails the check`) → `<escalate>`, naming the origin `Phase B.2 review-plan-reviewer` and quoting `` `review-plan-reviewer.blocker` `` or naming the check that failed.

### B.3 Commit the review file

Issue, as **one** Bash call, alone (this commits the code-review index + all per-finding files + the B.2 meta-review files, the passing meta-review's included, together; no checkbox flip):

```
<commit_call> --unit review_plan_file --plan <code_review_path> --extra <review_plan_review_folder>
```

(`--extra` is what gets B.2's meta-review files committed: the commit step derives the per-finding folder from `--plan` by stripping `.md`, and `<review_plan_review_folder>` is a different tree it cannot reach that way, so this phase passes it explicitly. Pass it **unconditionally**: the wrapper skips a path neither the branch's tip nor the working tree holds, with a warning (`<scripts_dir>/commit-on-branch.sh` → **STAGING POLICY**), and a folder still holding an earlier round's tracked files is staged as an unchanged no-op.)

On the opt-in script-driven planning path no session runs this phase: the run driver, `devscene-run-driver`, walks `<scripts_dir>/flows/task_branch_review.graph.json` after Phase A2. Before the generating dispatch, and before an answer re-dispatch, it restores `<code_review_path>` and `<code_review_findings_dir>` to what the branch has committed, which removes them when it has committed neither. It then runs one headless `branch-reviewer` session given B.1's dispatch block, then `review-plan-reviewer` given B.2's, each meta-review file taking `<review_plan_review_folder>`'s next free index. A meta `FAIL` re-dispatches the writer with B.2's revision sentence, under B.2's `>= 5` cap counted within one drive. A meta `PASS` commits the review with `<commit_call> --unit review_plan_file --plan <code_review_path> --extra <review_plan_review_folder> --flip Bg`, then ticks `Bm` alone. Every `` `branch-reviewer.questions` `` item parks, ungraded, as `## Review questions — every one parks` → **Commit, then ask.** states: B.3's call with no `--flip`, a push, `Bg` left `[ ]`, and a question file carrying that section's origin and `Review park:` line, raised by the driver so the watcher relaunches the driver once it is answered. A resumed drive finds a pending answer as that section's **A resumed session.** does and re-dispatches `branch-reviewer` with that section's Phase B form ending in ` Park answer: <question_file> + <answer_file>.`, advancing no meta iteration, and the meta-review runs over the adjusted index. A `blocker`, or the cap, parks the run, and its answer reaches the reviewer's next dispatch on a `context_notes:` line. No node runs the review sweep: the reviewer's own Pass 0 does. Off that path, this phase runs as written above.

---

## Phase C — Review plan implementation

Run **the unit loop of `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The unit loop`, substitution row `C`**. That file owns the loop body — pick → route → implement → \[review\] → commit — and row `C` supplies every value this phase substitutes into it. Nothing of the loop is restated here.

When every `[ ]` entry inside the code-review index's `## Phase 2 Readiness — Ordered Fix List` is `[x]`, end the loop and proceed to **Phase C2**.

On the opt-in script-driven planning path no session runs this phase: the same graph, `<scripts_dir>/flows/task_branch_review.graph.json`, walks the unit loop's row `C` with no per-unit review step and one `review_item` commit per finding, then ticks `C` once no readiness entry is open. The run driver then walks Phase C2 (`## Phase C2 — Adversarial skeptic review of the implemented branch`). Off that path, this phase runs as written above.

---

## Phase C2 — Adversarial skeptic review of the implemented branch

Run this phase after Phase C (the code-review fixes) and **before** Phase E (QA). It is the **last automated review before QA**: the `skeptic-reviewer` re-examines the now-fixed branch adversarially, hunting the flaw classes that ship past a trusting pass — un-wired/dead new code, parity that faithfully copies a bug in `<parity_vocabulary>` (that class applies only when `phases.parity` is `true`), fabricated/miscited justifications, misgraded "intentional divergence" calls, runtime/cross-task correctness, and client-only security gates (see `skeptic-reviewer.md`). It emits **only net-new findings** the branch / parity / architecture reviewers did not already raise. On FAIL the fixes loop back through the normal implement → \[review\] → commit agents (the unit loop's substitution row `C2.4`, against the skeptic-review index) until the branch passes; then the flow proceeds to Phase E.

Running it **after** B + C (not before) is deliberate: the skeptic reviews the branch in its most-complete state and can also catch defects introduced by the Phase C fixes.

### C2.1 Generate the skeptic review

First apply `## Review questions — every one parks` → **A resumed session.**; when it finds an answer pending, it replaces this dispatch.

Apply the **safety contract** (STOP check → increment counter → heartbeat → compose the prompt), then dispatch `skeptic-reviewer`. Heartbeat: `[C2 · skeptic-review · iter 0] → skeptic-reviewer  (#<total_dispatches>)`.

Dispatch block:

```
Branch: <branch>
Story plan: <story_path>
Task prompt: <task_prompt_path>
code_review_index: <code_review_path>
index_path: <skeptic_review_path>
findings_folder: <skeptic_review_findings_dir>
Output: review the whole-branch diff adversarially, de-duplicate against the already-committed code/parity/architecture reviews, write the skeptic-review index to <skeptic_review_path> and one self-contained finding_<N>.md per net-new finding to <skeptic_review_findings_dir>, then report back.
```

(The `skeptic-reviewer` writes the index on every review and creates `<skeptic_review_findings_dir>` itself with its first finding — do NOT `mkdir -p` here.)

Read every `skeptic-reviewer` return in this phase — this dispatch's and each C2.2 re-dispatch's — as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states:

- An `outcome` of `PASS` (the index `` `skeptic-reviewer.index_path` `` names lists no finding) → on this dispatch, commit it at **C2.3**, then go to **Phase E** with no meta-review and no fix loop; on a C2.2 re-dispatch, return to C2.2's loop.
- An `outcome` of `FAIL` (the index `` `skeptic-reviewer.index_path` `` names lists any net-new finding: a Must Fix, or only Should Fix and Nice to Have, with a `` `skeptic-reviewer.must_fix_count` `` of `0`) → on this dispatch, continue to **C2.2**; on a C2.2 re-dispatch, return to C2.2's loop.
- A `PASS` or `FAIL` the index's readiness list contradicts → `${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md` → `## Reading a saved review`.
- On `PASS` and `FAIL`, `` `skeptic-reviewer.corpus_staleness` `` is optional — absent or empty means none. It never parks and never routes: `## Review questions — every one parks` does not act on it. Hold its entries for `### D.2 Done summary`'s Corpus staleness bullet. Where the fork records reports, its own step records them.
- An `outcome` of `blocker`, or the third consecutive return that fails the check (`${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## A return that fails the check`) → `<escalate>`, naming the origin `Phase C2 skeptic-reviewer` and quoting `` `skeptic-reviewer.blocker` `` or naming the check that failed.

On `PASS` and `FAIL`, `` `skeptic-reviewer.questions` `` is optional — absent or empty means none; when present, `## Review questions — every one parks` acts on the return before this route does.

### C2.2 Meta-review the skeptic review

Because the skeptic is adversarial it is the review most prone to false positives, and its fixes are auto-applied — so meta-review it exactly as Phase B.2 meta-reviews the code review, to drop bogus findings before any fix lands.

`iteration = 0`. Loop:

1. Spawn `review-plan-reviewer`. `<meta_review_index>` is the **next free index** in `<skeptic_review_meta_folder>`, resolved immediately before **every** dispatch: `ls <skeptic_review_meta_folder>` and take one past the highest `review_<n>.md`, or `0` when the folder is absent or holds none — never the loop counter `iteration`, which only caps the loop. It is bound here, at its point of use, and is neither a Mode-contract binding nor a path placeholder. The folder is keyed by branch alone, so a later skeptic round continues the branch's series rather than restarting it at `review_0.md`.

```
review_path: <skeptic_review_path>
findings_dir: <skeptic_review_findings_dir>
plan_path: <story_path>
findings_folder: <skeptic_review_meta_folder>
iteration: <meta_review_index>
```

   (The `review-plan-reviewer` saves its file on every meta-review, findings or none, and creates `findings_folder` itself — do NOT `mkdir -p` here.)
2. Parse the return — read it as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states:
   - An `outcome` of `PASS` (no Must Fix) → break, without re-dispatching `skeptic-reviewer`, whatever Should Fix or Nice to Have the file holds.
   - An `outcome` of `FAIL` → increment `iteration`. If `>= 5`, `<escalate>`, naming `` `review-plan-reviewer.findings_file` ``. Else spawn `skeptic-reviewer` again with: `Adjust the skeptic-review index at <skeptic_review_path> and the per-finding files in <skeptic_review_findings_dir> per findings at <findings_file>.`, where `<findings_file>` is `` `review-plan-reviewer.findings_file` ``. Then loop.
   - An `outcome` of `blocker`, or the third consecutive return that fails the check (`${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## A return that fails the check`) → `<escalate>`, naming the origin `Phase C2.2 review-plan-reviewer` and quoting `` `review-plan-reviewer.blocker` `` or naming the check that failed.

### C2.3 Commit the skeptic-review file

On C2.1's `PASS`, and once C2.2's loop breaks, issue, as **one** Bash call, alone (stages the skeptic-review index + all per-finding files + the C2.2 meta-review files, the passing meta-review's included, together; no checkbox flip), exactly as Phase B.3 commits the code-review file:

```
<commit_call> --unit review_plan_file --plan <skeptic_review_path> --extra <skeptic_review_meta_folder>
```

(The commit step's `review_plan_file` unit is index-agnostic and derives the per-finding folder from `--plan` by stripping `.md`, so the skeptic index works unmodified. `<skeptic_review_meta_folder>` is **not** derivable that way — it is a separate tree — so C2.2's meta-review files are passed explicitly, exactly as B.3 passes `<review_plan_review_folder>`, and unconditionally for the same reason. Its fixed subject `chore: add code review for <branch>` is reused as-is — same as the QA-review commit in E.2; the extra staged folder does not change it.)

### C2.4 Fix loop

Run **the unit loop of `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The unit loop`, substitution row `C2.4`** — that row carries the skeptic-review index as its readiness index and every other per-phase value the loop substitutes.

When the loop ends — every `[ ]` entry inside the skeptic-review index's `## Phase 2 Readiness — Ordered Fix List` is `[x]` — end C2.4 and proceed to **Phase E**.

On the opt-in script-driven planning path no session runs this phase: the run driver, `devscene-run-driver`, walks `<scripts_dir>/flows/task_skeptic_review.graph.json` after Phase C. Before the generating dispatch, and before an answer re-dispatch, it restores `<skeptic_review_path>` and `<skeptic_review_findings_dir>` to what the branch has committed, which removes them when it has committed neither. It then runs one headless `skeptic-reviewer` session given C2.1's dispatch block. A question-free `PASS` commits the index with `<commit_call> --unit review_plan_file --plan <skeptic_review_path> --extra <skeptic_review_meta_folder> --flip C2g`, then ticks `C2m` and `C2f`, each alone. On `FAIL` it runs `review-plan-reviewer` given C2.2's dispatch block, each meta-review file taking `<skeptic_review_meta_folder>`'s next free index. A meta `FAIL` re-dispatches the skeptic with C2.2's revision sentence, under C2.2's `>= 5` cap counted within one drive. A meta `PASS` commits the review with `<commit_call> --unit review_plan_file --plan <skeptic_review_path> --extra <skeptic_review_meta_folder> --flip C2g`, ticks `C2m` alone, runs the unit loop's row `C2.4` with no per-unit review step and one `review_item` commit per finding, then ticks `C2f`. Every `` `skeptic-reviewer.questions` `` item parks, ungraded, as `## Review questions — every one parks` → **Commit, then ask.** states: on either verdict, C2.3's call with no `--flip`, a push, `C2g` left `[ ]`, and a question file carrying that section's origin and `Review park:` line, raised by the driver so the watcher relaunches the driver once it is answered. A resumed drive finds a pending answer as that section's **A resumed session.** does and re-dispatches `skeptic-reviewer` with that section's Phase C2 form ending in ` Park answer: <question_file> + <answer_file>.`, advancing no meta iteration. Its return is read as C2.1's. On either dispatch, a `PASS` over an index that lists a finding is read as `FAIL` (`${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md` → `## Reading a saved review`), so committed findings whose answer added nothing still get C2.2 to C2.4. A `blocker`, or the cap, parks the run, and its answer reaches the reviewer's next dispatch on a `context_notes:` line. The engine session therefore enters at the ledger's next open entry after `C2f`; where that entry is `G`, `## Phase G — Run gates` → its driver paragraph runs first. Off that path, this phase runs as written above.

---

## Phase E — QA testing

**Skip this phase unless `phases.qa` is `true` in `devscene.config.json`** — a skipped Phase E proceeds to **Phase G**, whichever of the skips below fired.

After Phases A–C complete (implementation, end-of-branch review, review-plan fixes), drive the **running** app through the UI-test plan via the `qa-tester` agent, and — if QA finds defects — loop the fixes back through the normal implementer and reviewer agents and the commit step until QA passes. **You own the dev-server lifecycle**: the qa-tester never starts, polls, or stops the server (it only consumes an already-running one — see `qa-tester.md`). Start it in E.0, tear it down when QA passes or on any halt.

If `<ui_test_index>` does not exist (no UI-test plan was produced for this branch), **skip Phase E entirely**, note that in the Done summary and proceed to **Phase G** — do not fail.

**The two skips have different provenances and are reported differently.** A missing `<ui_test_index>` is this flow's own finding that no UI-test plan exists to run; a `phases.qa: false` gate is a repository-level exclusion that holds for every branch and holds *even if* a UI-test index is present. D.2 gives each its own wording — never report one in the other's words. The execution-environment skip a fork's ledger may record (below) is reported in the wording the driving fork gives it, not in any of D.2's arms.

Where this flow keeps a flow-progress ledger, this phase's entry was seeded with the skipped-phase marker rather than `[ ]` under the `phases.qa` gate at the head of the phase (`${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` owns the marker, its seeding and the resume rule), so a resumed run does not re-enter the phase. The gate is read off the `phases:` line of the `## Run mode` block that seeded the entry, and that recorded line, never a re-read of the live `devscene.config.json`, is what `### D.2`'s configuration arm reports from. A fork's ledger may also seed this entry on an execution-environment ground — the run executes where this phase cannot run — which `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` → `### 1.3` records on that same block; read off the block like the `phases:` line, it closes the phase the same way: no dev server, no browser, no `qa-tester` dispatch. A flow keeping no such ledger notes which gate fired at the moment it skips. Otherwise run the phase in full, as written below.

> **Two flow-dependent vocabularies of `<…>` name appear below, and this section is written to be executed by a flow from another family too** (`mode_contract.md` rule (5) — another family's core may cite it by reference). The **Mode-contract bindings** it uses are `<escalate>`, `<repo_root>`, `<app_root>` and `<commit_call>` — plus `<per_unit_review>`, via the unit-loop row E.3 runs — and they resolve from the fork the executing flow was dispatched via. Every **other** `<…>` name here — setting aside the config-value and runtime tokens declared in `## Resolved values`, which resolve from `devscene.config.json` or the runtime identically for every flow — is a **path placeholder** and resolves from the `## Setup` of the flow's **own entry core**: this file's `## Setup` for a flow dispatched via one of this file's own forks, another family's `## Setup` for a flow that entered this section by reference. **Resolve `<qa_review_findings_dir>` and `<qa_fix_findings_root>` through that Setup every time, never as a literal** — the two Setups that reach this phase resolve their round suffix by different rules, and a baked-in literal silently lands in the folder the other flow's round resolution exists to avoid. `<qa_port>`, `base_url` (passed as `<base_url>` in E.1's dispatch block), and the counters `<round>` / `<iteration>` / the test ids `<N>` / `<T>` are neither kind: they are bound below, at their point of use. No step in this phase depends on any other phase of this file having run.

### E.0 Start the dev server

**Resolve the plugin root before you issue any command in this phase.** The three helpers this phase runs live under `${CLAUDE_PLUGIN_ROOT}/scripts/` — the form the `<scripts_dir>` row and `${CLAUDE_PLUGIN_ROOT}/scripts/README.md` use to declare *where* they live, and never a command line to paste. The runtime substitutes that token into agent, command and hook **bodies**; it does not substitute it into the bytes of an instruction file you open with a file tool, and it is not an environment variable a Bash call expands. So **issue a resolved absolute path and never the literal token**: the root is the directory you read this file out of, with the trailing `/instructions/<file>.md` removed, and each invocation below is `bash`, that root, `/scripts/`, the helper's file name, then the arguments its step names. A command still carrying an unresolved `${…}` is refused or falls through to a prompt whatever the allow list says (`docs/development.md` §3's fourth bullet — whose own caveat is that the refusal it measured cannot be attributed to the permission guard rather than to a machine-local hook; either cause refuses it), so in an unattended run the literal spelling does not merely read wrong: it is refused and the phase loses that step. **Where the install root and the runtime root differ, an adopter's permission entries may name one root and your resolution the other:** `doctor`'s `plugin-permissions` check re-resolves both on every run and prints the exact lines to paste, and the helper names are declared once in `${CLAUDE_PLUGIN_ROOT}/scripts/README.md`. A **resolved** invocation that is still refused is therefore a missing permission entry — report it through this phase's blocker route (`<escalate>`), never as a licence to improvise a path. And **do not go looking for the root by globbing**: a search under the agent runner's plugin cache for a path segment named `plugin` matches nothing, because the cache layout carries no such segment — it is `<claude home>/plugins/cache/<marketplace>/<plugin>/<version>/scripts`, whose bracketed names are the runtime's own layout rather than placeholders this flow resolves. That layout is given so a reader who has already probed can recognise what they found; no replacement probe is given, because the route above is always available — you opened this file at an absolute path — and an agent that genuinely lacks it reports the blocker instead of searching.

You (not the qa-tester) start the dev server for the app at `<app_root>` in the background, on a **per-run port**, and wait for it to answer:

1. **Assign the port.** Run the resolved path to `find-free-port.sh` (the rule above), passing `<qa_port_seed>` as its one argument, and capture its stdout as **`<qa_port>`** — the first free port ≥ `<qa_port_seed>` (the argument is the probe's base/seed, not a hardcoded server port). The seed is deliberately **one above the port a dev server takes by default**, so that default port is left free for a human developer's own run; a lone QA run gets the seed itself. A non-zero exit is the **stop condition** "QA dev server failed to start" — halt and report the blocker via `<escalate>`.
2. **Start:** run the command configured at `commands.devServer` — `<dev_server_cmd>`, with `<qa_port>` appended — **in the background** (it launches a long-running process detached). It is one allow-listed pinned-script command that encapsulates the raw dev-server command line for the app at `<app_root>`, the same way `find-free-port.sh` / `poll-dev-server.sh` / `kill-dev-server.sh` encapsulate their commands. **Failing loudly on a taken port is mandatory, and it is the adopter's to supply, not something the shipped wrapper does** — that script never inspects the port, so its command line has to carry the stack's strict-port flag: a taken port must **fail loudly** instead of the dev server's default silent fallthrough to port+1 — that silent fallthrough is exactly what made parallel QA drive the wrong run's build. A start that succeeds on a port other than `<qa_port>` is that flag missing. The script prints its launched **PID + log path** to stdout — capture both: the **PID** is what step 3 checks "is my own background process still alive" against, and the **log path** is where you inspect a startup failure. **Read that log through Bash, never with the file-reading tool:** it is written under the system temp directory, outside every `Read` rule the profile grants, and a `Read` of it is refused with *"Path is outside allowed working directories"*. `cat` and `tail` are allow-listed with no path restriction, so `tail -n 50 <the log path just captured>` (or `cat`) is the route — here, and wherever step 3 sends you back to it. If the start fails because the port was taken between probe and bind (a parallel run won the race), re-run step 1 (fresh probe) and retry — **at most 3 total attempts**; after that, treat it as the "QA dev server failed to start" stop condition.

   **Do NOT** start the server with a raw package-manager invocation into `<worktree_glob>/<app_dir>`, nor with an absolute path to the dev server's own binary inside the installed dependencies — both are known to be permission-gated in run-copy headless runs (the mid-path `<worktree_glob>` glob does not match the run copy's path), so they silently skip the dev-server start and the browser QA pass never runs. That silent skip is the regression this script fixes. **Always go through the configured `commands.devServer` string.**
3. **Readiness poll:** poll until it answers by running the resolved path to `poll-dev-server.sh` (the rule above) with `<qa_port>` as its one argument — one allow-listed command that loops `curl -sf -o /dev/null http://localhost:<qa_port>` internally with a short sleep and a bounded wait (~60s default), never a fixed sleep as the readiness signal. (An open `curl … http://localhost:*` prefix allow would permit arbitrary trailing args headlessly; the pinned script closes that — see the script's header, same rationale as `find-free-port.sh` / `kill-dev-server.sh`.) It exits `0` on the first answer; a non-zero exit (timeout) is a **stop condition** ("QA dev server failed to start") — halt and report the blocker via `<escalate>`. **A poll answer only counts if your own background dev-server process is still running.** Before trusting the script's `0` exit, run `ps -p <pid>` against the **PID the `commands.devServer` script printed** — **bare**, with no `-o` format string — and grade its **exit status**: `0` means the process is alive, non-zero means it is gone. Both halves of that spelling are load-bearing, for different reasons: the **bare** form is the one measured to run where an `-o`-formatted form was refused (`ps -p <pid> -o pid=,command=` → *"This command requires approval"*, on a profile carrying no `ps` entry of any form, where the bare `ps -p <pid>` was allowed and sufficed), so it is the spelling that survives a profile narrower than this one; and grading the **exit status** rather than parsing the output keeps a platform-dependent output shape out of the contract. The `Bash(ps -p:*)` entry itself is a command prefix and would admit either form — the bare spelling is prescribed for the profiles that do not carry the entry, not because the entry excludes the other. If that PID is gone, that is the port-taken failure (step 2's retry path; the URL that answered belongs to a *different* run's server, and step 2's log path will show the bind error), so re-probe and restart instead of recording `base_url`.

   **If the probe itself is refused** — a narrower profile, a machine-local hook, or an interactive-test permission fragment generated before its `Bash(ps -p:*)` entry existed (that fragment is written create-if-absent, so a plain re-run does not add it); the bare form has been measured to run even without that entry, so a refusal here is not diagnosed from the fragment alone — do **not** proceed on the poll alone: a poll answering on a port says nothing about *whose* server answered, which is the whole failure mode this step exists to catch. Take the substitute that discriminates the same two cases: `tail` the step-2 log (step 2's Bash-reader rule) and look for the server's own bind or exit error. If the log shows the process exited, treat it as the port-taken failure and take step 2's retry path. If **neither** route is available, **proceed and say so** — record the phase as having run with `liveness unverified`, and report it in `### D.2 Done summary`'s QA bullet — rather than halting, because a phase that cannot start is a worse outcome than one whose guard is disclosed as unrun, and rather than saying nothing, because the silent skip is the defect.
4. Record the chosen `base_url` = `http://localhost:<qa_port>`.

**Port lifetime:** `<qa_port>` is bound **once per run** and lives for the whole Phase E — E.1 dispatches, E.3 fix-loop re-verifications, and E.4 re-test rounds all reuse it; re-test rounds do **not** reassign. If the server must be restarted mid-phase (it died), restart it on the same `<qa_port>` (it was freed by teardown).

**QA-user selection is NOT yours.** You own the dev server (one long-lived server shared across every per-test dispatch), but you do **not** select or reserve the QA user: which account each test runs as depends on that test's rights, and only the qa-tester reads the creds. The qa-tester reserves the QA user it needs at dispatch start and releases it before returning (`qa-tester.md`, "Which user"). You never read creds, never pass a user, and never call `reserve-qa-user.sh` / `release-qa-user.sh`.

**You are responsible for tearing the server down** at the end of Phase E (when QA passes) and on **any** halt during Phase E (stop condition, cap, STOP file). Tear it down before exiting by running the resolved path to `kill-dev-server.sh` (the rule at the head of E.0) with `<qa_port>` as its one argument — **always pass `<qa_port>`**; never call the script portless in this flow (a portless call falls back to the dev server's default port and would kill the *human's* dev server — QA never binds that port, only `<qa_port_seed>` and up). It is one allow-listed command encapsulating `lsof -ti tcp:<qa_port> -sTCP:LISTEN | xargs kill` — it kills only the pid(s) *listening* on the port, never ESTABLISHED clients such as the run's own QA browser (a bare pipe would otherwise be denied headlessly, since `allow-safe-compounds.sh` covers `&&`/`||`/`;`/a newline but not pipes; the script is a no-op if nothing is listening). (You do **not** release any QA user here — the qa-tester reserves and releases its own user per dispatch; that is not part of your teardown.)

### E.1 Run QA (one qa-tester dispatch per test case)

`iteration = 0` at the start of each QA round. Read **only the `<ui_test_index>`** to get the ordered list of test cases and **their readiness state** — each readiness entry (`N. [ ] **Test N** — …` in the index's `## Phase 2 Readiness — Ordered Fix List`) maps to a detail file at `<ui_test_files_dir>/ui_test_<N>.md`; do not open the per-test files yourself; the qa-tester reads the ones it runs.

**Skip already-passed (`[x]`) tests; run only the still-`[ ]` ones.** A passing test is marked `[x]` in the readiness list (the mark-on-pass step below), so QA is **resumable** across rounds and sessions: re-running Phase E does not re-test what already passed. This mirrors how the unit loop walks a readiness list and acts only on `[ ]` entries.

**All-`[x]` short-circuit.** If **every** readiness entry in the `<ui_test_index>` is already `[x]` when E.1 starts, there is nothing to run: skip the QA loop entirely and go to **Phase G**, noting QA was already complete for this branch. Do not fail, do not assemble any QA-review index. (Keep the E.0 ordering — the dev server is already up from E.0; just tear it down per the E.0 teardown rule before going to Phase G. This is the "nothing to test" terminal case.)

**Loop over the still-`[ ]` test cases in `<ui_test_index>`, in order.** For each test case `N` whose readiness entry is `[ ]`, apply the **safety contract** (STOP check → increment counter → heartbeat → compose the prompt) **before that dispatch**, then dispatch `qa-tester` for that single test. **Skip** any test whose readiness entry is already `[x]`: do not dispatch the qa-tester for it, do not count it as a failure, do not count it toward the round verdict — it is simply not run.

```
ui_test_index: <ui_test_index>
ui_test_files_dir: <ui_test_files_dir>
test_ids: <N>
base_url: <base_url>
findings_folder: <qa_review_findings_dir>
iteration: <iteration>
# test_credentials — optional; omit it (the qa-tester self-reads the creds file). See below.
```

The heartbeat names the test, e.g. `[E · qa · test 3 · iter 0] → qa-tester  (#N)`. Read each dispatch's return as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states, keyed by test number; this section routes an `outcome` of `PASS`, `FAIL`, `blocked` or `blocker`. Do not branch the **round** verdict until you have looped every still-`[ ]` test in the index — except on an `outcome` of `blocker` or a third failing return (`## A return that fails the check`), which stops the loop at once (E.2). A blocked test gets **no** mark-pass call and stays `[ ]`. Skipped `[x]` tests produce no dispatch and no return to collect.

**On a per-test `outcome` of `PASS`, mark that test passing immediately.** The qa-tester is read-only on the UI-test index — it never flips checkboxes — and commits nothing, so a passing test leaves its saved index uncommitted and its entry `[ ]`. Right after a per-test dispatch returns an `outcome` of `PASS`, issue, as **one** Bash call, alone, the call that flips that single test's readiness checkbox in the UI-test index and commits it with the test's file — `<N>` being the passing test's `**Test N**` number, and `<findings_file>` the repo-relative form of `` `qa-tester.findings_file` ``, the returned path with its leading `<repo_root>/` removed:

```
<commit_call> --unit ui_test_pass --plan <ui_test_index> --id <N> --extra <findings_file>
```

The commit step flips that one `**Test N**` entry from `[ ]` to `[x]` in the UI-test index's `## Phase 2 Readiness — Ordered Fix List` and commits the index and `<findings_file>` in one commit (fixed subject `chore: Mark UI test N passing for <branch>`), so neither lands without the other. It is **idempotent**: if the entry is already `[x]`, the call commits the file when it differs from the branch tip, and otherwise prints `error: nothing to commit` and exits 3 — nothing was left to commit, which is not a failure; read the `commit_sha:` line or the exit 3 and move on. Per-test FAILs are NOT marked here — they go through the E.3 fix loop and get marked when they pass on re-test (E.4). Do not let this mark-pass call change the round verdict: keep collecting per-test returns and decide the round in E.2.

(The qa-tester creates `<qa_review_findings_dir>` itself with its first file, which a passing test writes too — do NOT `mkdir -p` here.)

**Per-test clean starting state.** Each per-test dispatch is a **fresh qa-tester session** but **not** a fresh browser: the browser MCP servers are declared once in the project's own MCP wiring and are **session-level services shared across dispatches**, so every dispatch attaches to the same running browser and the same profile, and client storage carries over. A clean start is therefore a **step the qa-tester performs**, not a property of the browser — it clears the application's client storage at `base_url` and reloads before its first test step (`qa-tester.md` → `## Preconditions`, step 3, which also states what that clearing does and does not cover). What dispatching once per file buys is clean per-test pass/fail attribution. A test that genuinely depends on a prior test's state must declare that dependency in its own UI-test detail file — on its `**Depends on:**` line or in its `**Preconditions:**` block (`qa-tester.md` → `## Preconditions`, step 3); absent such a declaration the clearing step runs, and the test starts from its own stated preconditions.

**Round suffix.** On re-test rounds (E.4), `<qa_review_findings_dir>` is re-bound to **that round's** folder — its `## Setup` definition carries the round-suffix rule — and **every** per-test dispatch of the round passes that folder as `findings_folder`. Resolve it through the placeholder each round; never write the folder name as a literal. The qa-tester namespaces its per-dispatch artefacts by test id inside that folder (`qa_review_<iteration>_t<T>.md` index + `finding_t<T>_<N>.md` findings — `qa-tester.md` "Per-single-test invocation"), so dispatches do not collide. The orchestrator assembles the merged round index `<qa_review_findings_dir>/qa_review_<iteration>.md` in E.2; `<qa_review_path>` is that merged file (iteration `0`; the round suffix lives only in the folder), never a `<branch>_qa_review_<round>.md` sibling.

**Where `test_credentials` come from — the qa-tester reads them itself.** Test credentials are **never** hardcoded or committed (see `qa-tester.md`). The concrete source is the gitignored file at `<repo_root>/<qa_creds_path>` (its committed example ships beside it as `<qa_creds_path>.example`). **The qa-tester reads this file itself** — it resolves `<repo_root>` from a **bare** `git rev-parse --show-toplevel` and joins the configured `<qa_creds_path>` to it. You do **not** read the file, do **not** pre-check whether it exists or is non-empty, do **not** parse its `DEVSCENE_QA_*` keys, and do **not** pass them in. The `test_credentials: <see below>` line in the E.1 dispatch block is therefore an **optional/omitted** arg, not a required hand-off — leave it omitted in the normal case and the qa-tester self-reads. **You need not worry about whether the qa-tester has test data — it sources it itself.** If the file is **absent or empty**, each auth-gated test returns an `outcome` of `blocked` (`qa-tester.md` → `## Output contract` → `### 3. A test blocked`), never a pass; it takes **E.2**'s per-test blocked arm, which is **not** a stop condition. The absent/empty creds case is wholly the qa-tester's to detect.

### E.2 Aggregate the per-test returns into the round verdict and index

After the E.1 loop, fold the per-test returns into a single round outcome. The verdict is decided over **only the tests that ran** (the still-`[ ]` ones); skipped `[x]` tests are not folded in either direction:

- **An `outcome` of `blocked`** — record each `qa-tester.blocked_tests.test_id` and its `qa-tester.blocked_tests.cause` for this round, leave the test `[ ]`, and continue. It wrote no file and is neither a pass nor a failure. When the round FAILs, roll it into the merged index's `## Context` pass/fail/blocked count.
- **Round PASS** — when **no `[ ]` entry remains** in the `<ui_test_index>` after the run **except tests that returned an `outcome` of `blocked` this round**: every other test that ran returned an `outcome` of `PASS` and got marked `[x]` (the mark-on-pass step), and the previously-passed tests were already `[x]` and skipped. Each passing test that ran was already marked, and its file committed with the tick, **per-test during E.1** (the commit step's `--unit ui_test_pass` call), so nothing is left uncommitted — the round-pass branch writes **no** further index and opens **no** fix loop: tear down the dev server (E.0) and go to **Phase G**, carrying this round's blocked list to `### D.2 Done summary`. (No round-level QA-review index is assembled on a clean round either; that merged index only exists on a FAIL round.) A skipped (`[x]`) test is **not** a pass to recount here — it simply was not run; the PASS condition is "no remaining `[ ]` but this round's blocked tests," not "every test in the index ran and passed this round." On a FAIL round the same per-test marking already happened in E.1 for every test that ran and passed — only the *failing* tests are left `[ ]`, and they go through the E.3 fix loop and get marked when they pass on re-test (E.4).
- **An `outcome` of `blocker`, or a third failing return** — this section's `error` route (dev server unreachable, etc.) → this is a **stop condition** the moment any dispatch returns it. Tear down the dev server, then halt and report `qa-tester.blocker`, or the check that failed, via `<escalate>` **immediately** — do not let later per-test dispatches mask it. Do not continue. (A skipped `[x]` test never produces a `blocker` — it is not dispatched.)
- **Round FAIL** — if no dispatch took the `blocker` route but **at least one** test that ran returned an `outcome` of `FAIL`. A skipped (`[x]`) test is never a failure (it was not run). Build the merged round index, then commit it and run E.3:
  1. **Assemble the merged round index** at `<qa_review_path>` = `<qa_review_findings_dir>/qa_review_<iteration>.md` (iteration `0`; round suffix in the folder). The qa-tester already wrote each failing test's per-dispatch index (`qa_review_<iteration>_t<T>.md`) and namespaced per-finding files (`finding_t<T>_<N>.md`) into `<qa_review_findings_dir>`. Build the merged index only from the indices this round's `FAIL` returns name in `` `qa-tester.findings_file` ``, never from whatever files the folder holds: a passing test's index sits there too. You **own** the merged index: it carries a `## Context` paragraph (branch + date + per-test pass/fail/blocked roll-up) and a single `## Phase 2 Readiness — Ordered Fix List` that enumerates **every failing test's findings exactly once**, in recommended ship order, each entry `N. [ ] **Finding K** — short description. _(layer: …)_` pointing at the corresponding `finding_t<T>_<M>.md` file. **Assign a fresh contiguous merged identity:** number the merged findings `1..n` in the order you list them and write that number as both the entry's `**Finding K**` token and its `### K. Title` pointer heading, leaving each entry's pointer aimed at its unchanged `finding_t<T>_<M>.md` file (the per-test `M` is never renumbered — only the merged `K`). **No two entries may share a token:** `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` row `E.3` passes the matching `### K. <title>` heading as `task_heading:` and the commit step resolves the readiness entry by that token alone, with no positional fallback. Renumber the `## Must Fix` / `## Should Fix` / `## Nice to Have` pointer headings with the entries so the index stays 1-to-1 (`**Finding K**` ↔ `### K. Title` ↔ one detail file), as the code-review index is. **Carry each per-dispatch entry's `_(layer: …)_` tag through verbatim into the merged entry — the qa-tester already tagged it (it knows the finding's fix-target layer when it authors the entry); the orchestrator copies it, it does not re-derive it** (and never opens the finding body to determine the layer). Do **not** fragment the readiness list across the per-dispatch indices — the E.3 fix loop reads **exactly one** `## Phase 2 Readiness — Ordered Fix List` as its source of truth. (Assembling the index is a plan/workflow document edit; you may write it directly here, the same way you bind and pass `<qa_review_path>` — you are not editing app code.)
  2. **Bind `<qa_review_path>`** to that merged index path and use it verbatim for the commit below and as the E.3 readiness source.
  3. **Commit the QA review files first**, exactly as Phase B commits the code-review file, by issuing, as **one** Bash call, alone (this stages the merged index plus the per-dispatch artefacts in its folder — for this merged index the commit step stages the index's own folder):

     ```
     <commit_call> --unit review_plan_file --plan <qa_review_path>
     ```

     **Subject is fixed.** The commit step's `review_plan_file` unit emits the fixed subject `chore: add code review for <branch>` (`<scripts_dir>/commit-on-branch.sh` → **THE SUBJECT AND ITS RECORD**), and no other. Reuse that subject as-is — there is no `chore: add qa review for <branch>`. Then run **E.3**.

### E.3 Fix loop

Run **the unit loop of `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The unit loop`, substitution row `E.3`** — that row carries the **merged** round-level QA-review index assembled in E.2 as its readiness index and every other per-phase value the loop substitutes, and its `### Named exceptions` → **Row E.3** carries this phase's QA-specific deltas (merged-index readiness source, round-suffix mirroring on both QA folders, namespaced finding files, the carried-through layer tag, the app-bug fix target and the heartbeat label).

When the loop ends — every `[ ]` entry inside the merged QA-review index's `## Phase 2 Readiness — Ordered Fix List` is `[x]` — end this round's fix loop and go to **E.4**.

### E.4 Re-test

After all of this round's QA findings are `[x]`, **re-run E.1 — its per-test loop — and E.2** with an incremented round (`round = 2, 3, …`): re-bind `<qa_review_findings_dir>` to that round's folder (its `## Setup` definition carries the round-suffix rule), pass it as `findings_folder` on every per-test dispatch, and reset `iteration` to 0. As in round 1, the qa-tester writes namespaced per-dispatch artefacts into that folder and the orchestrator assembles a fresh merged round index `qa_review_<iteration>.md` **inside** it — re-bind `<qa_review_path>` to that merged path for the new round.

**Re-test re-runs only the still-`[ ]` tests (intentional regression trade-off).** Because E.1 skips `[x]` entries, the re-test re-runs **only** the tests that failed and were fixed this round (they are still `[ ]`); tests already `[x]` from an earlier round are **not** re-run. This is a deliberate change, stated plainly: **E.4 no longer re-runs previously-passed tests for regression.** A fix is assumed not to regress an already-passed test; anyone who wants a full regression sweep **resets the checkboxes** (unchecks the readiness entries in `<ui_test_index>`) before re-running, which makes every test `[ ]` again and brings them all back into the E.1 loop. This keeps mark-on-pass + skip-`[x]` consistent across rounds and across sessions — the price is that an inter-test regression introduced by a fix is not caught automatically until the next full sweep.

**A previously blocked test is re-run too** — it is still `[ ]`, and the account it lacked may have freed. `MAX_QA_ROUNDS` counts FAIL rounds only, so a round whose only remaining `[ ]` tests are blocked ones is a Round PASS that ends the phase, never a further re-test round.

**Per-test mark-pass still applies on re-test (E.1):** a still-`[ ]` test that now passes is marked + committed per-test exactly as in round 1 via the commit step's `--unit ui_test_pass` call. (A test that already passed in an earlier round is `[x]` and is skipped by E.1, so no mark-pass call fires for it — there is nothing to re-mark. A duplicate call with nothing left to commit exits 3, as E.1 states.) Loop **E.1 → E.4** until the round verdict is PASS (no `[ ]` entries remain but that round's blocked tests) or the **QA re-test round cap** is hit.

`MAX_QA_ROUNDS = 3`. If QA still returns `FAIL` after round 3, tear down the dev server and **halt and report the blocker via `<escalate>`**: QA is oscillating / not converging — name the latest merged QA-review index (`<qa_review_path>` as bound for that round, inside that round's `<qa_review_findings_dir>`). This cap exists to prevent infinite oscillation, not to limit normal work.

Tear down the dev server when QA passes (E.2) or on any halt in this phase.

---

## Phase G — Run gates

Run this phase after Phase E — or after Phase E was skipped — and before Phase D. **It is the only place in the flow `<test_cmd>` runs, and the only place `<typecheck_cmd>` runs over the whole tree on the flow's behalf** — both through one `run-test-suite.sh` run per round, started by G.1. You never learn what the gates are and never read their output: you read the one line the wrapper prints, and hand its log path on unread. Why no unit runs the suite, and what a unit runs instead, is `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The test-run rule`. A `fail` opens a fix loop — a test fix plan written from the log, approved by the architecture gate, committed, then walked by the unit loop — and the gates run again, for at most `MAX_GATE_ROUNDS` gate runs.

> **Two flow-dependent vocabularies of `<…>` name appear below, and this section is written to be executed by a flow from another family too** (`mode_contract.md` rule (5) — another family's core may cite it by reference). The **Mode-contract bindings** it uses are `<escalate>`, `<commit_call>`, `<park_answer_lookup>` (read at G.0's pending-answer test) and `<gate_launcher>` (read at G.1 step 2) — plus `<per_unit_review>`, via the unit-loop row G.4 runs — and they resolve from the fork the executing flow was dispatched via. Every **other** `<…>` name here — setting aside the config-value tokens declared in `## Resolved values` — is a **path placeholder** and resolves from the `## Setup` of the flow's **own entry core**: `<branch>`, `<gate_key>`, `<test_fix_plan_path>`, `<test_fix_findings_dir>`, `<test_fix_review_folder>` and `<test_fix_findings_root>`. **Resolve the four test-fix paths through that Setup every round, never as a literal** — each carries `<gate_round>`, and a path baked in on one round lands the next round's artifacts in the previous round's folder. `<gate_round>`, the wrapper's `<log>`, the counter `<iteration>`, the next-free index `<test_fix_review_index>` and the answer pairs `<question_file>` / `<answer_file>` (bound by G.0's pending-answer arm) are neither kind: they are bound below, at their point of use. No step in this phase depends on any other phase of this file having run.

On the opt-in script-driven planning path the run driver, `devscene-run-driver`, walks `<scripts_dir>/flows/task_run_gates.graph.json` once every ledger entry before `G` is resolved. It derives `<gate_round>` exactly as G.0 does, and starts the round only on the arms that run G.1. It issues the main checkout's `launch-sandboxed-gates.sh <repo_root> <gate_key>_round_<gate_round>` itself, as a plain process outside any session's sandbox, and never runs the run form or `--wait` of the run copy's own `run-test-suite.sh`. It reads the round's verdict from the wrapper's lane files, checking STOP, the kill switch and PAUSE on every poll, and prints G.1's step-1 and step-4 lines byte for byte. On `pass` it ticks `G` alone with the ledger-flip commit and pushes, then goes on to Phase D's statistics (`## Phase D — Done` → its driver paragraph). On `fail` below `MAX_GATE_ROUNDS`, and on G.0's pending-answer arm, it runs G.2 and G.3 itself: the heartbeats G.2 and G.2.1 print, the `Park answer:` clause on the answer-mode writer and on each of its revisions, and the gate's next-free `<test_fix_review_index>` under G.2.1's cap of 5. It raises each G.2 escalation as its own park, naming the index under the clause, and raises the `fixable: 0` park, offering the two routes G.2 states, after G.3's commit and a push. After G.3 it re-derives the round as G.0 does. On G.0's tracked-with-a-`[ ]`-entry arm it runs G.4 itself: the unit loop's row `G.4` with no per-unit review step, and one commit and one push per finding, the `already_passing` close included. When no finding is open it re-derives the round and runs the next round's gates, as G.5 does. An answered park of a finding reaches that finding's next implementer, and is consumed once that finding's commit lands. A pair it passed to the writer is consumed once G.3's commit lands. On a `fail` at `MAX_GATE_ROUNDS` or later it raises G.1's round-cap park itself, and writes no plan. It hands the engine session off at `G` only on the launcher answering `in-session`, and that session runs this phase as written. STOP, the kill switch and a PAUSE during the wait each make the driver try to end the round's process group, which it finds and signals itself, best effort. A round the driver cannot end, or whose end it cannot confirm, is narrated, and the halt goes ahead. A session or driver failure leaves the detached round running, and G.0 on resume reuses its verdict or waits on it. A launcher refusal, or a lane with no run in flight after one relaunch, parks with the driver's own function-failure park, raised by the driver. Off that path, this phase runs as written above.

### G.0 Resolve the round

`<gate_round>` is derived from the tree, never carried in memory, so a resumed session derives the same round a straight-through one holds:

1. List this `<gate_key>`'s test fix plan indices — the files `<branch>_<gate_key>_round_<j>.md` directly under `<state_dir>/test_fix_plans/` — and which of them are tracked, with `git ls-files <state_dir>/test_fix_plans/`.
2. An index is **complete** when it is tracked, its readiness list has no `[ ]` entry — `grep -cE '^[0-9]+\. \[ \]' <index>` prints `0` — and it is **not pending an answer** (below). (Match the entry form, never a bare `[ ]`: the index's lead paragraph names the marker in prose.)
3. `<gate_round>` = 1 + the number of complete indices.
4. Then look at the index numbered `<gate_round>`, if one exists. Test the arms in this order:
   - **Pending an answer** — an answered `fixable: 0` park — the park G.2 raises on an `outcome` of `returned` whose `` `test-fix-plan-writer.fixable` `` is `0`. Resume at **G.2 for this round, in answer mode**; do **not** run G.1. Bind `<log>` to the path the wrapper writes for this round's label, `<state_dir>/test_run_logs/<sanitized branch>/<gate_key>_round_<gate_round>.log`, where the sanitized branch is `<branch>` with every `/` replaced by `-` (`<scripts_dir>/run-test-suite.sh` → the header comment opening `THE LOG IS VERSIONED PER ROUND` owns that shape). Bind the answer pairs — one `<question_file>` / `<answer_file>` per pair — to every pair `<park_answer_lookup>` yielded. A modified, uncommitted answer-mode revision carrying `[ ]` entries takes this arm, never the next.
   - **Tracked, with a `[ ]` entry** — a committed test fix plan still in flight. Resume at **G.4** on it; do not re-run the gates for this round.
   - **Untracked** — a draft that never converged. Run **G.1** for this round; G.2 rewrites the draft.
   - **None** → run **G.1**.

**Pending an answer.** An index is pending an answer when all of these hold:

- it is tracked;
- it is the highest-numbered index of this `<gate_key>` — an index with a higher-numbered one beside it already had its next round's gates run;
- its **committed** version has no readiness entry at all — `grep -cE '^[0-9]+\. \[[ x]\]'` prints `0` — and no `Park answer consumed:` line — `grep -c '^Park answer consumed:'` prints `0`;
- `<park_answer_lookup>` is not `none`, and running it for this index's repo-relative path yields at least one complete pair.

When `<park_answer_lookup>` is `none`, do not evaluate the last condition: the index is not pending an answer, and the arm never fires. The **committed version** is the working file when `git status --porcelain -- <index>` prints nothing; when it prints a line, apply both counts to the output of `git show HEAD:<index>`, and to nothing else.

**Which Phase G answers G.0 consumes.** G.0 passes a pair to `test-fix-plan-writer` only when its question file names the index's repo-relative `<test_fix_plan_path>` **and** that index is pending an answer when G.0 runs. Two kinds of park name it: the `fixable: 0` park from a G.2 without the `Park answer:` clause, and every park raised from an answer-mode G.2, whose pair is passed **together with** the original `fixable: 0` pair. Every other Phase G park leaves no index pending, so its answer is read by no agent and G.0 takes its other arms. A pair the lookup yields for an index that is not pending — its marker is present, or a later index exists — is already consumed and is passed to no one.

### G.1 Run the gates

Apply the safety contract's STOP check — and the PAUSE check, where the fork adds one after it — but **increment no counter and compose no prompt**: a gate run is a Bash command, not a dispatch. Then:

1. Print `[G · gates · round <gate_round>] → run-test-suite.sh`.
2. When `<gate_launcher>` is not `none`, issue it first, as one plain foreground command, with the label resolved, and read its one line:
   - `pending` — the round's gates started, or were already in flight, or had already finished with nothing outside the state directory changed since, under the launcher's own sandbox. Issue no run form; go to step 3.
   - `in-session` — issue the run form below.
   - **Refused at the permission layer** — the call was refused before it ran, with no output of the launcher's, because the profile predates the launcher. Issue the run form below.
   - **No stdout line** — the launcher refused with one stderr line. Take the no-verdict-line case below, and do not issue the run form.

   When `<gate_launcher>` is `none`, issue the run form: run `bash <scripts_dir>/run-test-suite.sh <gate_key>_round_<gate_round>` as one plain foreground command — no background option, no `timeout` argument — with the label resolved before the command is issued. The wrapper starts both gates as a process detached from this session and returns at once with `pending`. Where a run of this label is already in flight because an earlier session issued it — this session re-entered the phase after a pause or a stall-watchdog restart — it starts nothing and answers `pending` or that run's verdict. Where a run of this label already finished and nothing outside the state directory has changed since, it likewise starts nothing and answers that run's verdict (`<scripts_dir>/run-test-suite.sh` → the header comment opening `ONE RUN PER LABEL` owns when a finished run is reused). **This session issues the launcher, or the run form, once per label**: every later look at that label within the session is a `--wait`.
3. Collect the verdict. While the line is `pending`, apply the STOP check (and the fork's PAUSE check), still incrementing no counter, and issue `bash <scripts_dir>/run-test-suite.sh --wait <gate_key>_round_<gate_round>` as a fresh plain foreground command. Repeat until it prints `pass` or `fail <log>`: that line is the verdict.
4. Print `[G · gates · round <gate_round>] <the verdict line>`.

The wrapper runs the type check, then the suite, and its one line is the round's verdict for both: `pass` means both passed, or the type check was not run for `<none>` and the suite passed; `fail <log>` means at least one failed. You do not learn which — the log names it for `test-fix-plan-writer`.

- The number of `--wait` calls is not capped. Each call is bounded by the wrapper's wait slice, `pending` means only "call again", and the suite may take any length of time, so nothing here depends on a wall-clock constant being large enough. The STOP check on every re-issue is how a human ends the wait. It does not stop the suite, which runs on until it exits, and a re-entered Phase G collects that same run's verdict rather than starting a second.
- **A gate run in flight is never stopped or re-launched, whatever this session believes about a time limit.** No `kill`, no second run form for a label whose `--wait` says `pending`, no relaunch with a background option or a `timeout`. The run is not a tool task, so no tool-level limit applies to it (`docs/sandbox-verification.md` → BG2; Claude Code 2.1.309, macOS). The one exception is the run driver's own wait, which tries to end the round's process group on STOP, the kill switch or a PAUSE, best effort (`## Phase G — Run gates` → its driver paragraph); this bullet still binds every session.
- **Forbidden here, by name: a `Monitor`, a `sleep` of any length in your own command, and ending the turn with the run in flight.** (a) A silent session gives the watcher's stall watchdog no output, and a silence longer than `STALL_KILL_SECS` is exposed to a kill-and-resume (`<scripts_dir>/autonomous-watcher.sh` → `check_stalled_runs`). (b) The STOP and PAUSE checks run on each `--wait` re-issue and nowhere else in this wait. (c) The detached run is not a tool task, so nothing wakes the session when it finishes: with nothing pending, the turn's end is the process's end — `rc=0`, no `PAUSE_ACK`, ledger unfinished: `paused` (`unfinished`) (`docs/sandbox-verification.md` → BG1; `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` → §2.5, the paragraph opening *"A backoff is not a resumption mechanism, and neither is a `Monitor`."*). A pending background task or `Monitor` does wake the session when it ends (`docs/sandbox-verification.md` → BG5, BG6; Claude Code 2.1.309, macOS) — observed behaviour of one CLI version, not a mechanism this phase uses.
- A `--wait` refusal (no run in flight, nothing on stdout) is the no-verdict-line case below.

Branch on the verdict line:

- `pass` → leave the phase for **Phase D**, under the phase-boundary sentence that closes G.5.
- `fail <log>` with `<gate_round>` ≥ `MAX_GATE_ROUNDS` → `<escalate>`, naming the origin `Phase G gates`: the gates are not converging. Name every round's log path — `<log>` with its round number replaced by each `j` ≤ `<gate_round>` whose log exists — and the latest test fix plan index. State also when an answer leads to a fresh gate run:
  - The resumed phase runs the gates again only after one of two acts, done before the park is answered: a commit on this branch that changes something outside the state directory; or, where the cause was cleared outside the branch, deleting `<log>` with `.log` replaced by `.commit`, in the checkout this run executes in. Give that file's resolved path.
  - With neither, the resumed phase collects this round's `fail` again and raises the same escalation.
  - Both points above hold only where the checkout still holds that run's files. A run resumed in a new GitHub job starts from a new checkout, so it runs the gates again and needs neither act.

  Never delete that file yourself.
- `fail <log>` otherwise → bind `<log>` to the printed path and go to **G.2**.
- **No verdict line** — the launcher refused on stderr (step 2), or the wrapper, or its wait form, printed nothing on stdout → `<escalate>`, naming the origin `Phase G gates` and quoting the launcher's or the wrapper's one stderr line.

### G.2 Write and review the test fix plan

`iteration = 0`. Apply the **safety contract** (STOP check → increment counter → heartbeat → compose the prompt), then dispatch `test-fix-plan-writer`. Heartbeat: `[G · test-fix-plan · iter <iteration>] → test-fix-plan-writer  (#<total_dispatches>)`.

Prompt — `Earlier logs:` lists `<log>` with its round number replaced by each `j` < `<gate_round>` whose file exists, comma-separated, or `none`:

```
Write the test fix plan. Branch: <branch>. Test log: <log>. Earlier logs: <paths or none>. Output: <test_fix_plan_path>. Park answer: <question_file> + <answer_file>.
```

**The `Park answer:` clause** — the trailing sentence above, and the same sentence on the revision prompt below — is sent **only** on a G.2 entered from G.0's pending-answer arm (**answer mode**), and on every architecture-revision dispatch of that same G.2; omit it on a G.2 entered from G.1. Several pairs are separated by `; ` (`Park answer: <q1> + <a1>; <q2> + <a2>.`), every path repo-relative. You never open a question or answer file and never act on its content: you pass their paths to `test-fix-plan-writer`, and the answer reaches no other agent. A later park's question file names an earlier park by its question and answer paths alone, never by quoting or summarising either file.

Read the return — on this dispatch and on every revision dispatch below alike — as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states. Every escalation below names the origin `Phase G test-fix-plan-writer`:

- An `outcome` of `questions` or `blocker`, **without** the clause → `<escalate>`, carrying each `` `test-fix-plan-writer.questions` `` item verbatim or `` `test-fix-plan-writer.blocker` ``. It does not name the index — the planner wrote none. For `questions`, state also what an answer does to the gates. Where the run resumes in this checkout, an answer alone runs no gate: no agent reads it, and the resumed phase collects this round's `fail` again unless one of the two acts G.1's round-cap bullet names is done before the park is answered. Give the resolved path of that bullet's `.commit` file. A run resumed in a new GitHub job starts from a new checkout, so it runs the gates again and needs neither act.
- An `outcome` of `questions` or `blocker`, **under** the clause → `<escalate>` as above, also naming the index by its repo-relative `<test_fix_plan_path>`.
- An `outcome` of `returned` with `` `test-fix-plan-writer.fixable` `` `0`, **without** the clause → **G.3**, then `<escalate>`: nothing on this round's plan is the branch's to fix. Name the index by its repo-relative `<test_fix_plan_path>` and its `## Not fixable on this branch` section, and offer the routes below. No architecture gate runs for a plan with no fixes.
- An `outcome` of `returned` with `` `test-fix-plan-writer.fixable` `` `0`, **under** the clause → **G.3**, then **G.5** — the next round's G.1, with no escalation: the answer called for no code change, only a re-run.
- The third consecutive return that fails the check (`${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## A return that fails the check`) → `<escalate>`, naming the check that failed — and, **under** the clause, the index by its repo-relative `<test_fix_plan_path>`.
- Otherwise → the architecture gate.

**The `fixable: 0` park's routes.** The park offers these two answers and no other; `test-fix-plan-writer` carries out either in answer mode when the run relaunches on the answer (`${CLAUDE_PLUGIN_ROOT}/agents/test-fix-plan-writer.md` → `## Process` step 7):

- Authorise fixing named failures on this branch, naming each one: the writer moves each named failure into the readiness list.
- The cause was cleared outside the branch — the environment or a tool changed — so no code changes: the writer returns `fixable` `0`, and the next round's gates run.

Stopping the run is not an answer: a park left unanswered runs nothing, and a run is stopped through `<state_dir>/STOP` or the kill switch.
Going on to Phase D with the gate failing is not a route: `G` ticks only on `pass`, and Phase D halts while any entry is `[ ]`.

### G.2.1 Architecture gate over the test fix plan

**The architecture gate.** Apply the safety contract, then dispatch `architecture-reviewer` in plan-review mode. Heartbeat: `[G · test-fix-plan · arch · iter <iteration>] → architecture-reviewer  (#<total_dispatches>)`.

`<test_fix_review_index>` is the **next free index** in `<test_fix_review_folder>`, resolved immediately before **every** dispatch of this gate: `ls <test_fix_review_folder>` and take one past the highest `review_<n>.md`, or `0` when the folder is absent or holds none — never the counter `<iteration>`, which only caps the loop and titles the heartbeat. A draft round re-entered from **G.0** therefore adds files beside the earlier attempt's instead of rewriting `review_0.md`.

```
story_path: <test_fix_plan_path>
task_files_dir: <test_fix_findings_dir>
prompt_path: <log>
findings_folder: <test_fix_review_folder>
iteration: <test_fix_review_index>
```

(The `architecture-reviewer` saves its file on every review, findings or none, and creates `<test_fix_review_folder>` itself — do NOT `mkdir -p` here.)

Read the return as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states:

- An `outcome` of `PASS` → **G.3**.
- An `outcome` of `FAIL` → increment `iteration`. If `>= 5`, `<escalate>`, naming the origin `Phase G architecture-reviewer gate`, the latest `` `architecture-reviewer.findings_file` `` and the index's `## Rejected findings` section — and, **under** the clause, the index by its repo-relative `<test_fix_plan_path>`. Else run **G.2.2**.
- An `outcome` of `blocker`, or the third consecutive return that fails the check (`${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## A return that fails the check`) → `<escalate>`, naming the origin `Phase G architecture-reviewer gate`, quoting `` `architecture-reviewer.blocker` `` or naming the check that failed — and, **under** the clause, the index by its repo-relative `<test_fix_plan_path>`.

### G.2.2 Revise the test fix plan

Apply the safety contract, then dispatch `test-fix-plan-writer` — heartbeat as G.2's, at the new `iteration` — with this prompt, `<findings_file>` being `` `architecture-reviewer.findings_file` `` and the `Park answer:` clause under G.2's rule:

```
Revise the test fix plan at <test_fix_plan_path> per architecture findings: <findings_file>. Park answer: <question_file> + <answer_file>.
```

Parse its return as G.2 states, and re-run **G.2.1**.

### G.3 Commit the test fix plan

Issue, as **one** Bash call, alone — it stages the index, its per-finding folder and the G.2 review folder together, with no checkbox flip:

```
<commit_call> --unit review_plan_file --plan <test_fix_plan_path> --extra <test_fix_review_folder>
```

`--extra` is passed unconditionally, as in B.3: it commits the file of every gate review, the passing one's included. A plan returned with `fixable` `0` may never have reached the gate; the wrapper then skips the absent path with a warning. The fixed subject `chore: add code review for <branch>` is reused as-is, as in E.2. In answer mode the index is a **modified** tracked file, staged with any new per-finding files by the same call; its `Park answer consumed:` line guarantees it differs from its commit, so this path cannot yield `error: nothing to commit`. Then run **G.4** when the index has `[ ]` entries; `<escalate>` on a `` `test-fix-plan-writer.fixable` `` of `0` returned without the `Park answer:` clause; or go to **G.5** on one returned under it.

### G.4 Fix loop

Run **the unit loop of `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The unit loop`, substitution row `G.4`** — that row carries this round's test fix plan index as its readiness index and every other per-phase value the loop substitutes.

When the loop ends — every `[ ]` entry inside the test fix plan index's `## Phase 2 Readiness — Ordered Fix List` is `[x]` — go to **G.5**.

### G.5 Re-run, and the round cap

`MAX_GATE_ROUNDS = 5`. Increment `<gate_round>`, re-resolve the four test-fix paths through it, and return to **G.1**. The cap counts **gate runs**, not fix loops — the same five-iteration bound the plan-writing and end-of-branch review loops carry — so a branch gets at most four fix loops, and a `fail` on round 5 escalates without a fifth. The wrapper runs the suite even after a failing type check, so a round broken both ways yields one log and one fix plan for everything broken, and spends **one** of the five gate runs where fail-fast would spend at least two.

**An answered park never buys a fresh cap.** A round-cap park writes no index for its round, so on resume G.0 counts the four complete indices before it and yields round 5 — at least `MAX_GATE_ROUNDS`. The resumed phase runs the gates once more only where the finished run is not reused, which G.1's round-cap bullet says how to bring about, or where the checkout no longer holds that run's files; otherwise it collects the same `fail`. Either way a `fail` escalates again without another fix loop. A park from G.2 leaves its round's index absent or untracked, so the resumed phase re-enters that same round, where G.1 collects the finished `fail` unless something outside the state directory has changed since, and goes on to G.2; a `fixable: 0` park leaves a committed index with no `[ ]` entry, so the resumed phase runs the gates for the next round — unless its answer is present, when it resumes at G.2 for the same round and runs no gate, and the next round's gate run counts against the cap like any other.

Before you leave this phase — on `pass`, and before any durable phase-completion marker your fork records — run `## Phase boundaries`.

---

## Phase D — Done

This is the **last** phase, run after Phase G (Run gates).

On the opt-in script-driven planning path the run driver, `devscene-run-driver`, walks `<scripts_dir>/flows/task_branch_statistics.graph.json` once the ledger entries `G` and `Dd` are resolved. It dispatches one headless `statistics-plan-writer` session given D.1's dispatch block, then commits and pushes the file with `Ds` ticked in the same commit. When the writer returns an `outcome` of `not_written`, its return keeps failing the check, or the commit is refused, it logs the cause and ticks `Ds` alone; it parks for none of those. It then walks `<scripts_dir>/flows/task_improvement_observations.graph.json`, dispatching no agent: it writes the closing observations, then commits and pushes the file with `Do` ticked; a failed write or commit is logged and `Do` is still ticked. After the digest, it walks `<scripts_dir>/flows/task_run_complete.graph.json`, dispatching no agent, and no engine session follows. Where the engine session enters depends on `Dd`:

- **`Dd` still open**, as it is after the gates when `phases.docs` is on: the driver hands off at `Dd` before it writes any statistics. The engine session runs the docs phase, then D.1 itself if `Ds` is still open.
- **`Dd` resolved**: the driver runs the statistics step, then the observations step, then the digest step, then the run-complete step, and no engine session is launched.

On this path the engine session skips D.1 exactly when `Ds` is already resolved. Off that path, this phase runs as written below.

### D.1 Write the first branch-statistics file (pre-user-review)

Before assembling the Done summary, dispatch the `statistics-plan-writer` agent once to write the **first** branch-statistics file. At this point the workflow has produced its plans, the branch review, and the QA pass, but there is **no user review yet** — the agent owns the counting (recording the pre-user-review rate) and the output format.

Apply the **safety contract** (STOP-file check → increment counter → heartbeat → compose the prompt) before this dispatch, exactly like every other Phase-D-adjacent dispatch — it counts against `MAX_TOTAL_DISPATCHES`. Heartbeat: `[D · statistics] → statistics-plan-writer  (#<total_dispatches>)`.

Dispatch with the **first-write (pre-user-review)** prompt:

```
Write branch statistics. Branch: <branch>. Story index: <state_dir>/story_plans/<branch>_story_plan.md. Output: <state_dir>/branch_statistics/<branch>/statistics.md.
```

Parse the return — read it as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states:

- An `outcome` of `written` → keep `` `statistics-plan-writer.success_rate` `` and `` `statistics-plan-writer.statistics_file` `` for the Done summary. Do **not** open the written file to verify.
- An `outcome` of `not_written`, or the third consecutive return that fails the check (`${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## A return that fails the check`) → report `` `statistics-plan-writer.cause` ``, or the check that failed, in your own output, and keep it for the third arm of D.2's **Branch statistics** bullet — do not invent numbers. This is this dispatch's `error` route, and it is never `<escalate>`. This is **not** a halt: the flow continues into D.2.

**Write the dispatch-additions record.** `## Phase boundaries` above binds Phase D as it binds every other phase; the one ordering this phase adds is that anything added in Phase D itself is recorded **before** the D.2 summary below.

### D.2 Done summary

Emit the Done summary — a short summary. **Every figure in it is computed here by a named command, taken from an agent's contract return, counted off an artifact this session itself walked, or read from a committed artifact its bullet names; a number of any other provenance is not stated.** Where a figure's source is unreachable to this session — it re-entered after a pause and did not itself walk the phase — say **that** and name what is missing, never omit the bullet and never state a remembered number: an absent bullet and an unreachable figure are different facts. The bullets:

- Number of tasks completed in Phase A — the count of `[x]` entries in the story index's `## Phase 2 Readiness — Ordered Fix List` section, counted off the file rather than recalled, so a session that re-entered after a pause states the same figure a straight-through one does
- Whether Phase B converged on first attempt or after iterations
- Number of review items fixed in Phase C — the count of `[x]` entries in the code-review index's `## Phase 2 Readiness — Ordered Fix List` section, counted the same way
- **Business-parity review (Phase A1.5): N findings fixed** — or "passed clean (no parity findings)" if `business-parity-reviewer` returned an `outcome` of `PASS`, or "phase not enabled (authority: the `phases:` line the run's ledger recorded from `devscene.config.json`, or `devscene.config.json` `phases.parity` itself where this flow keeps no ledger)" if the configuration gate skipped it, or "skipped — seeded `[-]` at ledger creation (authority: `<state_dir>/flow_progress/<branch>_progress.md`)" if its entries are `[-]` and the recorded `phases:` line does not explain it. The configuration arm and the ledger-seeded arm are **not** interchangeable: the first is read off the recorded `phases:` line, the second only from a `[-]` that line does not explain — so never report one in the other's words
- **Architecture review (Phase A2): N findings fixed** — or "passed clean (no architecture findings)" if `architecture-reviewer` returned an `outcome` of `PASS`, or "skipped — seeded `[-]` at ledger creation (authority: `<state_dir>/flow_progress/<branch>_progress.md`)" if its entries are `[-]`
- **Skeptic review (Phase C2): N net-new findings fixed** — or "passed clean (no net-new findings)" if `skeptic-reviewer` returned an `outcome` of `PASS`
- **QA (Phase E): passed on round N, with X findings fixed across the rounds** — or "skipped (no UI-test plan for this branch)" if `<ui_test_index>` was absent, or "phase not enabled (authority: the `phases:` line the run's ledger recorded from `devscene.config.json`, or `devscene.config.json` `phases.qa` itself where this flow keeps no ledger)" if the configuration gate skipped it, or "skipped — seeded `[-]` at ledger creation (authority: `<state_dir>/flow_progress/<branch>_progress.md`)" if its entry is `[-]` and neither the recorded `phases:` line nor its `remote-skipped:` line explains it, or "already complete (every UI test was already `[x]`)" if the E.1 all-`[x]` short-circuit fired. The three exclusion arms are **not** interchangeable — an absent plan is this flow's own finding, the configuration a repository-level one read off the recorded `phases:` line (`## Phase E — QA testing` states the distinction), the ledger-seeded arm only a `[-]` the recorded block does not explain — so never report one in another's words. Where the recorded block carries the execution-environment skip (`${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` → `### 1.3`), this bullet is replaced by the driving fork's wording for it, and none of the arms above is used. Where E.0 step 3 reached its cannot-run arm — neither the `ps -p` probe nor the step-2 log was available — append `liveness unverified` and the one-clause reason to the **passed** arm, e.g. "passed on round 2, with 3 findings fixed across the rounds — liveness unverified: the probe was refused and the dev-server log unreadable". That clause qualifies the passed arm; it is **not** a fourth exclusion and never replaces one. Where the passing round carried `blocked` returns (E.2), append `; N test(s) blocked — Test <T> — <cause>[, …]` to the **passed** arm, one `Test <T> — <cause>` per blocked test, taken from the `qa-tester.blocked_tests.test_id` and `qa-tester.blocked_tests.cause` items; omit the clause entirely when N is 0. A session that did not itself walk the passing round takes `N` and the ids off the tree instead — the `**Test <T>**` entries still `[ ]` in `<ui_test_index>` (`grep -E '^[0-9]+\. \[ \]' <ui_test_index>`), which after a Round PASS are exactly that round's blocked tests — and writes each cause as `cause unreachable (session re-entered after the QA phase)`; it never omits the clause on the ground that it holds no list.
- **Run gates (Phase G): passed on round N, covering <gates_covered>, with X test fixes landed across the rounds** — `<gates_covered>` is taken from configuration, never from the log: "type check and tests", or, where `commands.typecheck` is `<none>`, "tests; type check not run (`commands.typecheck` is `<none>`)". `N` and `X` are both counted off the tree, so a resumed session states the same figures a straight-through one does: `N` is `### G.0 Resolve the round`'s derivation re-run here (1 + this `<gate_key>`'s complete test fix plan indices), `X` the count of `[x]` entries across those indices' `## Phase 2 Readiness — Ordered Fix List` sections (`grep -cE '^[0-9]+\. \[x\]'` per index). Where either cannot be counted — a listing or a count refused — say **that** and name the command, never a remembered number. Then report the gate runs this session saw go uncollected: append `; gate runs not collected: ` and one `round <j> — <stopped|re-launched|lost> — <evidence>` per event, comma-separated, where **stopped** is a tool-layer notification that a command carrying `run-test-suite.sh` was stopped, its status and message quoted; **re-launched** is this session issuing the run form for a label it had already issued it for; and **lost** is a `--wait` refusal for a label whose verdict this session never read. Where this session saw none, append `; gate runs not collected: none observed`. Where this session re-entered after a pause or a stall-watchdog restart, say that an earlier session's gate runs are unreachable to it — never `none` for them.
- **Branch statistics: `success_rate` (`pre-user-review`), written to `<statistics_file>`** — take the first arm that applies:
  - This session ran D.1 and it returned `written`: the `success_rate` and path from that return.
  - This session did not run D.1, and `git ls-files <state_dir>/branch_statistics/<branch>/statistics.md` prints that path: that path, and the `success_rate` headline read from the file's `## Summary`.
  - Neither: say "no branch statistics were written", with the cause where this session holds it; where it does not, say the cause is unreachable to this session
- **Corpus staleness: each entry's type and what it owes — a `stale-rule` entry's invalidated conventions document and the follow-up restatement it owes, an `undescribed-layer` entry's directory and the supervised remedy it owes** — taken from `` `task-plan-writer.corpus_staleness` ``, each entry summarised with its type as its first token, the way the writer emitted it. Say **"none reported"** when that field was absent or empty, and — when the planning half ran in an earlier session, so this session never saw that return — say **that**, never "none": they are different facts. After the plan writer's state, list each entry this session held from `` `branch-reviewer.corpus_staleness` `` and `` `skeptic-reviewer.corpus_staleness` ``, labelled with its reporter — `branch-reviewer` or `skeptic-reviewer` — and summarised the same way. This is a hand-off line, never a gate: corpus debt is a follow-up task's work, not a blocker on this branch
- **Dispositioned units: N — for each, the unit token (`Task K` / `Finding K`) it closed and the one-line cause it was dispositioned for** — or **"none"**. This bullet reports a set; it derives nothing and reads nothing. **(a) Handed over:** where this run's Phase-D improvement-observations intake step ran, print what it handed you — its `N`, and per unit that unit's token and cause. What it matched to find them is `${CLAUDE_PLUGIN_ROOT}/instructions/improvement_observations_instructions.md`'s to state, never restated here. The figure is the units **this run** dispositioned: a branch may carry an earlier engine's dispositions, which belong to that engine's own summary, so the hand-over arrives already narrowed to this run's readiness entries — report nothing beyond it. **(b) Witnessed:** where no such hand-over exists, the set is the units **this session itself** saw take `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `### The dispositioned outcome` — the loop named each on its step-6 progress line with the same cause it passed that unit's commit, so this session holds both facts already. Arm (b) is only for a flow that keeps no intake step, which over this core is also a flow with no pause/resume module and whose Phase D is therefore always in the same session as its unit loop; never carry it into a flow that can resume. Where this session can neither read a hand-over nor account for its own unit loop — it re-entered after a pause — say **that**, never "none": they are different facts. This bullet opens **no** reviewer findings file and scans **no** findings root, so `## What you must NOT do`'s path-only rule is untouched by it, gains no exception and needs none. This is a hand-off line, never a gate: a dispositioned unit is the operator's to settle, not a blocker on this branch
- **Branch delivery: N commits on `<branch>`, and whether they reached the remote** — both figures are **the branch's**, re-derived here at Phase D from the tree: on a **resumed** session re-issue both commands and state what they print, never a figure remembered from an earlier session and never a count of anything session-scoped such as this session's own commits or dispatches. The count is the output of one **plain, single-statement** `git rev-list --count origin/<default_branch>..HEAD`, with `<default_branch>` resolved to its config value **before** the command is issued, so the string reaching the tool layer carries none of `$(`, a backtick, `|`, `>` or `<`. **The base is the remote-tracking ref, not the local branch of the same name:** the outer loop cuts the branch from `origin/<default_branch>` (`create-worktree.sh`, cutting at the `origin/<default_branch>` commit as origin reports it: `<scripts_dir>/lib/harness-run-lib.sh` → `hr_run_trusted_base_var`) and advances only that ref — no shipped script ever fast-forwards the local `<default_branch>` — so a count against the local ref is the branch's own commits **plus** everything that ref is behind. Where that command **errors** because the repository has no `origin/<default_branch>` — a run started in place in an adoption with no remote — re-issue it once as `git rev-list --count <default_branch>..HEAD` and **say which base you used**, because that fallback is exact only while the two refs agree. The push state is the output of one plain, single-statement **bare** `git rev-list --count origin/<branch>..HEAD` (no `-C`, no pipe), with `<branch>` resolved **before** the command is issued: `0` means every commit reached the remote; N above `0` means N commits are **not** on the remote; an **error** because `origin/<branch>` does not exist means no push or fetch from this checkout has recorded the branch, so nothing was pushed. This read holds in a clone and a worktree alike, because it reads a remote-tracking ref every push keeps current, not the checkout's configured upstream. State what each command printed. Where either command fails or is refused, say **that** and name the command — never a remembered number in its place. This is a hand-off line, never a gate: an unpushed branch is a fact for the operator to act on, not a blocker on this branch
- The mandatory `📌 Dispatch additions: …` disclosure line, in the exact form `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## The disclosure line` gives it (including its `none` form, which is a normal outcome)
- Branch is ready for final review and PR

Confirm the dev server started in Phase E has been torn down.

Then close with `<next_step_note>`.

Then stop. Do not push, do not open a PR, do not run a final test command unless asked — Phase G is where the type check and the suite run.

---

## Stop conditions (halt and do NOT continue)

- **STOP file present** at `<state_dir>/STOP` (checked before every dispatch — see `## Safety contract` above). It halts exactly as that step words it: a plain report naming `<reentry_command>`, then stop — **never** routed through `<escalate>`, because a STOP file is a user-initiated stop, not a flow blocker.
- **`total_dispatches > MAX_TOTAL_DISPATCHES`** — global session ceiling exceeded. It halts exactly as `## Safety contract` step 2 words it: a plain report + stop, **not** an escalation — this flow does not park on a cap hit.
- Any implementer returns an `outcome` of `blocker`, or a return that fails the routing check a third time — halt and report it via `<escalate>`. **One exclusion:** a return the unit loop closes the unit on under `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `### The dispositioned outcome` — an `outcome` of `prohibited`, of `park_point_landed`, or on row `G.4` of `already_passing` — that loop continues past it, so this condition is not reached and nothing is escalated. Every other implementer stop halts here.
- Any review loop hits `iteration >= 5` without `PASS`, or a per-unit `layer-reviewer` returns an `outcome` of `blocker` or fails the routing check a third time — `<escalate>`, naming the latest findings file path on the iteration cap, and otherwise as `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `### Per-unit review step` states.
- Business-parity-review fix loop (Phase A1.5.3, the implemented-branch parity phase's fix loop) hits `iteration >= 5` on any item without `PASS` — `<escalate>`, naming the latest findings file path.
- Architecture-review fix loop (Phase A2.3) hits `iteration >= 5` on any item without `PASS` — `<escalate>`, naming the latest findings file path.
- Skeptic-review meta-review loop (Phase C2.2) or fix loop (Phase C2.4) hits `iteration >= 5` without `PASS` — `<escalate>`, naming the latest findings file path.
- **A reviewer returns `questions`** in Phase B or Phase C2 — commit the index it wrote, then `<ask>`; the flow continues only once the answers come back (`## Review questions — every one parks`).
- A commit call exits 1 or 2 (its `error:` line) — `<escalate>`. Exit 3 (`error: nothing to commit`) is no stop, and a landed exit 1 the wrapper re-synced reports exit 0.
- A file path you expected to exist (story index, per-task file, task prompt) is missing — `<escalate>`.
- **QA dev server fails to start** (E.0 `find-free-port.sh` exits non-zero / probe exhausted, the fail-loudly-on-a-taken-port start still fails after 3 attempts, or polling on `http://localhost:<qa_port>` never answers within the bound) — tear down any started server (`kill-dev-server.sh <qa_port>`), then `<escalate>`.
- **Any per-test `qa-tester` dispatch returns an `outcome` of `blocker`, or fails the routing check a third time** — an `outcome` of `blocked` is E.2's blocked arm, not a stop — tear down the dev server, then `<escalate>` the moment it occurs; do not let later per-test dispatches mask it.
- **QA re-test round cap exceeded** (`MAX_QA_ROUNDS = 3` rounds still `FAIL`) — tear down the dev server, then `<escalate>`, naming the latest merged QA-review index (`<qa_review_path>` as bound for that round).
- **Run gates round cap exceeded** (G.1: a `fail` at `<gate_round>` ≥ `MAX_GATE_ROUNDS = 5`) — `<escalate>`, naming every round's log path and the latest test fix plan index.
- **The Run gates wrapper prints no verdict line, or the gate launcher refuses** (G.1: the launcher, the run form or its wait form) — `<escalate>`, quoting its stderr line.
- **`test-fix-plan-writer` returns an `outcome` of `questions` or `blocker`, or fails the routing check a third time** (G.2) — `<escalate>`, carrying each `` `test-fix-plan-writer.questions` `` item verbatim or `` `test-fix-plan-writer.blocker` ``.
- **`test-fix-plan-writer` returns a `` `test-fix-plan-writer.fixable` `` of `0`** (G.2) on a dispatch **without** the `Park answer:` clause — commit the index (G.3), then `<escalate>`, naming its `## Not fixable on this branch` section. Under the clause it is no stop: commit the index (G.3) and continue to the next round (G.5).
- **The test fix plan's architecture gate** (G.2) hits `iteration >= 5` without `PASS` — `<escalate>`, naming the latest findings file and the index's `## Rejected findings` section.
- **Phase-D completion check fails.** Where this flow keeps its phase-progress record as a ledger, the check that runs before the terminal ledger flip finds an entry still `[ ]` — a phase that neither ran nor was authorised to be skipped — **or** the ledger's recorded `phases:` line disagreeing with the live `devscene.config.json` (`${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` → `### 1.8` owns the check, both fail arms and their remedies). Do **not** flip the terminal entry and do **not** emit the Done summary — `<escalate>`, naming every unresolved entry id and the phase each names. A flow that keeps no such ledger runs no such check, and this entry is inert for it.

On any Phase E halt, **tear down the background dev server** before stopping.

---

## What you must NOT do

- Do NOT read the contents of any reviewer findings file. The path is enough. **Narrow exception — E.2 QA aggregation only:** because the QA phase dispatches the qa-tester once per test (E.1), no single dispatch can produce the round-level index, so you read the qa-tester's **per-dispatch QA indices** (`qa_review_<iteration>_t<T>.md`) to lift their readiness entries + finding pointers into the merged round index. This is the *only* findings content you read directly, and only to merge — you still do not read layer-reviewer findings, code-review findings, or the per-finding QA detail bodies.
- Do NOT read the implementer's listed files to verify changes. The reviewer did that.
- Do NOT edit code or plan files yourself, not even trivial typos. Dispatch the appropriate implementer. **Narrow exception — E.2 QA aggregation only:** you assemble the merged round-level QA-review index (`<qa_review_path>`) from the per-dispatch indices, because it cannot exist before all per-test dispatches return and no per-test dispatch can write the cross-test readiness list. This is a workflow-document assembly, not an app-code or task-plan edit; it does not extend to editing the per-finding files, the UI-test plan, the story/code-review indices, or any app code — those still go through implementers/agents.
- Do NOT open a park's question or answer file before Phase D, and never compose a dispatch or a question file from its content. Its paths travel only in G.2's `Park answer:` clause and in a review answer re-dispatch's (`## Review questions — every one parks`).
- Do NOT bundle commits across tasks. One task = one commit. One review item = one commit.
- Do NOT skip Phase B because Phase A "looked clean." The general reviewer is scoped to find *cross-task* issues that the per-task reviewers cannot see (cumulative duplication, dead code introduced by an earlier task and orphaned by a later one, UX flow gaps).
- Do NOT modify the plan to reflect implementer-observed deviations. The implementer adds those notes itself; you just keep dispatching.
- Do NOT open a per-task / per-finding detail file to decide which layer agent to dispatch. The dispatch layer comes from the readiness entry's `_(layer: …)_` tag in the index — routing is an index-only operation. (You still pass `<task_file>` / `<finding_file>` to the implementer/reviewer; they read it to do the work. You never read it to route.)
- Do NOT execute this file without a fork's binding table. A **Mode-contract binding** — one of the names in `mode_contract.md`'s binding vocabulary, and in this file exactly the ones its own `## Mode contract — bindings this file uses` table declares — that is **used by a section you are executing** and that no fork has bound is a stop condition: halt and report rather than guessing a value. Two qualifiers, and both are narrow. **(i)** When this file is entered **by reference from another family's core**, the citing flow's own fork supplies the bindings, and a binding declared here for a section that flow never executes — `<planning_command>`, for instance, used only by `## Setup` — is **not** a stop condition for it (`mode_contract.md` rule (5)). **(ii)** Every **other** `<…>` name in this file is a **path placeholder**, **not** a binding, and resolves from the `## Setup` of the **flow's own entry core** — the core named by the fork the flow was dispatched via, however many core→core citations deep the text sits. A family-3 flow executing `## Phase E — QA testing` here therefore resolves its paths against **family 3's** `## Setup`, while a flow dispatched via one of this file's own forks resolves them against the `## Setup` in this very file. An unresolved path placeholder is **not** a stop condition — it means you arrived without your entry core's `## Setup`, so go read that Setup rather than halting.
- Do NOT add anything to a dispatch prompt beyond what its governing instruction defines and the one sanctioned `context_notes:` line. The rule — **Knowledge, not conclusions** — and the record you owe for every addition are canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md`; this list does not restate them.
