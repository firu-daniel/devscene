# Autonomous task run — the session's part, and two contracts every autonomous flow shares

---

## Resolved values

The tokens below resolve from the runtime or from the adopting repository's `devscene.config.json`. Every other `<…>` name in this file is resolved where it appears.

| Token | Class | How to resolve it |
|---|---|---|
| `<repo_root>` | derived at runtime | The absolute root of the checkout this run is executing in, as the calling command took it. |
| `<MAIN_REPO>` | derived at runtime | The main checkout — the path a bare `printenv DEVSCENE_MAIN_REPO` prints, else the path `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` resolves, and a stop with its sentence when it resolves none. Spell it as a literal absolute path in the command, never through a substitution or a variable. |
| `<plugin_root>` | derived at runtime | The plugin's absolute root, as the calling command took it. |
| `<scripts_dir>` | config value | `scriptsDir` — the repo-relative directory of the generated wrapper scripts; `devscene-scripts/` when the key is absent. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<parity_vocabulary>` | config value | `parity.referenceName` — the name of the reference implementation this project is kept in parity with. Read **only** when `phases.parity` is `true`. |

---

## The session's part

The flow host is the program behind `flow-walker.sh`. It takes every step of the run, the interactive tests, the closing steps and the end-of-run checks included, except the fixes of a failed round of interactive tests.

1. **Issue the first command**, one literal line with no `$`, from `<repo_root>`. `<branch>` is the branch the calling command took. Put a value that holds a space in single quotes.

   ```
   bash <MAIN_REPO>/<scripts_dir>/flow-walker.sh run --engine task --branch <branch> --plugin-dir <plugin_root>
   ```

2. **Act on what it prints** as `${CLAUDE_PLUGIN_ROOT}/instructions/terminal_walk.md` states, until `action: done`, or until another action or a failed call ends the run.
3. **On `action: done` with `next: E`**, a round of interactive tests failed. Go to the calling command's step for its fixes with the path of the `findings:` line, straight on in this session. There is no approval gate: do not pause or ask.
4. **On `action: done` with no `next:` line**, the run is over. Tell the user, in this order, and end:
   1. That the run was already finished, when the first call of this session is the one that ended here and a `note:` line says so. After any other call, leave that note out: this session finished the run.
   2. The `## Task run` section of the file the `summary:` line names, word for word. With no `summary:` line, show the `note:` lines that say why there is none, those of this session's earlier calls included. When none says why, say that the branch holds no committed run summary.
   3. **Optional next step.** If you have observations after your hands-on review, drop them with `/devscene:branch-user-review <branch>: <your observations>` — see `${CLAUDE_PLUGIN_ROOT}/samples/sample_user_review.md` for the shape of a usable list.

   Never start that fix cycle yourself.

These bind every step above:

- An agent's return is the flow host's to read. Never check it, act on it or start its agent again on your own.
- Add nothing to a prompt, a `context_notes:` line included.
- When a question quotes a blocker that opens `workflow park point: `, also show the user the `### Workflow change (applied by hand)` section of the file the blocker names, copied verbatim. Tell the user to commit that change on `<branch>`, on top of its tip in this checkout, and push it by hand, and to answer only then: an answer alone changes nothing.

---

## Clarification channel — file format (canonical, single source of truth)

This section is the **one** authoritative definition of the file-based clarification channel. Two writers write its question files: the flow host, in every run the watcher (`<scripts_dir>/autonomous-watcher.sh`) launched and in the part of a run typed in a terminal that it drives, which is all but the fixes of a failed round of interactive tests in a task run, and all but the interactive tests in a user-review round; and the prompt-injection screen's script. A session writes no question of its own.

- **Directory:** `<state_dir>/clarifications/<branch>/`, inside the run copy, so each run copy has its own. The question, answer and archived files are **machine-local**: none is ever committed. The record that survives the run copy is the flow host's digest of each resolved pair, the committed `<state_dir>/clarification_digests/<branch>.md`.
- **Question file:** `question_<n>.md`, **one file per park**, holding every question that park raises, where `<n>` is a 1-based index unique across the **whole branch directory, its `answered/` archive included**, and never reused: take the next index above the highest `question_<n>.md` present in **either** location, never merely the next free name at the top level, and never overwrite an existing `question_<n>.md`. The prompt-injection screen (`${CLAUDE_PLUGIN_ROOT}/instructions/prompt_injection_screen.md`) is a further writing site, and its park may span **one screen park plus one re-ask per original question file whose answer was flagged**, each its own `question_<n>.md` at its own index and each keeping its own origin; a launch with nothing but flagged answers writes only the re-asks. Each file is **self-contained**: it must carry enough context for the user to answer cold, with no access to the live session. It opens with which agent/phase raised the park (e.g. `task-plan-writer`, or `Phase A1.5 business-parity-reviewer`) and the latest findings path where one applies, then carries one `## Q<k> — <decision needed>` section per question, `<k>` counting from 1, each self-contained and stating at minimum:
  - why it is high-stakes / irreversible / unresolvable-from-source (per the ask-vs-assume policy below — a question is only written when the policy says *ask*),
  - the concrete decision needed and any options the run is choosing between.

  The file states the questions only and **names no answer channel** — no instruction to write `answer_<n>.md`, to run a command or to comment — because the same file reaches whoever answers through whichever channel they use, and each channel states its own answer form. An addressing hint, where one helps, is channel-neutral: *"Answer addressing each question by its `Q<k>` label."*
