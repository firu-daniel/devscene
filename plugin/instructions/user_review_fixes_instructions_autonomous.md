# Autonomous user-review fix loop

Autonomous variant. Run two parts of `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fixes_instructions_core.md`, verbatim by reference, with the bindings below and the overrides that follow them. The ledger's first `[ ]` entry says which, as `## Override G` → **Resume-from-ledger.** states:

- **Phase QA from its QA.1+ on.** Where the core sends Phase QA on to Phase G, flip `R4` as `## Override G` states and return to the calling command, whose steps start the flow host again.
- **Phase D**, when the calling command sends you here after the improvement observations. It starts at the ledger's first open entry after `R5o`: the clarification digest, `## Override J`, or, with `R5c` resolved, the completion check of `## Override G`.

The core's Phase A, QA.0, Phase G and D.1 are the flow host's, and so are the documentation phase and the improvement observations: run no part of them.

Run the core's `## Setup (once per session)` once per session: a later entry in the same session goes on with the values and the dispatch counter of the first run of it.

---

## Resolved values

Mode-contract **bindings** are the values this fork supplies to the core. **Path placeholders** (`<branch>`, `<fix_plan_path>`, `<fix_finding_dir>`, `<per_item_findings_root>`, `<qa_review_findings_dir>`, `<qa_fix_findings_root>`, `<round>`) resolve from the core's `## Setup (once per session)`.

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
| `<next_step_note>` | **Optional next round.** If the user has further observations after this fix cycle, they drop them with `/devscene:branch-user-review <branch>: <observations>` again — that command computes the next round itself (`<branch>_review_<n>.md`; never an edit-and-re-drop of an already-processed round), and the watcher starts that round, whose fix-plan half produces the matching `<branch>_fix_plan_<n>.md`. This orchestrator does NOT auto-trigger that next round — the user drops it out-of-band when (and if) they want it. |

### `<escalate>` / `<ask>` — the clarification reroute

`<escalate>` applies at every point where the core, or a section it cites, names it, and nowhere else.

**First apply the ask-vs-assume policy** (`${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy`), with one exception: a failed Phase-D completion check (`## Override G` below) always goes to the user. For that check, and when the policy says *ask*, **tear down the Phase QA dev server if it is running**, then stop and surface every blocker or question to the user **live** and verbatim. Name the phase, and for each blocker or question the item or finding it arose on, the latest findings-file path where applicable, and the concrete decision needed. Write no file. Once they reply, go on from the point that stopped.

**On resume**, go on as `## Override G` → **Resume-from-ledger.** states. Before any work, read **every** top-level answered pair whose `question_<n>.md` names a Phase `QA`/`D` origin, and **append each question file and its answer to the next dispatch prompt for the blocked item or phase**, each file between the markers of `${CLAUDE_PLUGIN_ROOT}/instructions/untrusted_input.md` → `## The markers`. Never append a pair whose question opens `Raised by: user_review_clarification_digest` or `Raised by: user_review_run_complete` to any dispatch. A pair whose question opens `Raised by: user_review_setup`, `Raised by: user_review_fix_planning`, `Raised by: user_review_fixes`, `Raised by: user_review_ui_test_plan`, `Raised by: user_review_run_gates`, `Raised by: user_review_docs_survey`, `Raised by: user_review_branch_statistics` or `Raised by: user_review_improvement_observations`, or names an origin that opens `Phase G`, is the flow host's: on a resume, never read its answer and never append the pair to any dispatch. Before Phase D, never open, quote or summarise a Phase G pair's `answer_<n>.md`: tell the pair's origin from its `question_<n>.md` alone. Leave every pair where it is.

**Neither binding reaches a STOP-file halt.**

### `<commit_call>` — the main checkout's wrapper, with `--push`

**Every** commit this orchestrator lands is one Bash call beginning with this value: the unit loop's step-5 `--unit review_item` call (row `E.3`), the `--unit review_plan_file` and `--unit ui_test_pass` commits of the QA run, and this fork's own `--artifact` commits (Override G, Override J, Override M).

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

The autonomous flow ends at **Phase D "branch ready for review"** and must **never**:

- merge to a branch in `<protected_branches>`,
- push to a branch in `<protected_branches>`, or
- open or push a pull request.

---

## Done summary

On Override M's fallback arm, also roll up every assumption made under the ask-vs-assume policy during this run. Always take the fixes' assumptions from the lines opening `**Assumption:** ` in the files under `<fix_finding_dir>`, and from the lines opening `**Assumption:** ` in the files under `<test_fix_findings_dir>` of every gate round of this round's `<gate_key>`.

