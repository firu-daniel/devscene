# Autonomous user-review fix loop

Autonomous variant. Run Phase **QA** of `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fixes_instructions_core.md`, from its QA.1+ on, verbatim by reference, with the bindings below and the overrides that follow them.

**The interactive tests are the whole of this fork.** Where the core sends Phase QA on to Phase G, flip `R4` as `## Override G` states and return to the calling command, whose steps start the flow host again. Run no other part of the core: its Phase A, QA.0, Phase G and Phase D, and every step after the flip of `R4`, are the flow host's.

---

## Resolved values

Mode-contract **bindings** are the values this fork supplies to the core. **Path placeholders** (`<branch>`, `<fix_plan_path>`, `<ui_test_index>`, `<qa_review_findings_dir>`, `<qa_fix_findings_root>`, `<round>`, …) resolve from the core's `## Setup (once per session)`.

The tokens below resolve from the runtime or from the adopting repository's `devscene.config.json`.

| Token | Class | How to resolve it |
|---|---|---|
| `<repo_root>` | derived at runtime | The absolute root of the checkout this run is executing in, written `$REPO_ROOT` in the paths below; the commit and push wrapper invocations spell it as the literal path it resolves to. Take it from a **bare** `git rev-parse --show-toplevel` and build every literal path from it. Never nest the `$(…)` in another command, or carry it across Bash calls in a shell variable. |
| `<MAIN_REPO>` | derived at runtime | The main checkout — the path a bare `printenv DEVSCENE_MAIN_REPO` prints, else the path `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` resolves, and a stop with its sentence when it resolves none. Spell it as a literal absolute path in the command, never through a substitution or a variable. |
| `<app_dir>` | config value | `appDir` — the app's directory inside the checkout, repo-relative. The **binding** `<app_root>` below is built from it (`<repo_root>/<app_dir>`). |
| `<scripts_dir>` | config value | `scriptsDir` — the directory the wrapper scripts live in. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<protected_branches>` | config value | `protectedBranches`, together with the branch `defaultBranch` names — the branches the hard boundary below protects. |

---

## Mode contract — bindings

One row per binding declared in `user_review_fixes_instructions_core.md` → `## Mode contract — bindings this file uses`, carrying **this flow's value**.

| Binding | Value for this flow |
|---|---|
| `<escalate>` | **Surface the blocker live.** Stated in full in ``### `<escalate>` / `<ask>` — the clarification reroute`` below. |
| `<ask>` | **Surface the questions live**, as the same subsection below states for `<escalate>`. |
| `<park_answer_lookup>` | `none` |
| `<repo_root>` | The **current run copy** root, never the main checkout, resolved as `## Resolved values` above states. Derive it **once at session start**. |
| `<app_root>` | `APP_ROOT=$REPO_ROOT/<app_dir>`. It is **not** a working directory: run every configured `commands.*` string from `$REPO_ROOT`, exactly as written. |
| `<per_unit_review>` | **`on`** — the per-unit `layer-reviewer` step runs between implementer and the commit step, and its convergence cap applies with it. Its body is `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `### Per-unit review step`. |
| `<commit_call>` | `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --push` — the prefix of **every** commit this flow lands, ahead of the call's `--unit` / `--artifact` arguments. Stated in full in ``### `<commit_call>` — the main checkout's wrapper, with `--push` `` below. |
| `<reentry_command>` | `/devscene:branch-start-user-review-fix-autonomous` |
| `<next_step_note>` | `none` |

### `<escalate>` / `<ask>` — the clarification reroute

`<escalate>` applies at every point where the core, or a section it cites, names it, and nowhere else.

**First apply the ask-vs-assume policy** (`${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy`). When the policy says *ask*, **tear down the Phase QA dev server if it is running**, then stop and surface every blocker or question to the user **live** and verbatim. Name the phase, and for each blocker or question the item or finding it arose on, the latest findings-file path where applicable, and the concrete decision needed. Write no question file. Once they reply, go on from the point that stopped.

