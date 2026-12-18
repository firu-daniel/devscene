# Autonomous orchestrator loop

Autonomous variant. Run `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` Phases **A → A1.5 → A2 → B → C → C2 → E → G → D** verbatim by reference, with the bindings below and the overrides that follow them.

---

## Resolved values

Mode-contract **bindings** are the values this fork supplies to the core. **Path placeholders** (`<branch>`, `<code_review_path>`, `<parity_review_path>`, …) resolve from the core's `## Setup`. The tokens below resolve from the runtime or from the adopting repository's `devscene.config.json`.

| Token | Class | How to resolve it |
|---|---|---|
| `<repo_root>` | derived at runtime | The absolute root of the checkout this run is executing in. Take it from a **bare** `git rev-parse --show-toplevel` and build every literal path from it. Never nest the `$(…)` in another command, or carry it across Bash calls in a shell variable. |
| `<MAIN_REPO>` | derived at runtime | The main checkout — the path a bare `printenv DEVSCENE_MAIN_REPO` prints, else the path `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` resolves, and a stop with its sentence when it resolves none. Spell it as a literal absolute path in the command, never through a substitution or a variable. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<app_dir>` | config value | `appDir` — the app's directory inside the checkout, repo-relative. The **binding** `<app_root>` below is built from it (`<repo_root>/<app_dir>`). |
| `<scripts_dir>` | config value | `scriptsDir` — the directory the wrapper scripts this file invokes by path live in. |
| `<test_cmd>` / `<typecheck_cmd>` | config value | `commands.test` / `commands.typecheck`. Each **normally** holds the repo-relative wrapper invocation — `bash` followed by that wrapper's path under `<scripts_dir>`. **Run the configured string as-is**: never rebuild it from its parts, and never write an absolute path in its place. If that call is **refused**, run `bash <scripts_dir>/<name>.sh` instead and report in your return which string you ran. Where `commands.typecheck` holds exactly `<none>`, the repository states it has no type check: **run nothing for that gate** — substitute no tool of your own — and record it as not run, never as a pass. |
| `<protected_branches>` | config value | `protectedBranches` — the branches the commit wrapper and the `git-commit-branch-guard.sh` hook refuse to commit or push to, and the branches the hard boundary below forbids merging into. The effective set is these together with the branch `defaultBranch` names. |
| `<parity_vocabulary>` / `<reference_impl>` | config value | `parity.referenceName` / `parity.referenceImplPath` — the name of the reference implementation this project is kept in parity with, and the path to it. Read **only** when `phases.parity` is `true`. `<reference_impl>` may resolve to `<repo_root>` itself — a reference implementation living in the same repository as the project kept in parity with it — which is what makes `## Override A`'s "this run copy's own source" sentence true in that case. |
| `<docs_root>` | config value | `docs.root` — the documentation corpus `## Override H`'s docs phase writes into. Read **only** when `phases.docs` is `true`. |

---

## Mode contract — bindings

One row per binding declared in `plan_orchestration_instructions_core.md` → `## Mode contract — bindings this file uses`, carrying **this flow's value**.

