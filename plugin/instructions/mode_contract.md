# Mode contract — the named-binding vocabulary

A core leaves the names below open and your fork supplies their values. This file states what each binding means and where every other `<…>` name resolves.

---

## Resolved values

| Token | Class | How to resolve it |
|---|---|---|
| `<repo_root>` | derived at runtime | The absolute root of the checkout the flow is executing in. Take it from a **bare** `git rev-parse --show-toplevel` and build every literal path from it. Never nest the `$(…)` in another command, or carry it across Bash calls in a shell variable. |
| `<app_dir>` | config value | `devscene.config.json` → `appDir` — the app's directory inside the checkout, repo-relative. The binding `<app_root>` is built from it. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<reference_impl>` | config value | `parity.referenceImplPath` — the reference implementation this project is kept in parity with. Read **only** when `phases.parity` is `true`. |

---

## Binding vocabulary

| Binding | What it stands for |
|---|---|
| `<escalate>` | The flow's path for an **agent or flow blocker**. The flow does not continue. A `<state_dir>/STOP` or global `AUTONOMOUS_STOP` halt never goes through it: emit that halt's own message and name `<reentry_command>`. A `MAX_TOTAL_DISPATCHES` halt goes where your own core says, or your fork where the core states no cap. |
| `<ask>` | The flow's path when it **needs an answer before it can continue**. A supervised fork waits and resumes; an autonomous one parks. |
| `<park_answer_lookup>` | The procedure that yields the complete question/answer pairs of a park naming a given string — a Phase G park's `<test_fix_plan_path>`, or the orchestration core's review-question park's `Review park: <index path>` line — the command that finds the question files naming that index, plus the rule for when a printed question file has its answer — or the explicit value `none`, for a flow whose `<escalate>` writes no answer file. `none` is a value the fork states. Read on **re-entry**; unlike `<escalate>`, it never halts the flow. |
| `<gate_launcher>` | The command `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `### G.1 Run the gates` issues before the run form, so that the round's gates run where a detached worker survives — or the explicit value `none`. `none` is a value the fork states. |
| `<repo_root>` | Absolute root of the checkout the flow runs in — anchors `<reference_impl>` reads (only when `phases.parity` is `true`). |
| `<app_root>` | `<repo_root>/<app_dir>`, where the app's source sits. It is **not** a working directory: the configured commands and the wrapper paths run from `<repo_root>`. |
| `<per_unit_review>` | `on` \| `off` — whether the per-unit `layer-reviewer` step runs between implementer and the commit step. When it is `on`, the review-step body **and** its `iteration >= 5` convergence cap apply; that cap exists **only** when per-unit review is on. |
| `<commit_call>` | The wrapper prefix a commit step issues ahead of its `--unit` / `--artifact` arguments: the main checkout's `commit-on-branch.sh`, `--repo <repo_root>`, and `--push` where the flow pushes. It is a Bash call, not an Agent dispatch: it takes no safety-contract step and moves no dispatch counter. |
| `<reentry_command>` | The command named in halt / STOP messages ("… re-run X to continue"). |
| `<planning_command>` | The command that produces the plan a flow expects to already exist. |
| `<next_step_note>` | The terminal "optional next step" paragraph of a Done summary. |
| `<terminal_handoff>` | What happens when a writer/reviewer loop converges — present-and-stop, or emit-a-summary-and-fall-through. |
| `<existing_artifact_decision>` | How a flow decides what to do when its output artifact already exists on (re-)entry. |

---

## (1) No defaults

A fork binds every binding its core declares. An unbound one is a stop condition: halt and report, never guess. A path placeholder is not a binding and never halts the flow.

## (2) Read-order independence

Read both files: your fork's binding table and the core it names. Neither is complete alone.

## (3) Additions stay in the fork

Where your fork adds a step or an Override, apply it on top of the core.

## (4) Cores are literal-free

Where a core needs a command name or a machine path, it names a binding: take the value from your fork.

## (5) A core may cite another core

When a core sends you to another core's section, run it there under your own fork's bindings; a binding the cited core declares for sections the citing flow never executes is not a stop condition.

### Bindings vs. path placeholders

Both vocabularies are spelled `<…>`. A **mode-contract binding** is one of the names in the table above and resolves from the **citing flow's fork**. Every other `<…>` name a core or a cited file uses (`<branch>`, `<story_path>`, `<task_file>`, `<qa_review_findings_dir>`, …) is a **path placeholder**, and it resolves from the `## Setup` of the **flow's own entry core** — the core named by the fork the flow was dispatched via, regardless of how many core→core citations deep the text sits.

Only being the entry core gives a file ownership of a path placeholder.

**Worked example (two hops).** A user-review flow that reaches the orchestration core's `## Phase E`, and through it `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` row `E.3`, still resolves its path placeholders from the **user-review core's** `## Setup`.

**The reader's tell.** An unbound *binding* is a stop condition (rule 1). An unresolved *path placeholder* means the flow reached that text without its entry core's `## Setup` — the fix is to go read that Setup, not to halt.

Two cores define `<qa_review_findings_dir>` and `<qa_fix_findings_root>` differently, so always resolve them from your own entry core.

### Sanctioned cross-fork anchors

---

## Which files use this

Never bind `plan_orchestration_instructions.md` or `user_review_fixes_instructions.md` as a core: each is a supervised item loop, one item per session, with no phases and no binding table.