### Override E — every commit pushes through `--push` (autonomous user-review-fix fork only)

Every commit this fork lands pushes the run branch through `--push`, inside the same wrapper call; no commit point issues a push of its own.

---

## Override G — pause/resume + flow-progress ledger (fixing half)

The mechanism is canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md`, "canonical-doc" below. The ledger already exists on entry: never create it.

**Flip `R4`, `R5c` and `R5`, and no other entry** — each flip an edit of the ledger, then **one** call, issued once, alone, in the form `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` §1.6 gives it. Flip `R4` alone. `R5c` and `R5` ride on their step's own commit and are flipped alone only where their overrides say so. The flip-alone call:

```zsh
bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact ledger-flip --entry <entry-id> --push
```

`<entry-id>` is the flipped entry's id (`R4`, `R5c`, `R5`), and every placeholder is written as the text it resolves to. Flip:
- `R4` — after the QA run (QA.1+) passes: the UI-test index all `[x]`, or only per-test-blocked tests left `[ ]` (E.2's round PASS); or on `no_ui`, which is no `<ui_test_index>` on disk.

  Before the flip, first add the entries `## Override I` asks for, then write and commit the dispatch-additions record below.

  Never flip an `R4` seeded `[-]`, in either direction.

  Once this flip is committed, return to the calling command at once: ask the user nothing and start no gate. Where Phase QA halts with `R4` still `[ ]`, end there: do not flip it and do not return to the calling command.
- **Phase D's two closing entries, in this order.**
  - `R5c` — as **Override J** states.
  - `R5` — last. First canonical-doc `### 1.8`'s completion check, over this round's `R1`–`R3`, `RU`, `R4`, `RG`, `R5d`, `R5s`, `R5o` and `R5c`; where it fails, leave `R5` `[ ]`, emit no Done summary, and halt through the core's `## Stop conditions` entry for it. Then **Override M**, which flips `R5`.

**The dispatch-additions record of the interactive tests precedes the flip of `R4`.** Where Phase QA owes one, write and commit it — the core's `## Phase boundaries` step — before that flip (`${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## Write point — once per phase, never per dispatch`). Phase D owes none: you dispatch no agent there.

**Resume-from-ledger.** On (re-)entry apply canonical-doc §1.7. When the first `[ ]` entry is `R4`, run the QA run, resuming from the UI-test index. When it is `R5c` or `R5`, run Phase D: start at that entry and run no resolved step again. When it is any other entry, `R5o` or an earlier one, or none is `[ ]`, run nothing and return to the calling command.

**Honoring a PAUSE.** The core's **safety contract**, which this fork runs by reference, checks `<state_dir>/STOP` before every dispatch; **immediately after** that check apply canonical-doc §2.2 — check `<state_dir>/PAUSE`, and if present pause at the next clean tracked-tree boundary (append `<state_dir>/PAUSE_PROGRESS.md`, write `<state_dir>/PAUSE_ACK`, emit `PAUSED: <branch> — <phase>`, end the session).

**Self-pause on API overload.** When an Agent dispatch dies on an API-infrastructure error rather than on anything the sub-agent did (`Agent terminated early due to an API error: API Error: 529 Overloaded`, likewise `500` / `503`), apply canonical-doc **§2.5**: it is not a reviewer `FAIL` and advances no iteration cap — re-dispatch immediately, then once more after a backoff of **at most 60 s**, and on the third consecutive failure **self-pause** (append `<state_dir>/PAUSE_PROGRESS.md` with the reason + the undelivered dispatch + any dirty tracked paths, write `<state_dir>/PAUSE_ACK`, emit `PAUSED: <branch> — <phase> (API overload)`, end the session). Unlike a §2.2 pause this one does **not** wait for a clean tracked-tree boundary. A verdict lost with the dispatch — a `qa-tester` PASS whose mark-pass commit never landed — is re-earned on resume, not trusted from the note: its index box is still `[ ]`. ⚠️ Never schedule a `Monitor`, never sleep for minutes, and never end the turn intending to continue after a backoff.

---

## Override I — improvement observations intake (autonomous fork only)

Write what went wrong in the interactive tests to the notes file, `$REPO_ROOT/<state_dir>/scratch/session_observations/<branch>/user_review_<n>.md`, `<n>` being the round in the ledger's first line, `(engine: user_review, round <n>)`. The flow host takes it over from there. Of `${CLAUDE_PLUGIN_ROOT}/instructions/improvement_observations_instructions.md`, "the module" below, follow `## What the orchestrator may log — rules`, `## The entry format` and the parts named below, and nothing else.

