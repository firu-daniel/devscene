# Run phases on graphs research — Commit, push and ledger tick

**Who reads this:** the maintainer settling #504 → `## Decide first` → **Commit, push and ledger tick**, and the planning sessions of the per-phase issues that copy the answer. **It owns:** where a commit and a push go on a phase graph (node or hook); what `commit-on-branch.sh` needs so that a phase's closing work and its ledger tick land in one commit; and how each commit or push failure is recovered. **It does not own:** the function node's declaration (fork 02); how the driver sequences phases, pins and rebuilds a walk (fork 01); the exclusive-resource rule for parallel commits (fork 05); the dispatch-additions record and the observations field (fork 04).

## How this was researched

Date: 2026-12-01, branch `chore_run_phases_graph_research` at `11cb8c03`.

Route: issues #504, #425 (with comments), #423 and #424; the wrapper, its library and `push-branch.sh`'s send-set code; the flow host's `host/{commit_points,planning_hooks,run_exits,observations,resume,re_entry}.py` and `commands/planning_driver.py`; GraphScene's `engine/{run_loop,set_execution,safety,attempts}.py` and `model/{hooks,execution}.py`; `scripts/flows/task_plan_writing.graph.json`; the plugin's ledger, orchestration, unit-loop and docs-engine instructions; the watcher's push-refusal, planning-driver and watchdog code. In revision, forks 01 and 05 for the shared resume rule.

`scripts/` and `cli/templates/scripts/` hold byte-identical copies of the wrapper and its library (`diff -q` printed nothing), so citations name `scripts/`. Nothing was run, and no web source was used: prior art is fork 06's.