| Binding | Value for this flow |
|---|---|
| `<escalate>` | **The clarification reroute — park and yield.** Stated in full in the **`<escalate>` — the clarification reroute** subsection below. |
| `<ask>` | **The same clarification reroute, unconditionally.** Stated in the **A review question.** paragraph of the **`<escalate>` — the clarification reroute** subsection below. |
| `<park_answer_lookup>` | `grep -rlF --include='question_*.md' '<test_fix_plan_path>' <state_dir>/clarifications/<branch>/` — it searches the branch's directory and its `answered/` archive in one pass, and a directory that does not exist yields no pair; each `question_<n>.md` it prints is a complete pair only when `answer_<n>.md` sits in the same directory. Which park's file names the index: **The Phase G answer lookup.** in the **`<escalate>` — the clarification reroute** subsection below. For a review park, the same command takes the string `Review park: <index path>` in place of `'<test_fix_plan_path>'`, `<index path>` being the review index's repo-relative path. |
| `<gate_launcher>` | **By entry point** — the two the engine command's `## Two entry points, one engine` names. **Headless / watcher entry point:** `bash <MAIN_REPO>/<scripts_dir>/launch-sandboxed-gates.sh <repo_root> <gate_key>_round_<gate_round>` — `<MAIN_REPO>` and `<repo_root>` each spelled as the literal absolute path it resolves to, with no `$` anywhere in the command. **Manual / interactive entry point:** `none` — the core's G.1 issues the run form directly. Never issue the launcher here, in the main checkout or in a run copy. |
| `<repo_root>` | The **current run copy** root, never the main checkout — resolved exactly as `## Resolved values` above states, and written `$REPO_ROOT` in the paths below; the commit and push wrapper invocations spell it as the literal path it resolves to. Derive it **once at session start**. |
| `<app_root>` | `APP_ROOT=$REPO_ROOT/<app_dir>`. It is **not** a working directory: run every configured `commands.*` string, `<typecheck_cmd>` and `<test_cmd>` included, from `$REPO_ROOT`, exactly as written. Take any other package script the flow needs from its own `commands.*` key, and never invoke the underlying tool directly. |
| `<per_unit_review>` | **`off`** — the per-unit `layer-reviewer` step does **not** run between implementer and the commit step, and its `iteration >= 5` convergence cap does not apply. |
| `<commit_call>` | `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --push` — the prefix of **every** commit this flow lands, ahead of the call's `--unit` / `--artifact` arguments. Stated in full in the **`<commit_call>` — the main checkout's wrapper, with `--push`** subsection below. |
| `<reentry_command>` | `/devscene:branch-start-plan-autonomous` |
| `<planning_command>` | `/devscene:branch-start-plan-autonomous` |
| `<next_step_note>` | **Optional next step.** If you have observations after your hands-on review, drop them with `/devscene:branch-user-review <branch>: <your observations>` — see `${CLAUDE_PLUGIN_ROOT}/samples/sample_user_review.md` for the shape of a usable list. This orchestrator does NOT auto-trigger the fix cycle. |

### `<escalate>` — the clarification reroute