- **Answer file:** the user answers the whole park by dropping one sibling `answer_<n>.md` in the same directory. **Pairing is by index `<n>`** — `answer_3.md` answers `question_3.md`. Rulings address questions by `Q<k>`; a park of one question needs no label, and text addressed to no label answers every question in the park. A question the answer does not address stays open and is never assumed: the flow host asks it again in a **new** question file, at the next index, and a session in a part of a run it drives itself asks it live.
- **Parks written before this layout:** several one-question files form one park; every rule here applies to them unchanged.
- **The run never deletes its own `question_<n>.md`.** It writes the question and yields; it does not clean up.
- **Consume-then-archive (single ordering contract for resume).** The watcher resumes a parked run only when **every** top-level `question_<n>.md` has its `answer_<n>.md`. It leaves every answered pair at the top level of `<state_dir>/clarifications/<branch>/` until the resumed run exits. **Only after** that exit does it move **every pair answered at the top level when that session launched** to `<state_dir>/clarifications/<branch>/answered/`, whether the launch was a park resume, a pause resume or a fresh launch; a pair written during the resumed session stays at the top level for the next resume. In a run typed in a terminal, the flow host archives a pair once it was used, and it leaves a pair a later phase raised at the top level; a session archives none. Who reads a pair depends on the origin its question file names:
  - **An origin that opens `Phase G`** — read by the flow host alone, in a task run and in a user-review round, typed in a terminal or not, and only when the run reaches Phase G. It goes by `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round` → **Which Phase G answers G.0 consumes.** One archived unread before then is still found under `answered/` by G.0, which judges consumption from the committed index's `Park answer consumed:` line, not from where the pair sits.
  - **`Phase B review questions` or `Phase C2 review questions`** — read by the flow host for the reviewer, in a run the watcher launched and in one typed in a terminal, and only when the run re-enters that review. One archived unread before then is still found under `answered/`, its consumption judged from the review index's `Park answer consumed:` line the same way.
  - **`Raised by: prompt-injection-reviewer (prompt-injection screen)`** — appended to no writer in either flow: its answer was screened and decides nothing.
  - **Any other origin, task flow** — read by the flow host, for the agent or step the origin names. A session reads none.
  - **Any other origin, user-review-fix flow** — the pairs of the fix planning, of the fixes, of the UI-test plan update, of the gates, of the documentation phase, of the branch statistics, of the improvement observations, of the clarification digest, of the completion and of the end-of-run checks are read by the flow host, and a session reads none of them; a Phase `QA` pair is read by the session, only when it reaches the blocked item or phase (`${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fixes_instructions_autonomous.md`, its **On resume** paragraph), and is archived unread when the session exits before then other than by a pause.

  An answer the prompt-injection screen flags `UNSAFE` is read by no flow — the screen removes it unread, moves its `question_<n>.md` under `answered/` when it sits at the top level, and re-asks that question verbatim at the next index, except where that question is itself a screen park, whose answer is removed with no re-ask (`${CLAUDE_PLUGIN_ROOT}/instructions/prompt_injection_screen.md` → `## Edit and resume`). A run whose resumes make no progress is held by the watcher under the status `park_loop` until an operator clears it (the harness repository's `docs/watcher.md` §4).

---

## Ask-vs-assume policy

- **Low-stakes / reversible ambiguity:** make a reasonable **documented assumption** and proceed. Do NOT park. Record the assumption in the plan (a `> Assumption:` note in the per-task file of the task it binds, or in the story index `## Context` only when it binds every task) and surface it in the run summary so the user can correct it at review.
- **Park-and-ask only for:** high-stakes / irreversible / security choices, or — when `phases.parity` is `true` — business-logic parity the writer cannot resolve from the `<parity_vocabulary>` source. These go to the user by the route of the flow that applies this policy: that flow's own `<escalate>` or `<ask>` binding, or the flow host where it runs the flow.
- **`layer-implementer` applies this policy to its own unit** (`${CLAUDE_PLUGIN_ROOT}/agents/layer-implementer.md` → **Ask or assume.**), recording each assumption as an `**Assumption:** ` line under that unit's per-task file's `**Deviations from plan:**`, never in the story index; its `blocker` is this policy's *ask*.

Every assumption a plan writer makes is recorded in the story plan and rolled up in the Done summary.
