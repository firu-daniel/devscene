# Autonomous user-review fix loop

Autonomous variant. Run `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fixes_instructions_core.md` Phases **A → QA → G → D** verbatim by reference, with the bindings below and the overrides that follow them.

---

## Resolved values

Mode-contract **bindings** are the values this fork supplies to the core. **Path placeholders** (`<branch>`, `<fix_plan_path>`, `<fix_finding_dir>`, `<per_item_findings_root>`, `<qa_review_findings_dir>`, `<qa_fix_findings_root>`, `<round>`) resolve from the core's `## Setup (once per session)`. The tokens below resolve from the runtime or from the adopting repository's `devscene.config.json`.

| Token | Class | How to resolve it |
|---|---|---|
| `<repo_root>` | derived at runtime | The absolute root of the checkout this run is executing in, written `$REPO_ROOT` in the paths below; the commit and push wrapper invocations spell it as the literal path it resolves to. Take it from a **bare** `git rev-parse --show-toplevel` and build every literal path from it. Never nest the `$(…)` in another command, or carry it across Bash calls in a shell variable. |
| `<MAIN_REPO>` | derived at runtime | The main checkout — the path a bare `printenv DEVSCENE_MAIN_REPO` prints, else the path `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` resolves, and a stop with its sentence when it resolves none. Spell it as a literal absolute path in the command, never through a substitution or a variable. |
| `<app_dir>` | config value | `appDir` — the app's directory inside the checkout, repo-relative. The **binding** `<app_root>` below is built from it (`<repo_root>/<app_dir>`). |
| `<scripts_dir>` | config value | `scriptsDir` — the directory the wrapper scripts live in, both the ones this file invokes by path and the ones the configured `commands.*` strings normally point into. The two guard hooks this file names (`allow-safe-compounds.sh`, `git-commit-branch-guard.sh`) ship as plugin hooks and are **not** under it: they are named bare and take no prefix. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<protected_branches>` | config value | `protectedBranches` — the branches the commit wrapper and the `git-commit-branch-guard.sh` hook refuse to commit or push to, and the branches the hard boundary below forbids merging into. The effective set is these together with the branch `defaultBranch` names. |
| `<parity_vocabulary>` / `<reference_impl>` | config value | `parity.referenceName` / `parity.referenceImplPath` — the name of the reference implementation this project is kept in parity with, and the path to it. Read **only** when `phases.parity` is `true`. `<reference_impl>` may resolve to `<repo_root>` itself — a reference implementation living in the same repository as the project kept in parity with it — which is what makes `## Override A`'s "this run copy's own source" sentence true in that case. |
| `<docs_root>` | config value | `docs.root` — the documentation corpus `## Override H`'s docs phase writes into. Read **only** when `phases.docs` is `true`. |

---

## Mode contract — bindings

One row per binding declared in `user_review_fixes_instructions_core.md` → `## Mode contract — bindings this file uses`, carrying **this flow's value**. That declared set covers the sections the core **cites** — `unit_loop_core.md` and `plan_orchestration_instructions_core.md` → `## Phase E — QA testing` — as well as the core's own, so this one table completes the whole flow (`mode_contract.md` rule (5)). `<planning_command>` is deliberately **not** in this set and must not be added — no step this flow executes uses it.

| Binding | Value for this flow |
|---|---|
| `<escalate>` | **Park and yield (headless) / surface live (manual).** Stated in full in ``### `<escalate>` / `<ask>` — the park-and-yield clarification reroute`` below, together with the closed list of the sites it covers — and the one halt it never covers. |
| `<ask>` | **The same park-and-yield reroute**, triggered by the `ui-tests-plan-writer` returning an `outcome` of `questions` in the core's Phase QA (QA.0), each `` `ui-tests-plan-writer.questions` `` item one `## Q<k>` section. Stated in full in the same subsection below. |
| `<park_answer_lookup>` | `grep -rlF --include='question_*.md' '<test_fix_plan_path>' <state_dir>/clarifications/<branch>/` — it searches the branch's directory and its `answered/` archive in one pass, and a directory that does not exist yields no pair; each `question_<n>.md` it prints is a complete pair only when `answer_<n>.md` sits in the same directory. Which park's file names the index: **The Phase G answer lookup.** in ``### `<escalate>` / `<ask>` — the park-and-yield clarification reroute`` below. |
| `<gate_launcher>` | **By entry point** — the two the engine command's `## Two entry points, one engine` names. **Headless / watcher entry point:** `bash <MAIN_REPO>/<scripts_dir>/launch-sandboxed-gates.sh <repo_root> <gate_key>_round_<gate_round>` — `<MAIN_REPO>` and `<repo_root>` each spelled as the literal absolute path it resolves to, with no `$` anywhere in the command. **Manual / interactive entry point:** `none` — the core's G.1 issues the run form directly. Never issue the launcher here, in the main checkout or in a run copy. |
| `<repo_root>` | The **current run copy** root, never the main checkout — resolved exactly as `## Resolved values` above states. Derive it **once at session start**, or accept it from the calling command (`/devscene:branch-start-user-review-fix-autonomous`). |
| `<app_root>` | `APP_ROOT=$REPO_ROOT/<app_dir>`. It is **not** a working directory: run every configured `commands.*` string from `$REPO_ROOT`, exactly as written. Take any other package script a step needs from its own `commands.*` key, never invoke the underlying tool directly, and never rewrite a configured command into an absolute path. If that call is **refused**, run `bash <scripts_dir>/<name>.sh` instead and report in your return which string you ran. Where `commands.typecheck` holds exactly `<none>`, the repository states it has no type check: **run nothing for that gate** — substitute no tool of your own — and record it as not run, never as a pass. |
| `<per_unit_review>` | **`on`** — the per-unit `layer-reviewer` step runs between implementer and the commit step, and its convergence cap applies with it. Its body is `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `### Per-unit review step`. |
| `<commit_call>` | `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --push` — the prefix of **every** commit this flow lands, ahead of the call's `--unit` / `--artifact` arguments. Stated in full in ``### `<commit_call>` — the main checkout's wrapper, with `--push` `` below. |
| `<reentry_command>` | `/devscene:branch-start-user-review-fix-autonomous` — also the command the core's `## Setup (once per session)` step 2 calls "the calling command". |
| `<next_step_note>` | **Optional next round.** If the user has further observations after this fix cycle, they drop them with `/devscene:branch-user-review <branch>: <observations>` again — that command computes the next round itself (`<branch>_review_<n>.md`; never an edit-and-re-drop of an already-processed round), and the watcher relaunches `/devscene:branch-start-user-review-fix-autonomous`, whose fix-plan half produces the matching `<branch>_fix_plan_<n>.md`. This orchestrator does NOT auto-trigger that next round — the user drops it out-of-band when (and if) they want it. |

