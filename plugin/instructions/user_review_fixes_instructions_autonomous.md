# Autonomous user-review fix loop

Have the findings of **one failed round of interactive tests** fixed: the list a `findings:` line of the flow host names. Run `### E.3 Fix loop` of `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` over it, with the bindings below and the overrides that follow them, under these sections of `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fixes_instructions_core.md`, "the core" below:

- `## Setup (once per session)`, **without its reset of the dispatch count**: never write `0` to `<state_dir>/.dispatch_counter`. The first time a `findings:` line sends this session here, read the number in that file, `0` when it is absent, and keep it as this session's start for every later list too;
- `## Safety contract — applies before EVERY Agent dispatch`, with one change to its step 2: halt when `total_dispatches` less this session's start is above `MAX_TOTAL_DISPATCHES`. The heartbeat keeps showing `total_dispatches` itself;
- `## What you must NOT do`.

Run no other part of either core. The `phases.qa` gate is met whenever a `findings:` line names a list: do not test it again. Heartbeats carry the `QA` phase tag, e.g. `[QA · Finding 2 · presentation · iter 0] → layer-implementer  (#N)`.

**Take these three from the `findings:` path**, anew each time the calling command sends you here, and never from the core's `## Setup`:

| Placeholder | Value |
|---|---|
| `<qa_review_path>` | The `findings:` path, repo-relative: its leading `<repo_root>/` removed. |
| `<qa_review_findings_dir>` | The folder that holds `<qa_review_path>`, with its closing `/`. |
| `<qa_fix_findings_root>` | `<state_dir>/qa_review_point_reviews/<that folder's name>/` |

**When every entry of the list is `[x]`**, on entry too, do these in order. Do not go on to E.4.

1. Add the entries `## Override I` asks for after a list's last fix.
2. Write the report as `## The report for the user` states.
3. Write and commit the dispatch-additions record of these fixes, where they owe one (`${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## The entry format`, `## Commit mechanics`).
4. Return to the calling command at once: ask the user nothing, and start no test and no gate.

**A halt or a pause with an entry still `[ ]` ends the session there.** Do not return to the calling command.

---

## Resolved values

Mode-contract **bindings** are the values this fork supplies to the cores. **Path placeholders** resolve from the core's `## Setup (once per session)`, except the three the opening above gives.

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

`<escalate>` applies at every point where a section this fork runs, or one it cites, names it, and nowhere else.

**First apply the ask-vs-assume policy** (`${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy`). When the policy says *ask*, stop and surface every blocker or question to the user **live** and verbatim. Name the finding it arose on, the latest findings-file path where applicable, and the concrete decision needed. Write no question file. Once they reply, go on from the point that stopped.

Read no question file and no answer file of the branch, and leave every one where it is.

**Neither binding reaches a STOP-file halt.**

### `<commit_call>` — the main checkout's wrapper, with `--push`

**Every** commit this orchestrator lands is one Bash call beginning with this value. There are two: the unit loop's step-5 `--unit review_item` call for each finding (row `E.3`), and `--artifact dispatch-additions` for the dispatch-additions record.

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

The pause mechanism is canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md`, "canonical-doc" below.

**Edit no ledger entry**, `R4` included: every one is the flow host's.

**Resume** only at the list a `findings:` line printed in this session names, at its first `[ ]` entry. With no such line, run nothing and return to the calling command.

**Honoring a PAUSE.** The core's **safety contract**, which this fork runs by reference, checks `<state_dir>/STOP` before every dispatch; **immediately after** that check apply canonical-doc §2.2 — check `<state_dir>/PAUSE`, and if present pause at the next clean tracked-tree boundary (append `<state_dir>/PAUSE_PROGRESS.md`, write `<state_dir>/PAUSE_ACK`, emit `PAUSED: <branch> — <phase>`, end the session).

**Self-pause on API overload.** When an Agent dispatch dies on an API-infrastructure error rather than on anything the sub-agent did (`Agent terminated early due to an API error: API Error: 529 Overloaded`, likewise `500` / `503`), apply canonical-doc **§2.5**: it is not a reviewer `FAIL` and advances no iteration cap — re-dispatch immediately, then once more after a backoff of **at most 60 s**, and on the third consecutive failure **self-pause** (append `<state_dir>/PAUSE_PROGRESS.md` with the reason + the undelivered dispatch + any dirty tracked paths, write `<state_dir>/PAUSE_ACK`, emit `PAUSED: <branch> — <phase> (API overload)`, end the session). Unlike a §2.2 pause this one does **not** wait for a clean tracked-tree boundary. ⚠️ Never schedule a `Monitor`, never sleep for minutes, and never end the turn intending to continue after a backoff.

---

## Override I — improvement observations intake (autonomous fork only)

Write what went wrong in the fixes of the interactive tests to the notes file, `$REPO_ROOT/<state_dir>/scratch/session_observations/<branch>/user_review_<n>.md`, `<n>` being the user-review round in the ledger's first line, `(engine: user_review, round <n>)`. The flow host takes it over from there. Of `${CLAUDE_PLUGIN_ROOT}/instructions/improvement_observations_instructions.md`, "the module" below, follow `## What the orchestrator may log — rules`, `## The entry format` and the parts named below, and nothing else.