**How to add an entry.** Read the notes file first. When it already holds an entry with the same `## ` heading, add nothing. Otherwise append the entry with the file tool and leave the earlier ones as they are. Entries an earlier session of this round left count towards the module's cap of 5.

**Note a problem when you meet it**, before you go on, halt or pause.

**Before you flip `R4`**, add the entries below from the committed files. They do not count towards the cap of 5. Add none for a condition that did not occur, and where an entry is already there with other figures, correct it in place.

First find this round's QA files. Take `<ledger_hash>` as Override M's **The round's ledger commit.** states, then run:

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

## Override J — clarification digest (autonomous fork only)

**Skip this override whole when the ledger's `R5c` is already resolved**, except its **D.2 Done summary.** rule: go on to Override G's `R5` completion check. With `R5c` open, everything below applies.

At **Phase D**, as its first step and **before** Override G's `R5` completion check, write the branch's clarification digest: read `${CLAUDE_PLUGIN_ROOT}/instructions/clarification_digest_instructions.md` and follow it.

- **Best-effort — never a gate.** Log any failure and go on.
- **Per branch, not per round.** Append only the blocks whose `## question_<n>` key the file does not already carry, whichever run or round wrote them.
- **Ledger / resume (Override G).** The step owns `R5c`. The module's commit call also carries `--flip R5c`. Flip `R5c` alone when the step changed no file, a branch that parked on nothing included, or its commit did not land, after any revert the module's `## Commit mechanics` asks for.
- **D.2 Done summary.** Only on Override M's fallback arm, emit the module's bullet (`📋 <N> clarification(s) digested → …`, omitted when this session wrote none) beside the improvement-observations bullet. A session that skipped this override takes `<N>` from what the run driver digested in this round:

  1. Take `<ledger_hash>` as Override M's **The round's ledger commit.** states.
  2. Read `git show HEAD:<state_dir>/clarification_digests/<branch>.md` and `git show <ledger_hash>:<state_dir>/clarification_digests/<branch>.md`. In each, count the lines that are exactly `## question_<n>` with nothing after the number, leaving out quoted text as `${CLAUDE_PLUGIN_ROOT}/instructions/clarification_digest_instructions.md` → `## The entry format` → **The heading is the key.** defines it. A commit that does not hold the file counts 0.
  3. `<N>` is the first count less the second. Leave the bullet out when `<N>` is 0.

---

## Override K — headless QA skip (autonomous fork only)

On Override M's fallback arm, when the active round's ledger carries `remote-skipped: qa` on its recorded `## Run mode` block (`${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` → `### 1.3`), the core's `### D.2 Done summary` QA (Phase QA) bullet is replaced by this line, and none of that bullet's arms is used:

`` QA (Phase QA): skipped — this round was launched headless by the watcher, locally or on GitHub Actions, and its sandboxed session cannot drive a browser (authority: the `remote-skipped:` line the round's ledger recorded). Run /devscene:branch-qa-test <branch> from a terminal session before merging. ``

Where `<ui_test_index>` does not exist, use this line instead:

`` QA (Phase QA): skipped — nothing to run: the branch renders no UI, so it has no UI-test plan. ``

A block with no `remote-skipped:` line, or `remote-skipped: none`, leaves the core's bullet in force.

---

## Override L — the Done summary's UI-test plan bullet (autonomous fork only)

On Override M's fallback arm, fill the core's **UI-test plan (QA.0)** bullet by this rule, in place of the core's `git status` rule. With `phases.qa` `false` on the recorded `phases:` line, use the core's "phase not enabled" arm. Otherwise run `git log --format=%s` and read it newest first, down to the first `chore: Flow progress <entry-id> for <branch>` whose `<entry-id>` is `R1`, `R2` or `R3`:

- A `chore: Add UI-test plan for <branch>` line → **updated**.
- No such line, and `<ui_test_index>` on disk → **nothing to add**.
- No `<ui_test_index>` on disk → the `no_ui` arm.

`<tests_count>` is what `grep -cE '^[0-9]+\. \[[ x]\]' <ui_test_index>` prints, the number of entries in the index.

---

## Override M — the round's section of the run summary (autonomous fork only)

This override replaces the core's `### D.2 Done summary` bullet list. Run it once Override G's `R5` completion check has passed and before `R5` is flipped. Spell every command as the `<commit_call>` subsection states. It is best-effort, never a gate: no exit of any call below is a `<escalate>`.

1. Run `bash <scripts_dir>/run-summary.sh write-round <branch>` as one plain foreground command.
2. On exit `0`, issue `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact run-summary --flip R5 --push` once, alone. Exit 0 or 3: `R5` is ticked; go to the closing message. Exit 4: issue the same call once more.
3. On any other exit of step 2's call, or a second exit 4: log the `error:` line, run `bash <scripts_dir>/run-summary.sh put-back <branch>` as one plain foreground command, log its `run-summary: <cause>` line if it fails, then flip `R5` alone, in Override G's flip-alone form, and go to the closing message.
4. When step 1 exits non-zero: flip `R5` alone, in the same form, and take the fallback arm.

**The closing message** is the section step 1 printed after its `written:` / `unchanged:` line, verbatim, followed only by what this session alone knows:

- where the QA run ran in this session, the confirmation that its dev server has been torn down, and `liveness unverified` with its reason where the core's **QA (Phase QA)** bullet calls for it;
- where this session holds it, the cause of a blocked test, or of a digest step that wrote or committed nothing;
- word for word, each `note:` line of this session's flow host calls that says the branch statistics or the improvement observations were not written, not taken over, not committed or not pushed;
- an assumption this session made that the section does not list;
- the commit outcome, when step 2 did not land.

Then close with `<next_step_note>`, and stop.

**The fallback arm** is the core's `### D.2 Done summary` bullets, with this fork's own rules for them, after one line naming the failure and quoting step 1's `run-summary: <cause>` stderr line. Leave the report of gate runs that went uncollected out of the core's **Run gates** bullet.

- **The round's ledger commit.** Read the first line of `<state_dir>/flow_progress/<branch>_progress.md`. Run `git log --format='%h %s'` and read it newest first. At each `chore: Add flow-progress ledger for <branch>` line, run `git show <hash>:<state_dir>/flow_progress/<branch>_progress.md` with that line's hash and compare its first line with the one you read. Go on while the two are equal, and stop at the first that differs or at the end of the log. The last hash whose first line was equal is `<ledger_hash>`. Where there is none, say so in each bullet that needs it, in place of its figure.
- **The Branch statistics bullet.** You did not run D.1: fill the core's bullet by its second arm, with this rule. Run `git log --format=%s <ledger_hash>..HEAD`:
  - A `chore: Update branch statistics for <branch>` line → the path `<state_dir>/branch_statistics/<branch>/statistics.md`, and the `success_rate` headline read from that file's `## Summary`.
  - No such line → say that no branch statistics were written for this round. Give the cause from the `silent-failure` entry about the branch statistics that this round added to `<state_dir>/improvement_observations/<branch>.md`, where there is one; otherwise say that the cause is unreachable to this session.
- **The improvement-observations bullet**, beside the branch-statistics one: `📋 <N> improvement observation(s) logged → <state_dir>/improvement_observations/<branch>.md`. Count the lines opening `## ` in `git show HEAD:<state_dir>/improvement_observations/<branch>.md`, and in `git show <ledger_hash>:<state_dir>/improvement_observations/<branch>.md`. A commit that does not hold the file counts 0. `<N>` is the first count less the second. Leave the bullet out when `<N>` is 0 or less.
- **The dispositioned items.** This is the rule arm **(a)** of the core's bullet asks for. Find the commits and their causes as `${CLAUDE_PLUGIN_ROOT}/instructions/improvement_observations_instructions.md` → `## Dispositioned units — an entry per unit closed without a fix` states, and keep only those after `<ledger_hash>`. The index a commit changes tells which item it closed; drop a commit that changes none of these:
  - `<fix_plan_path>` → `Finding <K>`;
  - a merged QA index, `qa_review_0.md` in `<state_dir>/qa_reviews/<branch>_qa_review/` or `<state_dir>/qa_reviews/<branch>_qa_review_<round>/` → `QA finding <K>`;
  - a `<test_fix_plan_path>` of this round's `<gate_key>` → `Test fix <K>`, with its `<gate_round>`.

---

## What this file does NOT redefine

Everything else is canonical in the core and in the two files it cites, `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` and `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md`. These changes apply:

- The core's Phase A, QA.0, Phase G and D.1 are not run.
- Phase QA ends at the flip of `R4` and the return to the calling command.
- Phase D runs from the first open entry after `R5o`, when the calling command sends you here.
- Override B adds the global kill switch.
- Override E has every commit push in its own call.
- Override G flips the session's ledger entries, and its PAUSE check follows the STOP check.
- Override I writes the notes file, and may read titles and headings of the interactive tests' reviews before the flip of `R4`.
- Override J adds the clarification digest to Phase D.
- Override K replaces D.2's QA bullet when the ledger records `remote-skipped: qa`.
- Override L replaces the core's `git status` rule for D.2's UI-test plan bullet.
- Override M replaces D.2's bullet list. Its fallback arm states the rules for the Branch statistics and dispositioned bullets and adds the improvement-observations one.