**On resume**, go on as `## Override G` → **Resume-from-ledger.** states. Before any work, read **every** top-level answered pair whose `question_<n>.md` names a Phase `QA` origin, and **append each question file and its answer to the next dispatch prompt for the blocked item or phase**, each file between the markers of `${CLAUDE_PLUGIN_ROOT}/instructions/untrusted_input.md` → `## The markers`. A pair whose question opens `Raised by: user_review_setup`, `Raised by: user_review_fix_planning`, `Raised by: user_review_fixes`, `Raised by: user_review_ui_test_plan`, `Raised by: user_review_run_gates`, `Raised by: user_review_docs_survey`, `Raised by: user_review_branch_statistics`, `Raised by: user_review_improvement_observations`, `Raised by: user_review_clarification_digest` or `Raised by: user_review_run_complete`, or names an origin that opens `Phase G`, is the flow host's: on a resume, never read its answer and never append the pair to any dispatch. Before Phase D, never open, quote or summarise a Phase G pair's `answer_<n>.md`: tell the pair's origin from its `question_<n>.md` alone. Leave every pair where it is.

**Neither binding reaches a STOP-file halt.**

### `<commit_call>` — the main checkout's wrapper, with `--push`

**Every** commit this orchestrator lands is one Bash call beginning with this value: the unit loop's step-5 `--unit review_item` call (row `E.3`), the `--unit review_plan_file` and `--unit ui_test_pass` commits of the QA run, and this fork's own `--artifact` commits (Override G).

- **Never call the run copy's own copy of the wrapper.**
- **Every placeholder in the call is spelled literally** — `<MAIN_REPO>`, `<repo_root>` and each argument written as the text it resolves to, with no `$` anywhere in the command — and the call is issued once, alone (`${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` §1.6).
- **The push is best-effort inside the wrapper.** `--push` pushes the run branch after exit 0 or exit 3, never after a refusal; no `pushed:` value undoes the commit, and none is escalated: `refused` is the push guard's refusal and needs no action (§1.6).

---

## Override A — worktree-relative reads

Leave every `<state_dir>/…` reference exactly as the core writes it: it already resolves inside this run copy.

---

## Override B — global kill switch

Besides the per-run `<state_dir>/STOP`, honor a **global** kill switch. At session start, if `<MAIN_REPO>/<state_dir>/AUTONOMOUS_STOP` exists, halt before dispatching anything and report it. Do NOT delete it. Never look for it under `$REPO_ROOT`, which in a run is the run copy.

---

## Hard boundary — no auto-merge / push / PR (load-bearing, restated intentionally)

This fork must **never**:

- merge to a branch in `<protected_branches>`,
- push to a branch in `<protected_branches>`, or
- open or push a pull request.

---

## Override E — every commit pushes through `--push` (autonomous user-review-fix fork only)

Every commit this fork lands pushes the run branch through `--push`, inside the same wrapper call; no commit point issues a push of its own.

---

## Override G — pause/resume + flow-progress ledger (fixing half)

The mechanism is canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md`, "canonical-doc" below. The ledger already exists on entry: never create it.

**Flip `R4` and no other entry**: every other one is the flow host's. Never flip an `R4` seeded `[-]`, in either direction.

Flip `R4` once the QA run (QA.1+) passed, with the UI-test index all `[x]` or only per-test-blocked tests left `[ ]` (E.2's round PASS), or on `no_ui`, which is no `<ui_test_index>` on disk. In this order:

1. Add the entries `## Override I` asks for before the flip.
2. Write the report as `## The report for the user` states.
3. Write and commit the dispatch-additions record of the interactive tests, where they owe one — the core's `## Phase boundaries` step (`${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## Write point — once per phase, never per dispatch`).
4. Edit the ledger, then issue this call once, alone, as canonical-doc §1.6 states, with every placeholder written as the text it resolves to:

```zsh
bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact ledger-flip --entry R4 --push
```

Once this flip is committed, return to the calling command at once: ask the user nothing and start no gate. Where Phase QA halts with `R4` still `[ ]`, end there: do not flip it and do not return to the calling command.