Statements are **Documented** (a cited file says it), **Inference** (this fork's conclusion) or **Unverified**. An unlabelled sentence with a citation is Documented.

Searches that found nothing:
- No code in `devscene-flow-host/` reads a commit's `pushed:` line.
- No `--flip`-like flag or multi-artifact form exists in the wrapper.
- No artifact kind exists for a UI-test review round.

## 1. What exists today

### 1.1 The wrapper

**The forms.** `commit-on-branch.sh` has a plain form and five front-end forms: `--unit task`, `review_item`, `review_plan_file`, `ui_test_pass` and `--artifact <kind>` (`scripts/commit-on-branch.sh:249-254`, `:348-354`). A flag given twice is a usage error (`:536`), so one call commits one unit or one artifact kind.

**The return block.** The front end prints `commit_sha:`, `subject:`, `files_committed:`, `plan_flipped:` and `pushed:` (`:323-330`). It re-syncs a landed exit 1 and reports it as exit 0 (`:1162-1175`). The plain form instead leaves exit 1 ambiguous: it can mean a refusal or a landed commit (`:161-181`). Exit 3 is `error: nothing to commit` (`:330-332`).

**The readiness tick is already in the work commit.** `--unit task`, `review_item` and `ui_test_pass` flip the entry's `[ ]` to `[x]` as "the last step before the commit", and restore it if the commit is refused (`:285-294`, `:1018-1031`). The stage set is every path changed against the tip, plus untracked files (`:296-304`, `:907-912`). Only the plan, the detail file and the findings count as index-only (`scripts/lib/unit-commit-lib.sh:464-473`), so a ledger edited before a `--unit` call would be swept in as a *work* file.

**The phase flip is a second call.** The caller edits the ledger, then calls `--artifact ledger-flip --entry <id>` (`plugin/instructions/autonomous_pause_and_ledger.md:313-315`; in Python, `host/commit_points.py:113-136`). That commit stages only `<stateDir>/flow_progress/<branch>_progress.md` (`unit-commit-lib.sh:529-532`). `--entry` is accepted on every artifact kind (`commit-on-branch.sh:583-585`) but used only by `ledger-flip` (`unit-commit-lib.sh:502-504`).

**Idempotency.** `--unit task` exits 3 only when the entry is already `[x]` and the tree matches the tip (`commit-on-branch.sh:913-915`). Its other path is the hazard: an open entry over an empty diff ticks the entry and commits the index alone, with only a `staged: index-only` notice (`:913-948`; `plugin/instructions/unit_loop_core.md:100`).

### 1.2 The push and the guard

`--push` runs `push-branch.sh` after exit 0 or 3, never after a refusal (`commit-on-branch.sh:339-346`, `:997-1002`). `pushed:` is `yes`, `no` or `failed`, and `failed` covers five different lines (`:985-993`):
- a policy refusal (`refusing to push`);
- a deleted remote branch (`no longer has`, `push-branch.sh:576`);
- a non-git directory (`— nothing to push`, `:454`);
- a transient failure (`push failed for …`), after up to three attempts (`:27-44`).

**The guard.** `push-branch.sh` lists the commits to send with `rev-list refs/heads/<branch> --not <remote ref>` (`:599-606`) and refuses two kinds:
- commits that carry a credential (`:68-97`);
- commits that change a path under `HR_REMOTE_WORKFLOWS_DIR`, matched by the inline `first_workflow_path` (`:584-593`, refusal text at `:647`). The constant is `HR_REMOTE_WORKFLOWS_DIR='.github/workflows'` (`scripts/lib/harness-run-lib.sh:6213`).

Each refusal writes a record under `.git/harness-push-refusals/` (`push-branch.sh:86-89`). The watcher acts on every record, "whatever its reason": the run goes `failed` (`scripts/autonomous-watcher.sh:525-537`). The tick pass `kill -9`s a running session (`:5286-5309`), and after an engine exits the record "outranks every other outcome" (`:4325-4331`). **This failure is correct attack prevention and stays as it is** (settled by the maintainer).

**What is missing is look-ahead on the run side.** A run whose task edits a workflow file only learns that at its push, and then fails. The plugin meanwhile tells the orchestrator that a refused push "is never escalated" (`plugin/instructions/plan_orchestration_instructions_autonomous.md:67`, `:306`). Nor does the flow host read the push result: `commit_artifact` returns on the exit code alone (`devscene-flow-host/src/devscene_flow_host/host/commit_points.py:96-102`).

A remote job's `always()` step pushes after the session (`cli/templates/github/workflows/devscene-run.yml:1044-1051`).

### 1.3 Planning's hooks

The graph declares three hooks on two nodes:
- The plan round has `"after": ["commit_plan_round", "flip_ledger"]` (`scripts/flows/task_plan_writing.graph.json:135`).
- `ui_review` PASS and `ui_writer`'s `no_ui` pass the `P2` ledger passage into `convergence` (`:172-174`, `:189-191`).
- The terminal has `"before": ["flip_ledger", "commit_convergence"]` (`:212`).

`PlanningHooks` implements them (`host/planning_hooks.py:83-114`). So today:
- **P1** is a `plan-round` commit, then a separate `ledger-flip P1` commit.
- **Convergence is up to four commits**, in order: `ledger-flip P2`, `ui-test-plan`, `task-plan`, `ledger-flip P3`.

`P2` is therefore flipped **before** its artifact is committed, which breaks §1.2's rule that "every flip that carries an artifact … lands *after* the commit that made it durable" (`autonomous_pause_and_ledger.md:52-54`). There is no UI-test round commit: the UI-test drafts stay untracked until convergence (`docs/remote-execution.md:215`), and the artifact table has no such kind (`unit-commit-lib.sh:505-576`).

**Hook failures.** An exception from a hook "propagates out of run mode unchanged" (`graphscene/src/graphscene/model/hooks.py:13`). In the planning driver, `CommitPointError` is exit 2 (`commands/planning_driver.py:13-14`, `:170-173`), which the watcher reports as `planning driver failed` (`autonomous-watcher.sh:3985-3987`). Re-running is not the problem: round after-hooks and end before-hooks re-run on `continue_run`, and GraphScene leaves re-derivation to the host, "as the harness's round and ledger hooks are" (`graphscene/src/graphscene/engine/run_loop.py:49-51`, `:65-67`). Every planning commit hook is one of those two kinds, so **planning's commits are not lost after a crash**. What a hook lacks is an outcome: it cannot park, retry boundedly or route.

By contrast, a node's `Completed(outcome)` takes the outcome's edge. `Failed("agent")` is recorded as the failure outcome, and `Failed("infra")` is retried up to `max_attempts` (`graphscene/src/graphscene/engine/attempts.py:1-21`).

### 1.4 Resume today and in forks 01 and 05

The stall watchdog resets the tree with `read-tree --reset -u` (`autonomous-watcher.sh:5184-5209`; `harness-run-lib.sh:4599-4611`). The reset keeps untracked files, which `--unit task` sweeps in (`commit-on-branch.sh:910`), and it leaves the saved walk untouched.

Fork 01's **pin** is a copy of the walk taken after each landed commit, continued only when its commit equals `HEAD`; otherwise the walk is rebuilt from the ledger (`01-driver-shape.md:172-176`). Fork 05 rules that a restore throws the saved walk away (`05-runtime-sized-sets.md:193`).

## 2. Where the commit goes: a node, not a hook

| Criterion | Hook | Function node |
|---|---|---|
| Re-run after a crash | Round and end hooks re-run; a dispatch after-hook does not (`run_loop.py:49-51`) | The walk's `current`, or the pin's |
| Failure routes (park, bounded retry, back to work) | No: an exception, so driver exit 2 | Yes: an outcome or a `Failed` class |
| Ordering inside a set | After the join, one at a time (`run_loop.py:47-48`, `:277-286`) | Per member; needs fork 05's exclusivity |
| GraphScene change | None | The function node (fork 02), plus §2.1's flag |

**Proposal: every commit and every push is a function node.** The reason is routing, not durability. A refusal must park, a ref lock must retry within a bound, and lost work must go back to its work node, and the decided "same failure, retry and edge rules as dispatches" gives exactly that only to nodes. Commit and push are **two nodes**, one effect each, as fork 02's single-effect contract asks: `commit` runs the wrapper without `--push`, and `push` follows it. Hooks stay for effects whose failure is a defect. Inference.

### 2.1 The atomic-pair flag (keep, with limits)

Between a work node and its commit node the tracked tree is dirty. Under the resume rule (§5), a restore discards the live walk, so a PAUSE honoured there costs a re-run of the finished work node: up to one implementer or review dispatch. That cost lands on the decided "node boundary is the preferred stopping point" rule. Inference.

To avoid it, GraphScene adds one generic node flag, `atomicWithPredecessor`. When it is set, `clear_set` honours no PAUSE, and the host's boundary time check does not stop, before that node. STOP still applies. Limits:
- **Static check.** A flagged node has exactly one predecessor, and that predecessor is not flagged. So held nodes cannot chain, and PAUSE is deferred by at most one node, never starved.
- **Time check.** The host's boundary time check budgets a work node and its flagged successor as a pair.
- **Self-pause.** The job's 240-minute self-pause is a PAUSE file it drops (`devscene-run.yml:346-348`), so it is deferred by one node, not lost.
- **Hard kill.** The step timeout kills mid-anything (`docs/remote-execution.md:207`). The flag does not cover that case; the pin rule (§5) does.
- **Fork 05.** Inside an `each` member sequence, the member's commit node carries the flag. Fork 05's per-launch PAUSE check is then skipped for that one launch.

A commit takes seconds, so the deferral is short. Inference, Unverified by measurement.

## 3. One commit for the work and the tick

**`--flip <id>`** is added to every front-end form except `--artifact ledger` and `ledger-flip`:
- After every existing refusal and before the commit, the wrapper flips `- [ ] <id>.` to `- [x] <id>.` in the ledger.
- The ledger path comes from the main checkout's `stateDir` and the branch, never from an argument (`commit-on-branch.sh:261-265`).
- The ledger is staged as an index-only path (beside `plan_rel` in `ucl_stage_set`, `unit-commit-lib.sh:466-468`).
- It is restored on a refused commit, as the tick is (`fe_untick`, `commit-on-branch.sh:479-488`).
- `[-]` and a missing entry are refusals, because §1.5 forbids flipping `[-]` (`autonomous_pause_and_ledger.md:298-310`).
- The return block gains `ledger_flipped:`, and one lower-case body line `flow progress <id>` is added.
- On `--unit task` and `review_item` only, `--flip` is refused while the readiness index would keep a `[ ]` after the tick. That enforces "all `[x]`" for `A`, `C`, `A1.5f`, `A2f`, `C2f` and `R3`. It is not applied to `ui_test_pass`, because `E` may flip with blocked tests still `[ ]` (`plan_orchestration_instructions_autonomous.md:184`).

`--flip` is a new flag rather than a wider `--entry`: `--entry` is accepted and ignored today, so giving it an effect would change existing calls silently. Inference.

**The rule for the per-phase issues: the commit that makes a phase's last artifact durable carries that phase's flip.** Earlier commits of the phase precede it and re-run as exit 3. A phase whose closing step writes nothing flips alone through `--artifact ledger-flip`.

| Entry | Today | Proposed closing commit |
|---|---|---|
| Setup (ledger creation) | `--artifact ledger` (`autonomous_pause_and_ledger.md:315`) | unchanged: the ledger is the work |
| `P0` / `R0` | ledger edit, `ledger-flip` (`task_plan_writing_instructions_autonomous.md:169`); re-screened inputs commit as a gate (`plan_orchestration_instructions_autonomous.md:298`) | `--artifact rescreened-input --path … --flip P0`, or `ledger` alone when nothing was re-screened |
| `P1` | `plan-round`, then `ledger-flip P1` | `--artifact plan-round --round <n> --flip P1` on the converged edge |
| `P2` | `ledger-flip P2` first, then `ui-test-plan` | `--artifact ui-test-plan --flip P2`; on `no_ui`, `ledger-flip P2` alone |
| `P3` | `task-plan`, then `ledger-flip P3` | `--artifact task-plan --flip P3` |
| `A`, `C`, `A1.5f`, `A2f`, `C2f`, `R3` | last unit, then flip | the last unit's commit node with `--flip` |
| `A1.5g`, `A2g`, `Bg`, `C2g` | `review_plan_file`, then flip; flip alone on a clean PASS | `--unit review_plan_file --flip`; flip alone on a clean PASS |
| `E`, `R4` | last commit then flip, or flip alone | flip alone after E.2's verdict, which the blocked-test rule needs |
| `Bm`, `C2m`, `G`, `RG`, `D`, `R5` | flip alone | unchanged; `D` keeps §1.8's check before it (`autonomous_pause_and_ledger.md:393-409`) |
| `R1`, `R2` | `fix-plan-round`, `fix-plan`, then flips | `--artifact fix-plan-round … --flip R1`; `--artifact fix-plan --flip R2` |

Convergence drops from four commits to two. It would drop to one only with a form that commits two artifact kinds at once, which this fork does not propose. Inference.

**Two engines are already compliant; the docs phase needs a form.**
- **The docs engine already meets the rule.** Each entry's write, review and commit "flips its box in one commit" (`plugin/instructions/docs_orchestration_instructions_autonomous.md:59`, `:73-75`). But it uses the plain form plus a separate push (`:104-112`), so a node sees an ambiguous exit 1 and no return block. It needs `--unit doc --plan <checklist> --id <slug>`, and `ucl_index_kind` must learn to classify the docs checklist (format at `:34`), which is not a readiness index today.
- **The docs *phase* (Override H, `docs_phase_instructions.md`) is separate.** It commits one `docs: <doc_title>` per doc in the same plain form (`plan_orchestration_instructions_autonomous.md:306`), with no box to tick. It needs `--artifact doc --path <p>`, with the subject built from the doc's first heading, so it is "never from a caller's text" (`unit-commit-lib.sh:5-7`).

**`--require-work` (defence in depth).** The host passes it when **any layer node of the unit** recorded `implemented`; for a multi-layer unit there is one node per layer (`unit_loop_core.md:86`). The wrapper then refuses, before the tick, a `task` or `review_item` stage set with no work file. The node maps that to `no_work`, whose edge returns to the unit's first layer node. `prohibited` and `already_passing` legitimately commit index-only (`:145`, `:151`), so the flag is not passed for them. Artifact commit nodes have no such guard. The pin rule (§5) is what keeps them from running over a restored tree. Inference.

## 4. Failure recovery

### 4.1 The commit node

| Wrapper result | Node result | Edge |
|---|---|---|
| exit 0 | `Completed("committed")` | `push` |
| exit 3 | `Completed("committed")`: the commit already landed (`commit-on-branch.sh:913-915`) | `push` |
| ref lock: the existing internal case 4, "moved under this wrapper, or its ref could not be locked — no commit made" (`:1150-1151`), today folded into exit 1 | `Failed("infra")`, bounded retry | — |
| other exit 1, exit 2 | `Failed("agent", <error: line>)` | park |
| `--require-work` refusal | `Completed("no_work")` | the unit's first layer node |
| landed, but `plan_flipped`, `ledger_flipped` or `files_committed` is not what the node expected | `Completed("landed_wrong")` | park naming `commit_sha:` |

The ref-lock change only **exposes** the existing case 4 as its own front-end exit; the plain form's exit map is unchanged. Exit 1 and 2 follow `unit_loop_core.md:97` ("**1 or 2** — the `error:` line it prints `<escalate>`s"), with a park in place of `<escalate>`. §1.6's "re-run it as a plain single-statement command" (`autonomous_pause_and_ledger.md:339-340`) is an orchestrator instruction that goes away with the orchestrator. A landed commit is never repaired (`:342-347`).

### 4.2 The push node and the pre-push check

The push node runs a **pre-push check** first. Proposed shape:
- One library helper, say `hr_send_surface_var <main_top> <branch> <remote>`, holds the `rev-list` send set and the `HR_REMOTE_WORKFLOWS_DIR` match. Both `push-branch.sh` (replacing `first_workflow_path` and the `rev-list` at `:584-606`) and the node call it, so the two cannot drift.
- Whether the protected set behind `hr_run_surface_check_var` (`harness-run-lib.sh:4437-4447`) belongs in that helper is left open. `push-branch.sh` does not refuse on it today.
- **On a hit**, the commit stays local and the node returns `Completed("push_held")`. Its edge goes to a park terminal, which writes a clarification naming the workflow paths and asking the person to review and push them by hand in a supervised session. After the answer, the resumed drive's `push` node finds nothing to send and continues. That matches `push-branch.sh`'s own way on: once pushed by hand, a commit "is no longer among the commits to send" (`push-branch.sh:115-117`).
- **The credential scan is not pre-checked and never parks.** A credential hit stays a refusal that fails the run, as today (`:68-97`).
- **A refusal that still reaches `push-branch.sh`** means the pre-check missed. The run fails, unchanged: the watcher's `check_push_refusals` and `classify_run_exit` are not touched.

The push result is then split, which means `pushed:` gains values in the front-end forms and `commit_points.py` reads the return block:

| Line (`commit-on-branch.sh:985-993`) | Proposed value | Node result |
|---|---|---|
| none | `yes` | `Completed("pushed")` |
| `push failed for …` | `failed` | `Completed("pushed")` plus an observation; the next `push` node or the job's `always()` step carries it |
| `no longer has` | `gone` | `Completed("branch_gone")` → stop: a run must not keep working on a branch its remote deleted (`push-branch.sh:46-61`) |
| `refusing to push`, `— nothing to push` | `refused` | `Failed("agent")` → fail; the watcher already fails the run on the record |

Best-effort records keep "logged, never a gate" (`plan_orchestration_instructions_autonomous.md:288`, `:293-295`). Their node maps every failure to `Completed("skipped")` after reverting its own edit, as `host/observations.py:164-172` does. Inference throughout §4.2.

## 5. Resume

One rule, shared with forks 01 and 05: **any tree restore, by the driver or by the watchdog, discards the live walk.**
1. **Publish first.** On every drive, each phase graph begins with the `push` node as `publish`. It is the same callable, pre-check included. This is fork 01's "a landed but unpushed commit in the same checkout is pushed first" (`01-driver-shape.md:184`), so the synthesis names one node.
2. **Restore if dirty.** If the tracked tree is dirty, restore it to `HEAD`. Also remove untracked, non-ignored paths outside `<stateDir>/`, except in a planning phase, whose untracked drafts are what `round_resume` reads (`host/resume.py:59-106`). The live walk is discarded.
3. **Continue from the pin, or rebuild.** Continue only from fork 01's pin, and only when its commit equals `HEAD`. Otherwise the phase's entry rule rebuilds from the committed ledger and detail index, extending `decide_planning_entry` (`host/planning_entry.py`).

The watchdog's `hr_run_reset_var` must discard the live walk too, or leave it to the pin check. The pin check makes that automatic: after a reset, the live file is never read. Inference.

How the hard cases come out:
- **Killed mid-work-node.** The tree is restored and the walk rebuilt; the unit is still `[ ]`, so the work node re-runs.
- **Remote job cut between work and commit.** The new job's tree is clean. The pin's commit equals `HEAD`, and the pin is at the work node, so the work re-runs. Without the pin rule, the carried live walk would sit on the commit node and tick an empty unit (§1.1). `--require-work` stays as a second guard.
- **Commit landed, pin lost.** `HEAD` differs from the pin, so the walk is rebuilt from the ledger. That is exact, because the closing commit carries its tick.
- **Commit landed, not pushed.** `publish` pushes it.
- **Retry after a partial effect.** The wrapper is safe in every window: a tick left uncommitted is committed with the work on the next call and reported `already-[x]` (`commit-on-branch.sh:949-951`).

Unverified: whether removing untracked files in a run copy is allowed, given "No `rm` in the headless run" (`autonomous_pause_and_ledger.md:688`). That rule binds sessions, and the driver is not a session, but it was not checked.

## 6. Planning and the unit loop

**Planning.** The three hooks become the nodes of §3's `P1`–`P3` rows when planning joins the sequence (fork 01), changing its graph and `CORE_FOR_FLOW` row. The pause and park `plan-round-partial` commits stay run exits (`host/run_exits.py:413-419`). The user-review fix-plan fork's Overrides 3, 5 and 6 (#425) go straight to nodes.

**The unit loop.** One `layer-implementer` node per layer (decided), then one `commit` and one `push` node per unit (`unit_loop_core.md:86`). The commit is today's step 5 (`:87-97`) plus `--require-work` and `--flip`; step 6's notices become narration and observations (`:100`).

## Proposed decision

- **Commit and push are two function nodes** after each work node or set. A hook re-runs after a crash where the host re-derives it (`graphscene/src/graphscene/engine/run_loop.py:49-51`, `:65-67`), but its failure cannot route: it ends the drive as exit 2 (`devscene-flow-host/src/devscene_flow_host/commands/planning_driver.py:13`). Nodes park, retry boundedly and route back to work (`graphscene/src/graphscene/engine/attempts.py:1-21`).
- **The wrapper gains `--flip <id>`**, which ticks the ledger in the same commit. The commit that makes a phase's last artifact durable carries the flip; a phase with no closing artifact flips alone. It refuses `[-]`, and on `task` / `review_item` it refuses while the index keeps a `[ ]`. Planning's convergence goes from four commits (`ledger-flip P2` before its artifact, `ui-test-plan`, `task-plan`, `ledger-flip P3`; `scripts/flows/task_plan_writing.graph.json:212`, `host/planning_hooks.py:99-114`) to two: `ui-test-plan --flip P2` and `task-plan --flip P3`.
- **The wrapper also gains** `--require-work`, a front-end exit for the existing ref-lock case, the `pushed:` values `failed` / `gone` / `refused`, `--unit doc` for the docs engine, and `--artifact doc` for the docs phase.
- **Push refusals.** The guard and the watcher's failure stay unchanged; the credential refusal stays a failure. A shared helper for the send set and the workflow match lets the `push` node detect a workflow change before pushing. It then keeps the commit local and parks, asking for a supervised push, and resumes after the answer.
- **Resume.** Any restore discards the live walk. The drive publishes first, restores a dirty tree, and continues only from a pin equal to `HEAD`; otherwise it rebuilds from the ledger and detail index.
- **GraphScene** gains one flag, `atomicWithPredecessor`, under §2.1's limits. It costs the decided boundary rule at most one node of PAUSE deferral, and saves re-running a finished work node.
- **Changes by party.** **devscene:** the wrapper, library and `push-branch.sh` (shared helper); the plugin's §1.2 / §1.6, Override G, commit points 9, 16, 18 and the "never escalated" sentences. **devscene-flow-host:** the commit, push and restore callables; `PlanningHooks` retired; the planning graph and `core_agreement.py`. **graphscene:** the flag and its check.

## Dependencies on other items

- **Function nodes (02):** assumes callables that return `Completed` or `Failed` under the same `AttemptBook` and edges, and can read the unit's recorded layer outcomes for `--require-work`.
- **Driver shape (01):** assumes the pin after each landed commit, the restore-discards-walk rule, the entry rule rebuilt from the ledger, and a park terminal the watcher classifies as `parked`. The watchdog's reset must not leave a live walk that is continued; the pin check covers it.
- **Run-time-sized sets (05):** parallel members' commit nodes need fork 05's exclusivity. Case 4's `infra` retry is a fallback, not a lock. `--flip` on a wave's last member is decided after the join.
- **Orchestrator judgement (04):** the dispatch-additions record that today commits before each flip (`plan_orchestration_instructions_autonomous.md:188`) either goes away or becomes a best-effort node before the closing commit.

## Open questions

- **Settled by the maintainer:** a refusal by the push guard fails the run. The run pre-detects workflow changes and parks for a supervised push. The credential case never parks.
- Does the pre-push helper also match the protected set behind `hr_run_surface_check_var`, or only the workflow prefix that `push-branch.sh` refuses today?
- Is removing untracked files on restore allowed and wanted in a run copy?
- Is the `flow progress <id>` body line wanted, or is the ledger diff enough? Nothing found parses commit bodies for it.
- Real-run checks owed: a remote job cut between a work node and its commit node, resumed through the pin; and a task editing `.github/workflows/`, which should park before any push.

## Fork verdict

Commits and pushes belong on function nodes, because a hook cannot route a failure; planning's hooks do not lose commits. The wrapper lacks the phase flip in the work commit, a push result split by cause, and a guard against ticking a lost unit. Planning breaks the one-commit rule today: up to four commits at convergence, `P2` flipped before its artifact. Resume follows forks 01 and 05: a restore discards the live walk. The push guard's failure stays; a pre-push check parks before a workflow change reaches it. Confidence is high on today's behaviour, cited to the line, and medium on the new flags and helper, which no run has exercised.

## Review response

- MF1 — applied. §1.2 and §4.2 rewritten: the guard, `check_push_refusals` and `classify_run_exit` are unchanged; a pre-push check through one shared helper parks before the push; the credential case stays a failure; the watcher changes and the `push_refused → park` row are removed; Open question 1 is recorded as settled.
- MF2 — applied. §5 adopts "any restore discards the live walk", continues only from fork 01's pin and otherwise rebuilds through the entry rule extending `decide_planning_entry`. "Do not restore" is dropped, and the watchdog reset is covered under Dependencies.
- MF3 — applied. Checked against `task_plan_writing.graph.json:172-174`, `:189-191` and `:212`: convergence is up to four commits with `P2` flipped first. Rows changed to `ui-test-plan --flip P2` and `task-plan --flip P3`, four to two; the decision and verdict corrected.
- SF1 — applied. Renamed `atomicWithPredecessor`; the cost to the boundary rule is labelled; added the static check, pair budgeting, the self-pause deferral (`devscene-run.yml:346-348`) and the fork 05 interaction; the hard kill is left to the pin.
- SF2 — applied. Defined as "any layer node of the unit recorded `implemented`"; the pin is named as the guard for artifact commit nodes.
- SF3 — applied. The `[ ]` refusal is limited to `task` and `review_item`; `E` / `R4` flip alone after E.2.
- SF4 — applied. Added `gone` (stop) and `refused` (fail) beside `failed`; `— nothing to push` is mapped to `refused`, since `push-branch.sh:454` shows it is a non-git-directory fault.
- SF5 — applied. The hook case now rests on routing, and states that planning's commit hooks re-run (`run_loop.py:65-67`).
- SF6 — applied. The citation is now `unit_loop_core.md:97`, and §1.6's re-run is noted as retired with the orchestrator.
- SF7 — applied. Read the docs checklist (`:34`, `:59`, `:73-75`, `:104-112`); the docs engine is separated from the docs phase, with a form proposed for each.
- SF8 — applied. The timing claim is labelled Inference/Unverified, and the remote-carry claim is reworded to what `remote-execution.md:215` states.
- SF9 — applied. §1 condensed, §1.4's restatement removed, and the party list and verdict shortened.
- NtH1 — applied. Setup's `ledger` and the `P0` / `rescreened-input` rows are added to the table.
- NtH2 — applied. Case 4 is described as exposed, not new.
- NtH3 — applied. `publish` is the `push` callable and named as fork 01's step.