**How to add an entry.** Read the notes file first. When it already holds an entry with the same `## ` heading, add nothing. Otherwise append the entry with the file tool and leave the earlier ones as they are. Entries already there from earlier in this user-review round, another session's included, count towards the module's cap of 5.

**Note a problem when you meet it**, before you go on, halt or pause.

**After a list's last fix**, add the entries below from the committed files, over **all** lists of this user-review round and not only the one just fixed. They do not count towards the cap of 5. Add none for a condition that did not occur. Where an entry is already there, correct it in place, and take it out when its condition no longer holds.

**The round's ledger commit.** First find `<ledger_hash>`. Read the first line of `<state_dir>/flow_progress/<branch>_progress.md`. Run `git log --format='%h %s'` and read it newest first. At each `chore: Add flow-progress ledger for <branch>` line, run `git show <hash>:<state_dir>/flow_progress/<branch>_progress.md` with that line's hash and compare its first line with the one you read. Go on while the two are equal, and stop at the first that differs or at the end of the log. The last hash whose first line was equal is `<ledger_hash>`. Where there is none, log that, add none of the entries below, and go on to the report.

Then find the files of this user-review round's tests and fixes:

```zsh
git log --diff-filter=A --format= --name-only <ledger_hash>..HEAD -- <state_dir>/qa_reviews <state_dir>/qa_review_point_reviews
```

- **The lists** are the `qa_review_0.md` files it prints in `<state_dir>/qa_reviews/<branch>_qa_review/` and `<state_dir>/qa_reviews/<branch>_qa_review_<round>/`. Each is one test round that failed.
- **A fix's layer reviews** are the `item_<N>/review_<i>.md` files it prints in the folder of the same name under `<state_dir>/qa_review_point_reviews/`, `<N>` being the place of the fix's entry in that list.

The entries, each `category: optimization` but the last:

- **Three or more layer reviews of one fix** — `## A fix of the interactive tests needed three or more layer reviews`. Name each such fix by its test round and `Finding <K>`, with the count the module's **Counting rounds.** rules give and the split its **Comparing rounds** rules give.
- **A reviewer that changed nothing** — `## The layer review of the interactive tests' fixes changed nothing`, when there is at least one layer review and none has a `## Must Fix` heading. Report the number of fixes it passed.
- **A finding two reviewers raised alike** — `## Two reviewers raised the same finding in the interactive tests`, when a layer review of a fix raises substantially the finding `qa-tester` raised for it. Name the fix and the finding.
- **A finding raised in three or more units** — `## The same kind of finding came up in three or more units of the interactive tests`. A unit is a UI test, the `<T>` of the `finding_t<T>_<M>.md` file an entry points at, or a fix. Name the kind, the units and who raised it, `qa-tester` or `layer-reviewer`.
- **Index-only commits** — `## Commits of the interactive tests' fixes held no work file`. Find them as the module's **Index-only commit** trip-wire states, and list what it reports for each.
- **A finding closed without a fix** — one entry per commit, headed `## QA finding <K> was closed without a fix (<short SHA>)`, derived as the module's `## Dispositioned units — an entry per unit closed without a fix` states, its category included. The readiness indices are the lists, with `Finding K`, and the detail-file roots are their folders.

For the last two, keep only a commit after `<ledger_hash>` that changes one of the lists: another review's commit can carry the same token.

These bind every entry:

- Write no other observation: no other trip-wire of the module, and nothing about another part of the round, the tests themselves included.
- Run no machine-path check, and never commit the notes file.
- **Best-effort — never a gate.** Log any failure and go on.
- A halt or a pause leaves the notes file as it is, for the next session.

**Narrow findings-read exception.** The module's `## Reading review findings — the narrow Phase-D exception` applies to the core's path-only findings rule (`## What you must NOT do`) at one point only, after a list's last fix, and only to the finding titles of the lists and to the titles and headings of their fixes' layer reviews. For the entry on a reviewer that changed nothing, look for the `## Must Fix` heading in every one of those reviews.

---

## The report for the user

Write each assumption this session made in the fixes under the ask-vs-assume policy, and that no fix's detail file records, to `$REPO_ROOT/<state_dir>/scratch/session_report/<branch>/user_review_<n>.md`, `<n>` as in `## Override I`. Write nothing else in it. The user is shown the whole file, word for word, at the round's end, so address it to them.

With nothing to tell, write no file.

- **When.** After a list's last fix, once the notes are written, and before a halt or a pause that ends this session.
- **A file already there from earlier in this round.** Read it first, add to it, and correct what is no longer true.
- Never commit it.
- **Best-effort — never a gate.** Log a failure to write it and go on.

---

## What this file does NOT redefine

Everything else is canonical in the sections the opening names and in `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md`. These changes apply:

- Of the two cores only E.3 runs, under the three sections of the core the opening names. It ends at the last fix's closing steps and the return to the calling command.
- The core's `## Setup (once per session)` does not reset the dispatch count, `MAX_TOTAL_DISPATCHES` limits the dispatches since this session's start, and the three QA placeholders come from the `findings:` path.
- The `phases.qa` gate is not tested again, and heartbeats carry the `QA` phase tag.
- Override B adds the global kill switch.
- Override E has every commit push in its own call.
- Override G edits no ledger entry, resumes only at a list this session was given, and has its PAUSE check follow the STOP check.
- Override I writes the notes file, and may read titles and headings of the lists and of their fixes' layer reviews after a list's last fix.
- `## The report for the user` writes the report file.