**Resume-from-ledger.** On (re-)entry apply canonical-doc §1.7. When the first `[ ]` entry is `R4`, run the QA run, resuming from the UI-test index. When it is any other entry, or none is `[ ]`, run nothing and return to the calling command.

**Honoring a PAUSE.** The core's **safety contract**, which this fork runs by reference, checks `<state_dir>/STOP` before every dispatch; **immediately after** that check apply canonical-doc §2.2 — check `<state_dir>/PAUSE`, and if present pause at the next clean tracked-tree boundary (append `<state_dir>/PAUSE_PROGRESS.md`, write `<state_dir>/PAUSE_ACK`, emit `PAUSED: <branch> — <phase>`, end the session).

**Self-pause on API overload.** When an Agent dispatch dies on an API-infrastructure error rather than on anything the sub-agent did (`Agent terminated early due to an API error: API Error: 529 Overloaded`, likewise `500` / `503`), apply canonical-doc **§2.5**: it is not a reviewer `FAIL` and advances no iteration cap — re-dispatch immediately, then once more after a backoff of **at most 60 s**, and on the third consecutive failure **self-pause** (append `<state_dir>/PAUSE_PROGRESS.md` with the reason + the undelivered dispatch + any dirty tracked paths, write `<state_dir>/PAUSE_ACK`, emit `PAUSED: <branch> — <phase> (API overload)`, end the session). Unlike a §2.2 pause this one does **not** wait for a clean tracked-tree boundary. A verdict lost with the dispatch — a `qa-tester` PASS whose mark-pass commit never landed — is re-earned on resume, not trusted from the note: its index box is still `[ ]`. ⚠️ Never schedule a `Monitor`, never sleep for minutes, and never end the turn intending to continue after a backoff.

---

## Override I — improvement observations intake (autonomous fork only)

Write what went wrong in the interactive tests to the notes file, `$REPO_ROOT/<state_dir>/scratch/session_observations/<branch>/user_review_<n>.md`, `<n>` being the round in the ledger's first line, `(engine: user_review, round <n>)`. The flow host takes it over from there. Of `${CLAUDE_PLUGIN_ROOT}/instructions/improvement_observations_instructions.md`, "the module" below, follow `## What the orchestrator may log — rules`, `## The entry format` and the parts named below, and nothing else.

**How to add an entry.** Read the notes file first. When it already holds an entry with the same `## ` heading, add nothing. Otherwise append the entry with the file tool and leave the earlier ones as they are. Entries an earlier session of this round left count towards the module's cap of 5.

**Note a problem when you meet it**, before you go on, halt or pause.

**Before you flip `R4`**, add the entries below from the committed files. They do not count towards the cap of 5. Add none for a condition that did not occur, and where an entry is already there with other figures, correct it in place.

**The round's ledger commit.** First find `<ledger_hash>`. Read the first line of `<state_dir>/flow_progress/<branch>_progress.md`. Run `git log --format='%h %s'` and read it newest first. At each `chore: Add flow-progress ledger for <branch>` line, run `git show <hash>:<state_dir>/flow_progress/<branch>_progress.md` with that line's hash and compare its first line with the one you read. Go on while the two are equal, and stop at the first that differs or at the end of the log. The last hash whose first line was equal is `<ledger_hash>`. Where there is none, log that, add none of the entries below, and go on to the next step before the flip.

Then find this round's QA files:

```zsh
git log --diff-filter=A --format= --name-only <ledger_hash>..HEAD -- <state_dir>/qa_reviews <state_dir>/qa_review_point_reviews
```

- **This round's merged indices** are the `qa_review_0.md` files it prints in `<state_dir>/qa_reviews/<branch>_qa_review/` and `<state_dir>/qa_reviews/<branch>_qa_review_<round>/`. Each is one QA round that failed.
- **A fix's layer reviews** are the `item_<N>/review_<i>.md` files it prints in the folder of the same name under `<state_dir>/qa_review_point_reviews/`, `<N>` being the place of the fix's entry in that round's merged index.