### `<escalate>` / `<ask>` — the park-and-yield clarification reroute

Both bindings resolve to the **same** file-based channel and differ only in what triggers them. Together they cover a **closed list** of the core's — and its cited sections' — "a supervised flow would stop and surface here" paths, and nothing else: an implementer returning an `outcome` of `blocker`, an `outcome` of `already_passing` on a row other than `G.4`, or failing the routing check a third time, a review loop hitting `iteration >= 5` without PASS, a per-unit `layer-reviewer` returning an `outcome` of `blocker` or failing the routing check a third time, a commit call exiting 1 or 2 (its `error:` line; exit 3 never escalates), a file path you expected to exist being missing, the `ui-tests-plan-writer` returning an `outcome` of `questions` in QA.0 (that one is `<ask>`; the rest are `<escalate>`), the same writer returning an `outcome` of `blocker` or failing the routing check a third time, the QA dev server failing to start (E.0), a `qa-tester` returning an `outcome` of `blocker` or failing the routing check a third time (an `outcome` of `blocked` is E.2's blocked arm and reroutes nothing), the `MAX_QA_ROUNDS = 3` re-test cap, the cited `## Phase G — Run gates`'s escalation points (G.1's `MAX_GATE_ROUNDS` round cap and its no-verdict-line case; G.2's `test-fix-plan-writer` returning an `outcome` of `questions` or `blocker`, failing the routing check a third time, or a `` `test-fix-plan-writer.fixable` `` of `0` after G.3; G.2's architecture gate hitting `iteration >= 5`, returning an `outcome` of `blocker`, or failing the routing check a third time), a `MAX_TOTAL_DISPATCHES` hit, and — reachable only in this fork, which is the one that keeps a flow-progress ledger — the Phase-D completion check failing, on a round entry still `[ ]` or on a recorded-vs-live `phases:` disagreement (`## Override G` below; the core's `## Stop conditions` entry for it) — **the one path in this list that does not first apply the ask-vs-assume policy: it is unconditional, and has no assume-and-proceed arm.**

Every one of those paths — **except** that completion check — **first applies the ask-vs-assume policy** owned by `${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy` (referenced, not restated). When that policy says *ask*, behavior splits by the **entry point** (see the calling command for the two entry points):

- **Headless / watcher entry point:** write **every** blocker of this park into **one** self-contained `<state_dir>/clarifications/<branch>/question_<n>.md` (inside this run copy's own `<state_dir>/`), naming the phase (`A` / `QA` / `D` / `G`) once, and in each `## Q<k>` section the item or finding it arose on, the latest findings-file path where applicable, and the concrete decision needed. A Phase G park names its origin as the cited Phase G states it — `Phase G gates` for G.1's round cap and no-verdict case, `Phase G test-fix-plan-writer` for G.2's planner returns, `Phase G architecture-reviewer gate` for G.2's gate cap, blocker or third failed routing check — and names the index's repo-relative `<test_fix_plan_path>` only for the parks the cited `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round` consumes: the `fixable: 0` park, and any park raised from an answer-mode G.2 (see **The Phase G answer lookup.** below). Emit a one-line `PARKED: <branch> — N question(s) at <state_dir>/clarifications/<branch>/` to the run log, **tear down the Phase QA dev server if it is running**, then **truly stop and yield — end the session.** Do NOT spin, poll, sleep-loop, or re-dispatch waiting for an answer. For the question/answer file format and the archive-on-resume mechanism, see the canonical **`${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_autonomous.md` → `## Clarification channel — file format`** — it is not restated here.
- **Manual / interactive entry point:** surface the blocker — or the questions — live and stop, exactly as a supervised flow does (unchanged). No files are written.

**On resume**, the engine re-enters via the fused command (`<reentry_command>`); Phase A and Phase QA resume naturally from their readiness checkboxes (the fix-plan index's `[ ]` entries and the UI-test index's `[ ]` entries). Read **every** top-level answered pair whose `question_<n>.md` **this fork raised** (it names a Phase `A`/`QA`/`D` origin — the fix-plan fork's Override 2(a) leaves such answers unconsumed), and **append each question file and its answer to the next dispatch prompt for the blocked item/phase**, each file between the markers of `${CLAUDE_PLUGIN_ROOT}/instructions/untrusted_input.md` → `## The markers` (the implementer fix-iteration prompt, or the QA re-dispatch) before continuing from the readiness checkboxes. A pair whose question file names a Phase `G` origin is **not** appended to any item or QA dispatch: which Phase G pairs are consumed, and what the resumed phase does with the rest, is the cited `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round` → **Which Phase G answers G.0 consumes.**. Before Phase D, never open, quote or summarise a Phase G pair's `answer_<n>.md`: tell the pair's origin from its `question_<n>.md` alone. The pairs stay at the top level for the watcher to archive after exit, per the consume-then-archive contract (canonical in the clarification-channel section above; referenced, not restated). Wherever a halt message names a command to re-run, it is `<reentry_command>` above — the fused command — never a supervised one.

**The Phase G answer lookup.** A Phase G park's question file names an origin that opens `Phase G` — `Phase G gates`, `Phase G test-fix-plan-writer` or `Phase G architecture-reviewer gate` — and, for the parks the cited `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round` → **Which Phase G answers G.0 consumes.** names, the index's repo-relative `<test_fix_plan_path>`, the string the `<park_answer_lookup>` row greps for. The **manual / interactive** entry point writes no files, so the lookup finds nothing there and G.0 behaves as it does with no park.

**Neither binding reaches a STOP-file halt.** The core's `<state_dir>/STOP` sites — `## Setup (once per session)` step 4, `## Safety contract — applies before EVERY Agent dispatch` step 1 and `## Stop conditions (halt and do NOT continue)` entry 1 — and the global `<MAIN_REPO>/<state_dir>/AUTONOMOUS_STOP` check in `## Override B` below are plain reports naming `<reentry_command>`, and they stay that way. The `MAX_TOTAL_DISPATCHES` hit in the list above, by contrast, **is** in scope — this family's cap halt is an escalation and the core routes it through `<escalate>`.

### `<commit_call>` — the main checkout's wrapper, with `--push`

**Every** commit this orchestrator lands is one Bash call beginning with this value: the unit loop's step-5 `--unit review_item` call (rows `UR-A`, `E.3` and `G.4`), the core's `--unit ui_test_pass` and G.3 `--unit review_plan_file` phase commits, and this fork's own `--artifact` commits (Override D, Override G, Override L).

- **The call names `<MAIN_REPO>`'s copy of the wrapper**, because that copy runs outside the sandbox; the run copy's own copy stays sandboxed and cannot move the branch (`${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` §1.6).
- **Every placeholder in the call is spelled literally** — `<MAIN_REPO>`, `<repo_root>` and each argument written as the text it resolves to, with no `$` anywhere in the command — and the call is issued once, alone (§1.6).
- **The push is best-effort inside the wrapper.** `--push` pushes the run branch after exit 0 or exit 3, never after a refusal; no `pushed:` value undoes the commit, and none is escalated: `refused` is the push guard's refusal, whose record fails the run through the watcher (§1.6).
- **A no-commit return does nothing beyond what the wrapper states.** `error: nothing to commit` (exit 3) commits nothing and pushes only commits already landed; a `ui_test_pass` call for an already-`[x]` test whose review file is unchanged ends this way too.

---

## Override A — worktree-relative reads

`<repo_root>` and `<app_root>` above rebase every `<app_dir>`-rooted path the core names — and, when `phases.parity` is `true`, every `<reference_impl>`-rooted one. Four facts those two bindings do **not** carry:

- **Never start the Phase QA dev server with a raw package-manager or dev-server-binary command.** Start it through the configured `commands.devServer` string with `<qa_port>` appended, as E.0 states.
- **Reference-implementation source reads are this run copy's own.** *Applies only when `phases.parity` is `true` in `devscene.config.json`.* The `<parity_vocabulary>` source reads that the per-unit `layer-implementer` and `layer-reviewer` perform — dispatched by the unit loop inside Phase A (row `UR-A`) and inside Phase QA's E.3 fix loop (row `E.3`) — read this run copy's own source: `<reference_impl>`, resolved under `$REPO_ROOT` whenever that path is repo-relative.
- **The QA credentials file is the qa-tester's to read.** The qa-tester reads that file itself — the orchestrator never reads or passes credentials. How it resolves the path and its absent/empty behaviour are the qa-tester's own contract (`qa-tester.md`), not an orchestrator override.
- **`<state_dir>/` is already per-run-copy.** Leave every `<state_dir>/…` reference exactly as the core writes it. `<fix_plan_path>` and `<fix_finding_dir>` arrive from the calling command already resolved under `$REPO_ROOT`: use them verbatim.

---

## Override B — global kill switch

In addition to the per-run `<state_dir>/STOP` check (which is per-run-copy and stays unchanged), honor a **global** kill switch that stops every run and prevents new launches:

- **Path:** `<MAIN_REPO>/<state_dir>/AUTONOMOUS_STOP` — a single file in the **main** repo, distinct from each run copy's per-run `<state_dir>/STOP`. `<MAIN_REPO>` resolves per its `## Resolved values` row, and is never `$REPO_ROOT`, which inside a run points at the run copy, not the main repo.
- **Check it at session start** (alongside the per-run STOP soft-fail): if `<MAIN_REPO>/<state_dir>/AUTONOMOUS_STOP` exists, halt before dispatching anything and report it. Do NOT delete it — the user controls it.

A STOP-file halt (per-run or global) is a user-initiated stop, not a blocker — it halts as written and is **never** routed through `<escalate>`.

---

## Hard boundary — no auto-merge / push / PR (load-bearing, restated intentionally)

The autonomous flow ends at **Phase D "branch ready for review"** and must **never**:

- merge to a branch in `<protected_branches>`,
- push to a branch in `<protected_branches>`, or
- open or push a pull request.

Phase D stops after the Done summary exactly as the core's Phase D does ("Do not push, do not open a PR") — there is no autonomous extension past that point.

---

## Per-run statistics / Done summary

Phase D's `statistics-plan-writer` dispatch and the Done summary remain **purely per-run-copy**, unchanged from the core's Phase D except for Override K's QA arm — each run writes (here: **updates**) `<state_dir>/branch_statistics/<branch>/statistics.md` inside its run copy. Beyond the statistics commit below, the Done summary differs from the core's in two ways only: any **assumptions** made under the ask-vs-assume policy during this run are rolled up in it; and Override K **replaces** its QA (Phase QA) bullet when the round's recorded `## Run mode` block carries `remote-skipped: qa`.

### Override D — commit the post-user-review statistics file in Phase D (autonomous fork only)

**Trigger / ordering.** Commit once, **after** the D.1 `statistics-plan-writer` dispatch returns and **before** the D.2 Done summary.

**`not_written` gate (skip on failed write).** If D.1 took its `not_written` route (the core's `### D.1`), **skip this commit entirely**.

**Exact staging + commit.** Issue the call once, alone, spelled as `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` §1.6 spells it — `<MAIN_REPO>` and `<repo_root>` each written as the text they resolve to, with no `$` anywhere in the command:

```zsh
bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact statistics-update --push
```

**Wrapper exit status (surface the error).** Surface every refusal rather than retrying or bypassing it: **exit 0** (committed, or a landed exit 1 the wrapper already re-synced), **exit 1** (a refusal or a git failure, including a branch that moved under the wrapper), **exit 2** (protected-branch refusal), **exit 3** (`error: nothing to commit`: the file is already committed, and the call's push still runs).

---

### Override E — every commit pushes through `--push` (autonomous user-review-fix fork only)

Every commit this fork lands pushes the run branch through `--push`, inside the same wrapper call; no commit point issues a push of its own. The docs phase's free-form commits (Override H) are the one exception and keep their own push call.

---

## Override G — pause/resume + flow-progress ledger (fixing half)

The mechanism is canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md`; this override names only the fixing-phase points where it applies. The fix-plan fork (`${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → `## Override 4 — pause/resume + flow-progress ledger (fix-planning half)`) **creates** the R-ledger and owns `R1–R2`; on entry to this fork it already exists. (Named `G` to match the task orchestrator's pause override letter — this flow has no Override F, per the reviewer-streamlining scope.)

**Flip the `## Fixing` entries** — each flip an edit of the ledger, then **one** call, issued once, alone, in the form `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` §1.6 gives it:

```zsh
bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact ledger-flip --entry <entry-id> --push
```

`<entry-id>` is the flipped entry's id (`R3`, `R4`, `RG`, `R5`), and every placeholder is written as the text it resolves to. Flip:
- `R3` — after Phase A leaves the fix-plan index's readiness list all `[x]` (every valid finding implemented). On a **zero-finding round** Phase A implements nothing, so flip `R3` immediately (nothing to fix).
- `R4` — after Phase QA passes: the UI-test index all `[x]`, or only per-test-blocked tests left `[ ]` (E.2's round PASS), or `no_ui`, or a no-op augment (QA added no new tests). An `R4` seeded `[-]` by the fix-plan fork — **whether by `phases.qa` being `false` or by the round's recorded `remote-skipped:` line naming `qa`** (canonical-doc §1.3) — is **already resolved and is not flipped in either direction**: Phase QA never ran, there is nothing to record, and canonical-doc §1.5 bars both the `[x]` direction and the `[ ]` one.
- `RG` — once the cited Phase G's wrapper prints `pass`, which covers the test and, unless `commands.typecheck` is `<none>`, the whole-tree type check (the entry's *"Run gates passed (the Run gates wrapper printed pass: test passed, typecheck passed or not run for <none>)"*). It is never seeded `[-]`. A cap-exhaustion or other Phase G escalation leaves it `[ ]`, and a resume re-enters Phase G, whose `### G.0` derives the round.
- `R5` — after **Override D** commits the post-user-review statistics and **Override E** pushes it, **the phase's dispatch-additions record has landed** (`${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## Write point — once per phase, never per dispatch`, which for Phase D lands here rather than at the phase's end, so the two artifact writes after it stay the last of the phase), **Override I has written and committed any improvement observations and Override J its clarification digest**, and only once **canonical-doc `### 1.8`'s completion check** has passed over this round's `R1`–`R4`; flip `R5` as the **last ledger action** before the D.2 Done summary. The check is a **precondition** of this flip, not a step after it: where it fails, `R5` stays `[ ]`, no Done summary is emitted, and the round halts through the core's `## Stop conditions` entry for it. Overrides I and J have no ledger entry of their own and must both precede the check and the flip — their writes still precede the terminal flip, with the check between them.

**The phase's dispatch-additions record precedes its flip.** Write and commit the record for a phase — the core's `## Phase boundaries` step — **before** flipping that phase's entry above (`${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## Write point — once per phase, never per dispatch`). For `R5`, commit it before `Override I`.

**Resume-from-ledger.** On (re-)entry apply canonical-doc §1.7: read the ledger, jump to the first `[ ]` `## Fixing` entry, skip every `[x]` phase **and every `[-]` phase** (a `[-]` is not a `[ ]`, so a phase the fix-plan fork seeded `[-]` for this round — whether by the `phases.*` flag gating it being `false` or by the round's recorded `remote-skipped:` line naming its id — is never the resume point — §1.7 steps 2 and 3, not restated here). This composes with this fork's existing checkbox resumability (Phase A and Phase QA already resume from the fix-plan index and UI-test index `[ ]` entries — the ledger adds the coarse phase pointer so a resumed run skips a fully-done Phase A / QA entirely rather than re-scanning it) and with the clarification-answer resume.

**Honoring a PAUSE.** The core's **safety contract**, which this fork runs by reference, checks `<state_dir>/STOP` before every dispatch; **immediately after** that check apply canonical-doc §2.2 — check `<state_dir>/PAUSE`, and if present pause at the next clean tracked-tree boundary (append `<state_dir>/PAUSE_PROGRESS.md`, write `<state_dir>/PAUSE_ACK`, emit `PAUSED: <branch> — <phase>`, end the session). The watcher classifies `paused` and resumes on `<state_dir>/RESUME`. Ledger flips are Bash commits, not dispatches (no effect on `MAX_TOTAL_DISPATCHES`).

**Self-pause on API overload.** When an Agent dispatch dies on an API-infrastructure error rather than on anything the sub-agent did (`Agent terminated early due to an API error: API Error: 529 Overloaded`, likewise `500` / `503`), apply canonical-doc **§2.5**: it is not a reviewer `FAIL` and advances no iteration cap — re-dispatch immediately, then once more after a backoff of **at most 60 s**, and on the third consecutive failure **self-pause** (append `<state_dir>/PAUSE_PROGRESS.md` with the reason + the undelivered dispatch + any dirty tracked paths, write `<state_dir>/PAUSE_ACK`, emit `PAUSED: <branch> — <phase> (API overload)`, end the session). Unlike a §2.2 pause this one does **not** wait for a clean tracked-tree boundary. A verdict lost with the dispatch — a `qa-tester` PASS whose mark-pass commit never landed — is re-earned on resume, not trusted from the note: its index box is still `[ ]`. ⚠️ Never schedule a `Monitor`, never sleep for minutes, and never end the turn intending to continue after a backoff.

---

## Override H — docs phase (keep the "second brain" in sync) (autonomous fork only)

**Skip this phase unless `phases.docs` is `true` in `devscene.config.json`.**

At the **start of Phase D**, before the D.1 `statistics-plan-writer` dispatch, read `${CLAUDE_PLUGIN_ROOT}/instructions/docs_phase_instructions.md` and follow it. It updates the affected docs under `<docs_root>`.

- **Best-effort — never a gate.** Log any failure and proceed to D.1/D.2.
- **Auto-skips** when the round's diff touches only non-product paths (`<state_dir>/`, `.claude/`, `<scripts_dir>/`, tests, configs).
- **Commits** land per doc in two calls: `<MAIN_REPO>/<scripts_dir>/commit-on-branch.sh`, then `<MAIN_REPO>/<scripts_dir>/push-branch.sh`.
- **Ledger / resume (Override G).** The docs phase has **no** ledger entry: a resume before the `R5` flip runs it again.

---

## Override I — improvement observations intake (autonomous fork only)

At **Phase D** — after the Override D post-user-review statistics commit and the Override E push, and **before** the D.2 Done summary — record the harness / workflow / architecture problems this fix round encountered: read `${CLAUDE_PLUGIN_ROOT}/instructions/improvement_observations_instructions.md` and follow it. The full policy — the write rules, the trip-wires, the entry format and the commit/push contract — is canonical in that file and is **not** restated here. This override only names what *this fork* binds. It is the user-review-fix analogue of the task flow's `Override I` (`${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_autonomous.md`).

- **Best-effort — never a gate.** Any failure (write error, wrapper refusal, push failure) is logged and the flow proceeds to D.2 unchanged. Observations are not a release gate and must never block "branch ready for review."
- **One write per round**, at that single point — never scattered edits during the round as observations occur.
- **Skipped entirely when this session observed nothing and the branch has no tracked intake file yet** — no file, no empty commit, no error. This mirrors Override D's `not_written` gate: a skipped write is a normal outcome, not a failure. When the intake file **is** already tracked the step is still entered — the exit-3 case in **Ledger / resume** below; the module's `## Where it runs & the non-blocking rule` scopes both cases.
- **Commits + pushes** land, after the module's machine-path check (`## Commit mechanics` → **Machine-path check — before every wrapper call.**), via the module's commit wrapper and push helper (Override E discipline), so the working tree is clean at the Phase-D checkpoint — same wrapper/push as every other autonomous commit point, the protected-branch **Hard boundary** above unchanged.
- **Placement.** It runs **after** the docs phase (Override H) and the statistics phase (Overrides D/E), so it can observe both.
- **A dispositioned item is one of the observations.** The module's `## Dispositioned units — an entry per unit closed without a fix` derives one entry per item this round closed via `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `### The dispositioned outcome`, from this branch's own commit messages. It states the derivation; this fork supplies the **two** inputs it names, and nothing else. **(i) The detail-file roots** its entries point at: the per-finding files at `<fix_finding_dir>finding_<K>.md`, and the per-test files under `<ui_test_files_dir>`. **(ii) This round's readiness index and unit vocabulary** — `<fix_plan_path>`, whose `## Phase 2 Readiness — Ordered Fix List` entries carry this flow's `Finding K` token (`<ui_test_index>`, `Test K`, for a QA item). **The intersection earns its keep in this house:** a task run over the same branch precedes every round of this flow and may have dispositioned units of its own, so without it this round's first Phase D would re-derive that run's dispositions as its own — do not drop it as redundant. ⚠️ Both inputs are named by the `<…>` placeholder this flow already resolved from `user_review_fixes_instructions_core.md` → `## Setup (once per session)` step 2 — the fix-plan pair passed in verbatim by the calling command — and **never** written out as a `<state_dir>/…` expansion, the same rule the roots paragraph below states. The entry is mechanically triggered rather than freely observed, so the module's rule-3 cap of five does not bind it, and its Done-summary bullet is the **core's**, not this fork's. It is written under this round's own `#` label like every other entry of this flow's write, and rewrites no earlier round's block. **Hand-over:** this step hands D.2 **`N`, and per item the item token (`Finding K`) and the one-line cause** — the core's `**Dispositioned fix items:**` bullet prints exactly those three parts and derives none of them. The skip rule above is unchanged: a round with no disposition and no other observation still writes nothing and commits nothing.

**This fork's units and review artifacts (for the trip-wire diff).** A **unit** here is **the fix plan** (one unit, whose rounds are the fix-plan convergence gates the fix-plan fork wrote before this flow started — bullet (a) below), a fix-plan finding (Phase A), or a UI test (Phase QA). The module states the *method* — list each root first, then diff each round artifact against its predecessor in the resulting sorted list — and these are this fork's roots. ⚠️ **Every root except group (a)** is named by the `<…>` placeholder this flow already resolved from `user_review_fixes_instructions_core.md` → `## Setup (once per session)` step 2, **never** written out as its `<state_dir>/…` expansion: `## What this file does NOT redefine` below keeps **all** `<state_dir>/…` path placeholders canonical in the core, and the expansions carry resolution rules a literal silently drops — round-suffix resolution for the QA roots, calling-command pass-through for the fix-plan roots; `## Setup (once per session)` step 2 states them. A baked-in literal would aim the diff at a real-but-wrong round folder and report a fluent, falsifiable-looking count measured from the wrong files.

- **(a) Fix-plan convergence gates** — the one set this flow binds no placeholder for, because the **fix-plan** fork writes them before this flow starts. They are the two gate findings folders named by `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fix_plan_writing_instructions_core.md` → `## Flow` step 7's (business-parity, itself gated on `phases.parity`) and step 8's (architecture) `findings_folder:` args. **Each gate's folder holds one `user_review_<N>/` subfolder per user-review round, and one `review_<k>.md` per fix-plan round in it, `PASS` included, at the same `<k>` in both gates** (`${CLAUDE_PLUGIN_ROOT}/instructions/plan_review_rounds.md` → `## The round file`). This cycle's rounds are therefore the files under its own `user_review_<N>/` in both roots — measurable on every user-review round, the first and every later one alike — and the fix plan's round count is the number of distinct `<k>` across the two, never one folder's file count and never their file total; a failed round is one whose files carry a `verdict: FAIL` line. The module's listing of those two subfolders is both the count and the net-new/re-raised source. Resolve both from those two steps at Phase D; do **not** copy the expansions here, for the same reason the placeholder-named roots below are not spelled out: `<state_dir>/` carries near-identical branch-level siblings of both reviewers, and a copy that drifts when the owning core moves an arg would aim the diff at a real-but-empty folder and report the count as if it were evidence.
- **Fix-plan rounds (Phase A)** — the index at `<fix_plan_path>`, with each finding's self-contained detail under `<fix_finding_dir>` (`finding_<K>.md`).
- **Per-unit layer-reviewer rounds (Phase A)** — `<per_item_findings_root>` (`item_<K>/review_<i>.md`).
- **QA rounds (Phase QA)** — `<qa_review_findings_dir>`, with the per-item reviewer findings under `<qa_fix_findings_root>` (`item_<N>/`). `<qa_review_findings_dir>` is the module's **round-suffixed-folder** shape; which round folders count is `${CLAUDE_PLUGIN_ROOT}/instructions/improvement_observations_instructions.md` → `## Optimization observations — trip-wires, not reflection`, its **round-suffixed folder** text. Of those, count **only the round folders this cycle itself created** — those from the `<round>` QA.0 resolved onward; lower-suffixed siblings belong to earlier flows or cycles on the same branch, not this one.
- **Test-fix rounds (Phase G)** — the index at `<test_fix_plan_path>` for each round this cycle created, with its findings under `<test_fix_findings_dir>` and, when per-unit review runs, the per-item reviewer findings under `<test_fix_findings_root>` (`item_<N>/`). Each is one per round, the round in the `_round_<gate_round>` segment. Count only the rounds of this cycle's `<gate_key>`; another `<gate_key>`'s rounds belong to another fix round or to the task flow.
- **Rework after resume** — the flow-progress ledger and pause log that `## Override G` above already names (canonical in `autonomous_pause_and_ledger.md`); read them there, and do not restate those paths here either.

**Cap pressure and `<per_unit_review>`.** The dispatch count is read from `<state_dir>/.dispatch_counter`, and the `MAX_TOTAL_DISPATCHES` this flow's ≥70% threshold is computed against is the constant bound in `user_review_fixes_instructions_core.md` → `## Setup (once per session)` (the module's note (a) states how to compute it and why no literal is written here). This fork binds `<per_unit_review>` **`on`** (it has no Override F and never dropped the per-unit layer reviewers), so — unlike the task flow — the **Reviewer overlap** and **Zero-yield phase** trip-wires do have a per-unit layer reviewer to measure here: a live measurement in this flow, and the task fork's Override F was itself the product of exactly this kind of counting.

**Ledger / resume (Override G).** This step runs **inside Phase D's re-runnable region** and gets **no** ledger entry of its own — do not add a `[ ]`/`[x]` flip for it. It is safe to re-enter: a resumed run appends only what that session itself observed — usually nothing, which yields wrapper exit 3 — and never rewrites or drops an earlier block. It must run **before** Override G's **`R5`** flip, because `R5` is the last `## Fixing` entry — a pause taken *after* that flip resumes into a Phase D that resume-from-ledger skips entirely, so any observations not yet written would be lost permanently.

**D.2 Done summary.** This fork emits the module's Done-summary bullet (`📋 <N> improvement observation(s) logged → …`, omitted entirely when none were logged) alongside the branch-statistics bullet in the core's D.2. The bullet text and the omit-when-zero rule are the module's; the core's D.2 bullet list is **not** edited to add it — the same discipline as that core's own omission of its `Should Fix and Nice to Have observations:` bullet when no file carries one.

**Narrow findings-read exception.** Counting findings for the trip-wires crosses this flow's core rule (`user_review_fixes_instructions_core.md` → `## What you must NOT do`: *"Do NOT read the contents of any reviewer findings file. The path is enough."*) — a rule this core carries with **no** exception clause of its own and re-asserts at D.2 when scanning `<per_item_findings_root>`. That core is not edited. The four-axis exception stated in `${CLAUDE_PLUGIN_ROOT}/instructions/improvement_observations_instructions.md` → `## Reading review findings — the narrow Phase-D exception` therefore applies to **this** fork's core rule, at this single Phase-D point only; the axes themselves are not restated here.

---

## Override J — clarification digest (autonomous fork only)

At **Phase D** — after `Override I`'s improvement-observations write and commit, and **before** the D.2 Done summary — write the branch's clarification digest: read `${CLAUDE_PLUGIN_ROOT}/instructions/clarification_digest_instructions.md` and follow it. The write rules, the derivation, the entry format and the commit/push contract are canonical in that file and are **not** restated here. This override only names what *this fork* binds. It is the user-review-fix analogue of the task flow's `Override J` (`${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_autonomous.md`).

- **Best-effort — never a gate.** Any failure (write error, wrapper refusal, push failure) is logged and the flow proceeds to D.2 unchanged. The digest is not a release gate and must never block "branch ready for review."
- **Per branch, not per round.** The digest file is keyed on the **branch**, so this round appends only the blocks whose `## question_<n>` key the file does not already carry — including keys a preceding task run, or an earlier fix round on the same branch, already digested. The module states the append-only property in general; this is its round-specific consequence.
- **Ledger / resume (Override G).** This step runs **inside Phase D's re-runnable region** and gets **no** ledger entry of its own — do not add a `[ ]`/`[x]` flip for it. It must run **before** Override G's **`R5`** flip, with canonical-doc `### 1.8`'s completion check between the two, because `R5` is the round's last `## Fixing` entry: a pause taken *after* that flip resumes into a Phase D that resume-from-ledger skips entirely, so any block not yet written would be lost permanently.
- **D.2 Done summary.** This fork emits the module's Done-summary bullet (`📋 <N> clarification(s) digested → …`, omitted entirely when this session wrote none) alongside the branch-statistics and improvement-observations bullets in the core's D.2. The bullet text and the omit-when-zero rule are the module's; the core's D.2 bullet list is **not** edited to add it.

---

## Override K — headless QA skip (autonomous fork only)

When the active round's ledger carries `remote-skipped: qa` on its recorded `## Run mode` block (`${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` → `### 1.3`), the core's `### D.2 Done summary` QA (Phase QA) bullet is replaced by this line, and none of that bullet's arms is used:

`` QA (Phase QA): skipped — this round was launched headless by the watcher, locally or on GitHub Actions, and its sandboxed session cannot drive a browser (authority: the `remote-skipped:` line the round's ledger recorded). Run /devscene:branch-qa-test <branch> from a terminal session before merging. ``

An `R4` seeded `[-]` on this ground is therefore never reported as one of the core's configuration or `no_ui` provenances. A block with no `remote-skipped:` line, or `remote-skipped: none`, leaves the core's bullet in force. Phase QA itself is closed by the `[-]` the fix-plan fork seeded (Override G's `R4` bullet); this override words only its disclosure.

---

## Override L — commit the QA.0 UI-test plan augment (autonomous fork only)

The core's `### QA.0` step 2 dispatches `ui-tests-plan-writer`, which may add `ui_test_<K>.md` files, revise existing ones and rewrite the UI-test index. This override commits that augment.

**Trigger.** Right after `### QA.0` step 2's writer returns carrying `` `ui-tests-plan-writer.ui_test_index` `` — an `outcome` of `returned`, **or** an `outcome` of `questions` that carries it because the augment wrote files first — and before anything else that return leads to: before E.0 starts the dev server, so E.1's per-test `ui_test_pass` commits and any E.3 `review_item` commit start from a tree in which the augment is already tracked, and before the `` `ui-tests-plan-writer.questions` `` items are routed through `<ask>`, because the park commits nothing and the resumed fused command halts on any modified tracked file before it reaches QA.0. A resumed QA.0 re-dispatches the writer and fires this override again on its return; wrapper exit 3 then covers an unchanged plan. It does **not** fire on an `outcome` of `no_ui` (nothing was written).

```zsh
bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact ui-test-plan --push
```

Issue it once, alone, spelled as `### Override D` → **Exact staging + commit.** spells its call. The wrapper's artifact table fixes the subject, `chore: Add UI-test plan for <branch>`, and the two paths it stages, which are this flow's `<ui_test_index>` and `<ui_test_files_dir>`; a writer whose `` `ui-tests-plan-writer.ui_test_index` `` or `` `ui-tests-plan-writer.ui_test_files_dir` `` names other paths is a `<escalate>`. No `if` and no existence guard. **Wrapper exit 3** (nothing to commit) is the normal outcome of a zero-test augment, which leaves every file byte-identical. Any other non-zero exit is surfaced, as in `### Override D` → **Wrapper exit status (surface the error).**

---

## What this file does NOT redefine

- The Setup step (branch determination, `<fix_plan_path>` / `<fix_finding_dir>` passed in by the calling command, all `<state_dir>/…` path placeholders, STOP soft-fail, counter init) — canonical in the core (the `<repo_root>` / `<app_root>` bindings only rebase the `<app_dir>` / `<reference_impl>` literals onto `$REPO_ROOT` / `$APP_ROOT`; everything else stands).
- The Safety contract (per-run STOP check, `.dispatch_counter` increment, `MAX_TOTAL_DISPATCHES`, heartbeat, compose the prompt) — unchanged, **except** Override G folds a `<state_dir>/PAUSE` check in immediately after the STOP check (autonomous fork only; see `autonomous_pause_and_ledger.md` §2.2).
- **The unit loop** — its body, the layer routing table, substitution row `UR-A`, the named exceptions and the gated per-unit review step. Canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md`, which the core cites by reference; this fork binds `<per_unit_review>` = `on` and states none of it.
- Phases A, QA (incl. the E.0–E.4 loop the core runs by reference from `plan_orchestration_instructions_core.md` → `## Phase E — QA testing`), G (the core runs `plan_orchestration_instructions_core.md` → `## Phase G — Run gates` by reference), D — every body run verbatim by reference, **except** Override K replaces `### D.2`'s QA (Phase QA) bullet when the recorded `## Run mode` block carries `remote-skipped: qa`, and `Override L`'s commit after QA.0 (both autonomous fork only).
- The stop-condition list semantics and the "What you must NOT do" list — unchanged (`<escalate>` / `<ask>` only reroute *where* a stop surfaces in the headless entry point), **except** Override I's narrow, Phase-D-only read exception to the path-only findings rule (autonomous fork only; canonical in `improvement_observations_instructions.md`).
- The clarification-channel file format, the consume-then-archive contract, and the ask-vs-assume policy — canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_autonomous.md`.