When an agent is genuinely blocked, first apply the **ask-vs-assume policy** (`${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy`). Three cases escalate without consulting it: the Phase-D completion check of canonical-doc `### 1.8` (`## Override G` below), a workflow park point (**A workflow park point.** below), and a `layer-implementer` blocker, which that agent returns only after applying the policy itself (`${CLAUDE_PLUGIN_ROOT}/agents/layer-implementer.md` → **Ask or assume.**). In those cases, and when the policy says *ask*, act by **entry point** (the engine command's `## Two entry points, one engine`):

- **Headless / watcher entry point:** write **every** blocker of this park into **one** self-contained `<state_dir>/clarifications/<branch>/question_<n>.md` inside this run copy, in the canonical format (`${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_autonomous.md` → `## Clarification channel — file format`), emit a one-line `PARKED: <branch> — N question(s) at <state_dir>/clarifications/<branch>/` to the run log, then **end the session.** Do NOT spin, poll, sleep-loop, or re-dispatch. An answered pair returns through the planner's Override 2(a) in that same file, except two kinds: a pair whose question file names an origin that opens `Phase G` (**The Phase G answer lookup.** below), and a pair whose question file names the origin `Phase B review questions` or `Phase C2 review questions` (**A review question.** below).
- **Manual / interactive entry point:** surface the questions **live** to the user for inline answering. Write no file.

**A workflow park point.** A `` `layer-implementer.blocker` `` that opens `workflow park point: ` (`${CLAUDE_PLUGIN_ROOT}/agents/layer-implementer.md` → **A workflow park point, in every mode.**) always parks. Headless, the park's `question_<n>.md` holds, in the canonical format: an origin line naming `layer-implementer` and the per-task file the blocker names; then that per-task file's `### Workflow change (applied by hand)` section, copied verbatim from that path, heading line included; then one `## Q1 — Is this workflow change committed and pushed on <branch>?` section. That section states the hand route below as an action to take before answering, never as an answer channel, and names no command inline: any command it names sits in its own fenced block, one command per line.

- **In a local run:** check out `<branch>` in the main checkout as it stands after the park — the watcher has already synced the run's commits into it — commit the change on top of that tip, push it by hand, then switch the main checkout back off `<branch>`. When you answer, neither the main checkout nor any checkout of it has `<branch>` checked out, and the main checkout's `<branch>` is strictly ahead of the run copy. A commit made in any other clone, or on another base, never reaches the run copy.
- **In a GitHub Actions job:** commit the change on `<branch>` in any checkout and push it by hand.

In both modes the section says to answer only after the push, and that an answer alone changes nothing: the resumed run checks the branch tip and parks again if the change is not there. The manual / interactive entry point surfaces the same section and route live and writes no file.

**A review question.** `<ask>` resolves to this same reroute, without consulting the ask-vs-assume policy. Headless, the park writes one `question_<n>.md` in the canonical format: it opens with the origin line, spelled byte for byte as one of the two literals the core names — `Phase B review questions` or `Phase C2 review questions` — then the `Review park:` line, then one `## Q<k> — <the item's first line>` section per item, carrying the rest of the item verbatim. The resumed session reaches the core's answer re-dispatch (`${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every one parks`) only through `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` §1.7's resume point, `Bg` or `C2g` still `[ ]`; no other step reads the answer. The manual / interactive entry point surfaces the items live and writes no file.

**The Phase G answer lookup.** A Phase G park's question file names an origin that opens `Phase G` — `Phase G gates`, `Phase G test-fix-plan-writer` or `Phase G architecture-reviewer gate` — and, for the parks `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round` → **Which Phase G answers G.0 consumes.** names, the index's repo-relative `<test_fix_plan_path>`, the string the `<park_answer_lookup>` row greps for. The **manual / interactive** entry point writes no files, so the lookup finds nothing there and G.0 behaves as it does with no park.

### `<commit_call>` — the main checkout's wrapper, with `--push`

**Every** commit this orchestrator lands is one Bash call beginning with this value: the unit loop's step-5 `--unit task` / `--unit review_item` call, the core's `--unit review_plan_file` and `--unit ui_test_pass` phase commits, and this fork's own `--artifact` commits (Override D, Override G, Override L).

- **The call names `<MAIN_REPO>`'s copy of the wrapper**, because that copy runs outside the sandbox; the run copy's own copy stays sandboxed and cannot move the branch (`${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` §1.6).
- **Every placeholder in the call is spelled literally** — `<MAIN_REPO>`, `<repo_root>` and each argument written as the text it resolves to, with no `$` anywhere in the command — and the call is issued once, alone (§1.6).
- **The push is best-effort inside the wrapper.** `--push` pushes the run branch after exit 0 or exit 3, never after a refusal; no `pushed:` value undoes the commit, and none is escalated: `refused` is the push guard's refusal, whose record fails the run through the watcher (§1.6).
- **A no-commit return does nothing beyond what the wrapper states.** `error: nothing to commit` (exit 3) commits nothing and pushes only commits already landed; a `ui_test_pass` call for an already-`[x]` test whose review file is unchanged ends this way too.

---

## Override A — worktree-relative reads

`<repo_root>` and `<app_root>` above rebase every `<app_dir>`-rooted path the core names — and, when `phases.parity` is `true`, every `<reference_impl>`-rooted one. Three facts those two bindings do **not** carry:

- **The QA-user reservation is the qa-tester's.** The qa-tester reserves and releases its own user: never reserve one or read credentials yourself, and leave the reserve script's invocation exactly as the qa-tester writes it.
- **Reference-implementation source reads are this run copy's own.** *Applies only when `phases.parity` is `true` in `devscene.config.json`.* The `<parity_vocabulary>` source reads that the parity reviewer (Phase A1.5) and the architecture reviewer (Phase A2) perform read this run copy's own source: `<reference_impl>`, resolved under `$REPO_ROOT` whenever that path is repo-relative.
- **`<state_dir>/` is already per-run-copy.** Leave every `<state_dir>/…` reference exactly as the core writes it.

---

## Override B — global kill switch

In addition to the per-run `<state_dir>/STOP` check (which is per-run-copy and stays unchanged), honor a **global** kill switch that stops every run and prevents new launches:

- **Path:** `<MAIN_REPO>/<state_dir>/AUTONOMOUS_STOP` — a single file in the **main** repo (the checkout the watcher launches from), distinct from each run copy's per-run `<state_dir>/STOP`. `<MAIN_REPO>` resolves per its `## Resolved values` row, and is never `$REPO_ROOT`, which inside a run points at the run copy, not the main repo.
- **Engine command checks it at session start** (alongside the per-run STOP soft-fail): if `<MAIN_REPO>/<state_dir>/AUTONOMOUS_STOP` exists, halt before dispatching anything and report it. Do NOT delete it — the user controls it.

---

## Hard boundary — no auto-merge / push / PR (load-bearing, restated intentionally)

The autonomous flow ends at **Phase D "branch ready for review"** and must **never**:

- merge to a branch in `<protected_branches>`,
- push to a branch in `<protected_branches>`, or
- open or push a pull request.

Phase D stops after the Done summary exactly as the core's Phase D does ("Do not push, do not open a PR") — there is no autonomous extension past that point.

---

## Per-run statistics / Done summary across parallel runs

Each run writes its own `<state_dir>/branch_statistics/<branch>/statistics.md` inside its run copy. There is **no** roll-up across runs.

### Override D — commit the branch-statistics file after the writer returns (autonomous fork only)

**Trigger / ordering.** Commit once, **after** the D.1 `statistics-plan-writer` dispatch returns and **before** the D.2 Done summary. Where `Ds` is already resolved, skip D.1, this commit and the flip.

**`not_written` gate (skip on failed write).** If D.1 took its `not_written` route (the core's `### D.1`), **skip this commit entirely**, log the cause and flip `Ds` alone, in Override G's flip-alone form.

**Exact staging + commit.** Issue the call once, alone, spelled as `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` §1.6 spells it — `<MAIN_REPO>` and `<repo_root>` each written as the text they resolve to, with no `$` anywhere in the command:

```zsh
bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact statistics --flip Ds --push
```

**Wrapper exit status (surface the error).** Surface every refusal rather than retrying or bypassing it: **exit 0** (committed, or a landed exit 1 the wrapper already re-synced), **exit 1** (a refusal or a git failure, including a branch that moved under the wrapper), **exit 2** (protected-branch refusal), **exit 3** (`error: nothing to commit`: the file and the `Ds` tick are already committed, and the call's push still runs). On a refused call, which commits neither the file nor the tick, log the `error:` line and flip `Ds` alone.

---

### Override E — every commit pushes through `--push` (autonomous task fork only)

Every commit this fork lands pushes the run branch through `--push`, inside the same wrapper call; no commit point issues a push of its own. The docs phase's free-form commits (Override H) are the one exception and keep their own push call.

---

## Override F — per-unit review off

`<per_unit_review>` is bound **`off`** above, so `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `### Per-unit review step` is off for all seven unit-loop substitution rows: **`A`**, **`C`**, **`A1.5.3`**, **`A2.3`**, **`C2.4`**, **`E.3`** and **`G.4`**.

The `per_task_findings_root` passed to the `branch-reviewer` in Phase B is therefore **empty**. That is expected, not an error.

---

## Override G — pause/resume + flow-progress ledger (autonomous fork only)

The mechanism is canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md`, "canonical-doc" in this file; this override names only the points where it applies here.

**Flow-progress ledger — Implementation flip points.** The ledger `<state_dir>/flow_progress/<branch>_progress.md` exists on entry; never create it. **Leave a `[-]` exactly as you find it: never flip one to `[x]`, and never flip one back to `[ ]`.** Flip each `## Implementation` entry at its point below: edit the ledger, then issue **one** call, once, alone, in the form canonical-doc §1.6 gives it. Every entry is flipped alone except `Ds`, `Do` and `Dc`, which ride on their step's own commit and are flipped alone only where their overrides say so. The flip-alone call:

```zsh
bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact ledger-flip --entry <entry-id> --push
```

`<entry-id>` is the flipped entry's id (`A`, `A1.5g`, …), and every placeholder is written as the text it resolves to. Flip:

- `A` — after Phase A's loop has left every story-index readiness entry `[x]`, before A1.5 begins.
- `A1.5g` — when A1.5.2's `--unit review_plan_file` commit of the `business-parity-reviewer` index has landed, on `PASS` and `FAIL` alike.
- `A1.5f` — after `A1.5g`, once the parity findings index holds no `[ ]` entry: when A1.5's fix loop ends, or at once when the index lists none.
- `A2g` — when A2.2's commit of the `architecture-reviewer` index has landed, on `PASS` and `FAIL` alike. An `A2g` still `[ ]` at Phase D is a phase that never ran: never resolve it by a flip.
- `A2f` — after `A2g`, once the architecture findings index holds no `[ ]` entry: when A2's fix loop ends, or at once when the index lists none.
- `Bg` — after **B.3**'s commit of the `branch-reviewer` code-review index, which lands only after the **B.2** meta-review returns an `outcome` of `PASS`. The commit the core's `## Review questions — every one parks` makes before a park flips nothing.
- `Bm` — after `Bg`, never while `Bg` is `[ ]`.
- `C` — after Phase C's fix loop has left the code-review findings index all `[x]`.
- `C2g` — after **C2.3**'s commit of the `skeptic-reviewer` index: on `FAIL` that commit lands only after the **C2.2** meta-review returns an `outcome` of `PASS`; on a question-free `PASS` it follows the return directly. A return whose `` `skeptic-reviewer.questions` `` holds an item flips nothing, on either verdict, and neither does the commit of its index made before the park: `C2g` waits until the answer re-dispatch returns question-free (the core's `## Review questions — every one parks` → **Its return.**) and C2.3's call has committed its index.
- `C2m` — after `C2g`, never while `C2g` is `[ ]`. On a question-free `PASS`, flip it right after `C2g`.
- `C2f` — after `C2m`, once the skeptic findings index holds no `[ ]` entry: when C2's fix loop ends, or at once when the index lists none.
- `E` — once Phase E is resolved, which is any of: QA passed (UI-test index all `[x]`), QA passed with only per-test-blocked tests left `[ ]` (E.2's round PASS), the **E.1 all-`[x]` short-circuit**, or the phase **skipped for want of a UI-test plan** (`no_ui` / `<ui_test_index>` absent).
- `G` — once Phase G's wrapper prints `pass`. A cap-exhaustion or other Phase G escalation leaves it `[ ]`, and resume re-enters Phase G at `### G.0`.
- **Phase D's five entries, in this order.** A session entering Phase D starts at the first `[ ]` one and runs no resolved step again.
  - `Dd` — when **Override H**'s docs phase ends, whichever way it ended, its auto-skip included.
  - `Ds` — as **Override D** states.
  - `Do` — as **Override I** states.
  - `Dc` — as **Override J** states.
  - `D` — last, and only after **canonical-doc `### 1.8`'s completion check** passes; only **Override L**'s run summary and Done summary follow it. Where the check fails, leave `D` `[ ]`, emit no Done summary, and halt through the core's `## Stop conditions` entry for it.

**The phase's dispatch-additions record precedes its flip.** Write and commit the record for a phase — the core's `## Phase boundaries` step — **before** flipping that phase's entry above (`${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## Write point — once per phase, never per dispatch`). For Phase D, commit it after the `Ds` step and before `Override I`.

**Zero-finding rounds.** A review that ran and found nothing commits an index whose readiness list has no entry (`${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md` → `## Reading a saved review`). Flip its fix entry with no fix loop: `A1.5f` / `A2f` right after its `*g`, and `C` / `C2f` right after `Bm` / `C2m`.

**Meta-review / gate cap-exhaustion.** If a meta-review (`Bm` / `C2m`) or a review's fix loop exhausts its `>= 5` cap without converging, the flow **halts** with that entry still `[ ]`: do **not** flip past it, and do **not** advance to a later phase.

**Resume-from-ledger.** On **every** (re-)entry, before doing any Implementation phase work, apply canonical-doc §1.7: read the ledger, jump to the first `[ ]` Implementation entry, and **skip every `[x]` phase and every `[-]` phase** — no reviewer re-dispatch, no regeneration, no re-commit. Within the resume-point phase, resume from that phase's detail index.

**Honoring a PAUSE.** The core's **safety contract**, which this fork runs by reference before every dispatch, already checks `<state_dir>/STOP`; **immediately after** that check, apply canonical-doc §2.2 — check `<state_dir>/PAUSE`, and if present pause at the next **clean tracked-tree boundary** (untracked `<state_dir>/…` tolerated): append `<state_dir>/PAUSE_PROGRESS.md`, write `<state_dir>/PAUSE_ACK`, emit `PAUSED: <branch> — <phase>`, and **end the session**. Do not delete `<state_dir>/PAUSE` (the watcher owns its lifecycle).

**Self-pause on API overload.** When an Agent dispatch dies on an API-infrastructure error rather than on anything the sub-agent did (`Agent terminated early due to an API error: API Error: 529 Overloaded`, likewise `500` / `503`), apply canonical-doc **§2.5**: it is not a reviewer `FAIL` and advances no iteration cap — re-dispatch immediately, then once more after a backoff of **at most 60 s**, and on the third consecutive failure **self-pause** (append `<state_dir>/PAUSE_PROGRESS.md` with the reason + the undelivered dispatch + any dirty tracked paths, write `<state_dir>/PAUSE_ACK`, emit `PAUSED: <branch> — <phase> (API overload)`, end the session). Unlike a §2.2 pause this one does **not** wait for a clean tracked-tree boundary — under overload the cleaning commit call would fail too. ⚠️ Never schedule a `Monitor`, never sleep for minutes, and never end the turn intending to continue after a backoff.

---

## Override H — docs phase (keep the "second brain" in sync) (autonomous fork only)

**Skip this phase unless `phases.docs` is `true` in `devscene.config.json`.**

At the **start of Phase D**, before the D.1 `statistics-plan-writer` dispatch, read `${CLAUDE_PLUGIN_ROOT}/instructions/docs_phase_instructions.md` and follow it. It updates the affected docs under `<docs_root>`.

- **Best-effort — never a gate.** Log any failure and proceed to D.1/D.2.
- **Auto-skips** when the branch diff touches only non-product paths (`<state_dir>/`, `.claude/`, `<scripts_dir>/`, tests, configs).
- **Commits** land per doc in two calls: `<MAIN_REPO>/<scripts_dir>/commit-on-branch.sh`, then `<MAIN_REPO>/<scripts_dir>/push-branch.sh`.
- **Ledger / resume (Override G).** The docs phase owns `Dd`. A pause before the flip re-enters it; after the flip it is never run again, a failed run of it included.

---

## Override I — improvement observations intake (autonomous fork only)

**Skip this override whole when the ledger's `Do` is already resolved**: go on to Override J. With `Do` open, everything below applies.

At **Phase D**, after the Override D statistics commit and **before** Override J, record the harness / workflow / architecture problems this run encountered: read `${CLAUDE_PLUGIN_ROOT}/instructions/improvement_observations_instructions.md`, "the module" below, and follow it with these values:

- **Best-effort — never a gate.** Log any failure and go on.
- **One write per run**, at this single point.
- **Skip the write when this session observed nothing and the branch has no tracked intake file**, flipping `Do` alone. With the file already tracked, still enter the step.
- **The plan's corpus staleness is one observation.** When this run's `` `task-plan-writer.corpus_staleness` `` held at least one entry (absent or empty means none), write it as **one** `tooling-gap` entry, however many entries the field carried. It is exempt from the module's rule-3 cap. By type:
  - `stale-rule` — `evidence` names the invalidated conventions document and the rule this branch's work falsified; `cost this run` names the follow-up restatement owed.
  - `undescribed-layer` — `evidence` names the directory and the code it holds; `cost this run` names the supervised remedy owed: a `/devscene:analyze` run answered `skip` for every already-filled document, never `--yes`.
- **Each dispositioned unit is one observation**, derived as the module's `## Dispositioned units — an entry per unit closed without a fix` states. This fork supplies its two inputs:
  - **the detail-file roots** — `<task_files_dir>`, and the findings folders and test files of the reviews listed below;
  - **the readiness index and unit token** — `<story_path>` with `Task K`; each review index below with `Finding K`; `<ui_test_index>` with `Test K`.

  Only on Override L's fallback arm, hand D.2 the count `N` and, per unit, its token and one-line cause.
- **A review's questions are never written here**: `` `branch-reviewer.questions` `` and `` `skeptic-reviewer.questions` `` park instead (the core's `## Review questions — every one parks`).

**This fork's units and review artifacts (for the trip-wire diff).** A **unit** is the plan, the UI-test plan, a task, a review finding or a UI test. The roots are named by placeholder, or by the table that owns them; resolve each there, and never spell one out as a `<state_dir>/…` path.

- **(a) Plan-convergence gates** — the four plan-review findings folders of `${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_core.md` → `## Setup (once per session)`'s paths table:
  - **The plan-review, business-parity-review and architecture-review folders** are the plan's. Its round count is the number of distinct `<n>` among the `review_<n>.md` files across the three, never a file count (`${CLAUDE_PLUGIN_ROOT}/instructions/plan_review_rounds.md` → `## The round file`). A failed round is one whose files carry a `verdict: FAIL` line.
  - **The UI-test plan-review folder** is the UI-test plan's own series, never part of the plan's count.
- **(b) The implementation-phase reviews:**
  - **The four review indices** — `<parity_review_path>`, `<arch_review_path>`, `<code_review_path>`, `<skeptic_review_path>` — carry the round in a filename suffix (`…_review.md`, `…_review_2.md`, …), which `<parity_review_findings_dir>`, `<arch_review_findings_dir>`, `<code_review_findings_dir>` and `<skeptic_review_findings_dir>` mirror.
  - **The two meta folders** — `<review_plan_review_folder>` for `<code_review_path>`, `<skeptic_review_meta_folder>` for `<skeptic_review_path>` — hold one `review_<n>.md` per meta-review across every round of the branch. Count a folder only while the index it serves has no suffix; otherwise log nothing in its class.
  - **The QA round folders** — `<qa_review_findings_dir>` and its round-suffixed siblings, one folder per round, counted as the module's **round-suffixed folder** text states.
  - **The test fix plans** — `<test_fix_plan_path>`, one index per `<gate_round>`.
- **Rework after resume** — the ledger and pause log `## Override G` names.

The per-unit `layer-reviewer` roots stay empty in this fork (`## Override F`), so **Reviewer overlap** and **Zero-yield phase** do not apply to per-unit reviewers; they still apply to the end-of-branch reviewers.

**Cap pressure.** `MAX_TOTAL_DISPATCHES` is the constant in `plan_orchestration_instructions_core.md` → `## Setup (once per session)`.

**Ledger / resume (Override G).** The module's `--artifact observations` call also carries `--flip Do`. Flip `Do` alone when the step changed no file or its commit did not land, after any revert the module's `## Commit mechanics` asks for.

**D.2 Done summary.** Only on Override L's fallback arm, emit the module's bullet (`📋 <N> improvement observation(s) logged → …`, omitted when none were logged) beside the branch-statistics bullet.

**Narrow findings-read exception.** The module's `## Reading review findings — the narrow Phase-D exception` applies to the core's path-only findings rule (`## What you must NOT do`), at this single Phase-D point only.

---

## Override J — clarification digest (autonomous fork only)

**Skip this override whole when the ledger's `Dc` is already resolved**: go on to Override G's `D` completion check. With `Dc` open, everything below applies.

At **Phase D**, after Override I and **before** the `D` completion check and the D.2 Done summary, write the branch's clarification digest: read `${CLAUDE_PLUGIN_ROOT}/instructions/clarification_digest_instructions.md` and follow it.

- **Best-effort — never a gate.** Log any failure and go on.
- **Ledger / resume (Override G).** The module's commit call also carries `--flip Dc`. Flip `Dc` alone when the step changed no file, a branch that parked on nothing included, or its commit did not land, after any revert the module's `## Commit mechanics` asks for.
- **D.2 Done summary.** Only on Override L's fallback arm, emit the module's bullet (`📋 <N> clarification(s) digested → …`, omitted when this session wrote none) beside the improvement-observations bullet.

---

## Override L — the run summary file (autonomous fork only)

This override replaces the core's `### D.2 Done summary` bullet list for this fork. Run it after canonical-doc `### 1.8`'s completion check has passed and `D` is flipped (Override G), in this order. Spell every placeholder as this fork's `## Resolved values` and the core's `## Setup` resolve it, and every command with no `$`, per the `<commit_call>` subsection.

1. Issue `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact run-reports --push` once, alone, to commit a run reports record an earlier refused commit left uncommitted. Exit 3 is normal; log any other exit and go on.
2. Run `bash <scripts_dir>/run-summary.sh write <branch>` as one plain foreground command.
3. On exit `0`, issue `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact run-summary --push` once, alone. Best-effort, never a gate: exit 3 is the normal outcome of a re-entered session; log exit 1 or 2 and name it in the Done summary.
4. **The Done summary** is the section step 2 printed after its `written:` / `unchanged:` line, verbatim, followed by:
   - the gate runs this session saw go uncollected, worded as the core's `### D.2 Done summary` → **Run gates** bullet words its `; gate runs not collected: …` clause, `none observed` and that bullet's rule for a session that re-entered included;
   - the confirmation that the dev server started in Phase E has been torn down, or that Phase E started none;
   - the commit outcome, when step 3 did not land.

   Then close with `<next_step_note>`, and stop.
5. **When step 2 exits non-zero**, the file is not written: emit the core's `### D.2 Done summary` bullets instead, preceded by one line naming the failure and quoting its `run-summary: <cause>` stderr line. This is Override L's fallback arm.

**The reviewers' reports.** After every `branch-reviewer` return of Phase B — B.1, a B.2 re-dispatch, an answer re-dispatch — and every `skeptic-reviewer` return of Phase C2, apply `${CLAUDE_PLUGIN_ROOT}/instructions/run_reports.md` → `## Recording a report`. On the script-driven path the run driver records them, so this step applies only to returns this session received.

---

## Override K — headless QA skip (autonomous fork only)

Retired: the run summary of `## Override L` reports the headless QA skip.

---

## Autonomous-fork commit points — the clean-tree invariant (single source of truth)

> **The run copy's working tree is clean at every engine checkpoint** — launch, planning convergence, and "branch ready for review." Each autonomous-fork commit point exists to keep that precondition honest.

`gate` marks a point where a refusal stops the run. On any other point, the cited heading states what a refusal does.

**Task flow**, in run order; a point marked *both flows* belongs to the user-review-fix flow too:

- The watcher's commit of the copied prompt, before launch — `<scripts_dir>/autonomous-watcher.sh` → `THE COMMIT DECISION`.
- A re-screened input edit, at launch before any other commit of the session, in all three autonomous engines — `${CLAUDE_PLUGIN_ROOT}/instructions/prompt_injection_screen.md` → `## The steps` step 4. `gate`
- The flow-progress ledger: its creation at Setup and every flip (*both flows*) — `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` → `### 1.6`.
- Each plan-review round — `${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_autonomous.md` → `## Override 6 — commit each plan-review round`. `gate`
- The round so far, before a planning pause is honoured — the same file → `## Override 5 — pause/resume + flow-progress ledger (planning half)`. `gate`: a planning pause never honours a dirty tree.
- The UI-test plan, at convergence — the same file → `## Override 3 — commit the UI-test plan after it converges`.
- The task plan, at convergence — the same file → `## Override 4 — commit the task plan after it converges`.
- The dispatch-additions record, at the end of each phase that owes one and before that phase's flip, or once at a planning loop's convergence (*both flows*) — `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## Write point — once per phase, never per dispatch`; a refusal is its `## Commit mechanics`.
- The run reports record, `<state_dir>/run_summaries/<branch>_reports.json`, after a Phase B or C2 reviewer return and again before the run summary — `## Override L`.
- The branch statistics, in Phase D — `### Override D`.
- The improvement observations, in Phase D — `## Override I`.
- The clarification digest, in Phase D — `## Override J`.
- The run summary, `<state_dir>/run_summaries/<branch>.md`, the run's last commit, after the `D` flip — `## Override L` step 3.

**User-review-fix flow**, in run order:

- The lessons ledger, after each initial write of the fix plan — `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → `## Override 5 — commit the lessons ledger after the writer's initial write`.
- Each fix-plan review round — the same file → `## Override 6 — commit each fix-plan review round`. `gate`
- The round so far, before a fix-planning pause is honoured — the same file → `## Safety scaffolding (delta — the core states none)`. `gate`: a planning pause never honours a dirty tree.
- The fix plan and the source review, at convergence — the same file → `## Override 3 — commit the fix plan + source review after the gates converge`.
- The QA.0 UI-test plan augment, before E.0 — `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fixes_instructions_autonomous.md` → `## Override L — commit the QA.0 UI-test plan augment (autonomous fork only)`.
- The post-user-review statistics, in Phase D — the same file → `### Override D — commit the post-user-review statistics file in Phase D (autonomous fork only)`.
- The round's improvement observations, in Phase D — the same file → `## Override I — improvement observations intake (autonomous fork only)`.
- The round's clarification digest, in Phase D — the same file → `## Override J — clarification digest (autonomous fork only)`.

Every point the session commits pushes in the same call as its commit. The exception is the docs flows' free-form commits, which push with `bash <MAIN_REPO>/<scripts_dir>/push-branch.sh <repo_root>` right after. No failed push undoes a commit or is escalated.

---

## What this file does NOT redefine

Everything else is canonical in the core and in `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md`. Three changes apply: Override G's PAUSE check follows the STOP check, Override L replaces D.2's bullet list, and Override I may read findings files at Phase D.