The entries, each `category: optimization` but the last:

- **Three or more QA rounds** — `## The interactive tests needed three or more QA rounds`. Report the number of merged indices and the split the module's **Comparing rounds** rules give.
- **Three or more layer reviews of one fix** — `## A fix of the interactive tests needed three or more layer reviews`. Name each such fix by its QA round and `Finding <K>`, with the count the module's **Counting rounds.** rules give and the split its **Comparing rounds** rules give.
- **A reviewer that changed nothing** — `## The layer review of the interactive tests' fixes changed nothing`, when there is at least one layer review and none has a `## Must Fix` heading. Report the number of fixes it passed.
- **A finding two reviewers raised alike** — `## Two reviewers raised the same finding in the interactive tests`, when a layer review of a fix raises substantially the finding `qa-tester` raised for it. Name the fix and the finding.
- **A finding raised in three or more units** — `## The same kind of finding came up in three or more units of the interactive tests`. A unit is a UI test, the `<T>` of the `finding_t<T>_<M>.md` file an entry points at, or a fix. Name the kind, the units and the reviewer.
- **Index-only commits** — `## Commits of the interactive tests' fixes held no work file`. Find them as the module's **Index-only commit** trip-wire states, and list what it reports for each.
- **A finding closed without a fix** — one entry per commit, headed `## QA finding <K> was closed without a fix (<short SHA>)`, derived as the module's `## Dispositioned units — an entry per unit closed without a fix` states, its category included. The readiness indices are this round's merged indices, with `Finding K`, and the detail-file roots are their folders.

For the last two, keep only a commit after `<ledger_hash>` that changes one of this round's merged indices: another review's commit can carry the same token.

These bind every entry:

- Write no other observation: no other trip-wire of the module, and nothing about another part of the round.
- Run no machine-path check, never commit the notes file, and flip no entry for it.
- **Best-effort — never a gate.** Log any failure and go on.
- A halt or a pause leaves the notes file as it is, for the next session.

**Narrow findings-read exception.** The module's `## Reading review findings — the narrow Phase-D exception` applies to the core's path-only findings rule (`## What you must NOT do`) at one point only, before the flip of `R4`, and only to the finding titles of this round's merged indices and to the titles and headings of its fixes' layer reviews. For the entry on a reviewer that changed nothing, look for the `## Must Fix` heading in every one of those reviews.

---

## The report for the user

Write what only this session knows of the interactive tests to `$REPO_ROOT/<state_dir>/scratch/session_report/<branch>/user_review_<n>.md`, `<n>` as in `## Override I`. The user is shown the whole file, word for word, at the round's end, so address it to them. It takes what the core's Phase E keeps for `### D.2 Done summary`. It holds, where it applies:

- each test still blocked, as `Test <T>` with its cause, from `qa-tester.blocked_tests.test_id` and `qa-tester.blocked_tests.cause`;
- `liveness unverified` with its reason, where E.0 step 3 could check neither the dev server's process nor its log;
- that the dev server is torn down, where this session started one;
- each assumption this session made under the ask-vs-assume policy that no fix's detail file records.

With nothing to tell, write no file.

- **When.** Before the flip of `R4`, after the notes, and before a halt or a pause that ends this session.
- **A file an earlier session of this round left.** Read it first, add to it, and correct what is no longer true, such as a blocked test that has passed since.
- Never commit it.
- **Best-effort — never a gate.** Log a failure to write it and go on.

---

## What this file does NOT redefine

Everything else is canonical in the core and in the two files it cites, `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` and `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md`. These changes apply:

- Of the core's phases only Phase QA runs, from QA.1+ on. It ends at the flip of `R4` and the return to the calling command.
- Override B adds the global kill switch.
- Override E has every commit push in its own call.
- Override G flips `R4`, and its PAUSE check follows the STOP check.
- Override I writes the notes file, and may read titles and headings of the interactive tests' reviews before the flip of `R4`.
- `## The report for the user` writes the report file.
