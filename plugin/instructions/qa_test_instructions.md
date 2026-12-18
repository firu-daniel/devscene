# Context: instructions for Claude on how to run a supervised UI/browser QA session on the current branch.

## Resolved values

The tokens below resolve from the runtime or from the adopting repository's `devscene.config.json`. Every other `<…>` name in this file is resolved where it appears.

| Token | Class | How to resolve it |
|---|---|---|
| `<repo_root>` | derived at runtime | The absolute root of the checkout this session runs in. Take it from a **bare** `git rev-parse --show-toplevel` and build every literal path from it. Never nest the `$(…)` in another command, or carry it across Bash calls in a shell variable. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<scripts_dir>` | config value | `scriptsDir` — the directory the generated wrapper scripts live in: the one the configured `commands.devServer` string in the next row normally points into. The QA helper scripts this file names by path (`find-free-port.sh`, `poll-dev-server.sh`, `kill-dev-server.sh`, and the `reserve-qa-user.sh` / `release-qa-user.sh` pair it names only to disclaim) are **not** under it — they are plugin assets, addressed as `${CLAUDE_PLUGIN_ROOT}/scripts/<name>.sh`. |
| `<dev_server_cmd>` | config value | `commands.devServer`. It **normally** holds the repo-relative wrapper invocation — `bash` followed by that wrapper's path under `<scripts_dir>` (i.e. `bash <scriptsDir>/start-dev-server.sh`). **Run the configured string as-is**, appending only the port: never rebuild it from its parts, and never write an absolute path in its place. If that call is **refused**, run `bash <scripts_dir>/start-dev-server.sh` instead and report in your return which string you ran. |
| `<qa_port_seed>` | config value | `qa.portSeed` — the base the QA port probe counts up from. Default `3001`. |
| `<qa_creds_path>` | config value | `qa.credentialsPath` — the repo-relative path of the gitignored test-account file. Read only when `phases.qa` is `true`, and read by the qa-tester, never by this flow. |

---

This is the **supervised** QA flow, triggered by `/devscene:branch-qa-test`. It is the opt-in, hands-on counterpart to **Phase E** of `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` (the automatic QA phase the semi-autonomous task-plan orchestrator runs, entering the core through its `…_semi_autonomous.md` fork). The difference is the same as `/devscene:branch-review` vs the semi-autonomous review phase: **this flow presents findings to the user and stops. It never auto-fixes and never commits.** The user drives next steps (fix manually, run `/devscene:branch-implement-review`-style follow-up, or run the semi-autonomous QA loop if they want the fixes applied and committed automatically).

You drive the agents; you do **not** edit app code, you do **not** edit the UI-test plan, and you do **not** commit. Reuse the existing conventions — do not invent parallel ones:

- Dev-server lifecycle: the **Phase E convention** in `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` (`### E.0 Start the dev server`). You own the server lifecycle; the qa-tester only consumes an already-running one.
- The `qa-tester` invocation contract: the **Phase E.1** block — **one qa-tester dispatch per UI-test case** (`test_ids` of one), not one dispatch for the whole plan. **Do NOT inherit Phase E.1's per-test mark-pass step.** The semi-autonomous Phase E flips the UI-test index `**Test N**` checkbox to `[x]` (via a `commit-on-branch.sh --unit ui_test_pass` call) after each per-test PASS; this supervised flow is contractually **non-committing / read-only** on the UI-test index, so it does **not** flip those checkboxes and does **not** make that call. It only **reports** PASS to the user. Do not "keep it in lockstep" with the auto flow's marking step — the marking step belongs to the committing flow only.
- Per-test return aggregation: the **Phase E.2** convention — the orchestrator assembles the per-dispatch returns into a single round-level QA-review index.
- The `qa_reviews` family paths: Phase E's shape, **round suffix included** — `<qa_review_findings_dir>` = `<state_dir>/qa_reviews/<branch>_qa_review[_<round>]/`. Phase E re-binds it per re-test round from a `<round>` counter it carries in-session; a supervised session carries no counter across invocations, so **step 3 resolves it from disk** to the next free slot. Inside that folder the qa-tester writes namespaced per-dispatch artefacts (`qa_review_<iteration>_t<T>.md` index + `finding_t<T>_<N>.md` findings) and you assemble the merged round index `qa_review_<iteration>.md`. Resolve the folder through the placeholder every time; never write it as a literal.

## Flow

### 1. Ensure a UI-test plan exists

**Skip this flow unless `phases.qa` is `true` in `devscene.config.json`.**

1. Determine the current git branch with `git branch --show-current`.
2. Confirm the story index exists at `<state_dir>/story_plans/<branch>_story_plan.md` (the writer and qa-tester need it). If missing, stop and ask the user.
3. Check whether the UI-test plan **index** exists at `<state_dir>/ui_test_plans/<branch>_ui_test_plan.md`.
   - **If it is missing**, dispatch `ui-tests-plan-writer` in initial-write mode:

     ```
     Write the UI-test plan.
     Branch: <branch>
     Inputs: task prompt <state_dir>/task_prompts/<branch>_task_prompt.md, story index <state_dir>/story_plans/<branch>_story_plan.md, per-task files <state_dir>/task_plans/<branch>/
     Outputs: index <state_dir>/ui_test_plans/<branch>_ui_test_plan.md and per-test files <state_dir>/ui_test_plans/<branch>/ui_test_<N>.md
     ```

   - **If it already exists**, do NOT re-write it by default. Only if the user explicitly asks to refresh it (e.g., because behaviour changed since it was written), dispatch `ui-tests-plan-writer` in augment mode. First resolve the four path placeholders the prompt carries: `<fix_plan_path>` is the **latest** round's fix-plan index — list `ls <repo_root>/<state_dir>/user_reviews/ | grep -E '<branch>_fix_plan(_[0-9]+)?\.md$'` and take the name with the highest numeric suffix, the unsuffixed file being round 1, joined to `<state_dir>/user_reviews/`; `<fix_finding_dir>` is that index's stem with the `.md` dropped and a `/` added; `<ui_test_index>` is `<state_dir>/ui_test_plans/<branch>_ui_test_plan.md`; `<ui_test_files_dir>` is `<state_dir>/ui_test_plans/<branch>/`. Then send the prompt quoted from `${CLAUDE_PLUGIN_ROOT}/agents/ui-tests-plan-writer.md` → `## Invocation contract`, byte for byte:

     ```
     Augment the UI-test plan. Branch: <branch>. Additional input: user-review fix plan <fix_plan_path> (+ its finding_<K>.md files under <fix_finding_dir>). Index: <ui_test_index>. Per-test files: <ui_test_files_dir>.
     ```

     (Augment mode reads the existing plan and only adds/revises cases for behaviour the fixes changed — see `ui-tests-plan-writer.md`. Pass the augment input only if such a fix plan exists; otherwise just tell the user the plan is current and skip the refresh.)
4. **Present the UI-test plan summary to the user and pause for approval before testing.** Read the writer's return as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states:
   - An `outcome` of `returned` → report `` `ui-tests-plan-writer.ui_test_index` ``, `` `ui-tests-plan-writer.ui_test_files_dir` `` and `` `ui-tests-plan-writer.tests_count` `` (do not paste the plan body — the user can open the index). Once the user approves the plan, continue.
   - An `outcome` of `no_ui` (the writer wrote no plan because the branch renders no interactively-testable UI) → tell the user there is nothing to QA on this branch, giving `` `ui-tests-plan-writer.reason` ``, then **stop** — do **not** start the dev server (step 2) or dispatch the qa-tester; there is no plan to run.
   - An `outcome` of `questions` → surface each `` `ui-tests-plan-writer.questions` `` item verbatim and stop; do not proceed to testing until the user answers and you re-dispatch the writer with each answer appended to the prompt between the markers of `${CLAUDE_PLUGIN_ROOT}/instructions/untrusted_input.md` → `## The markers`.
   - An `outcome` of `blocker`, or the third consecutive return that fails the check (`${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## A return that fails the check`) → stop and report `` `ui-tests-plan-writer.blocker` `` or the check that failed.

### 2. Start the dev server (background)

The helper invocations in this step and in step 5 name a script under the **plugin root** and never spell that root themselves: resolve it and issue an absolute path — the rule, what a refused *resolved* invocation means, and that the root is never searched for are all in `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `### E.0 Start the dev server`, its **Resolve the plugin root before you issue any command in this phase.** paragraph.

Follow the **Phase E.0 convention** verbatim — do not invent a different mechanism:

1. **Assign the port.** Run the resolved path to `find-free-port.sh` with `<qa_port_seed>` as its one argument, and capture its stdout as **`<qa_port>`**, the first free port ≥ `<qa_port_seed>`. A non-zero exit means "QA dev server failed to start" — stop and surface to the user.
2. **Start the dev server.** Run the command configured at `commands.devServer` — `<dev_server_cmd>`, with `<qa_port>` appended — **in the background**. Never start the server with a raw package-manager command or the dev server's own binary. Capture the **PID** and the **log path** it prints; where a pre-start step's output precedes them, capture the last occurrence of each. A pre-start failure prints one `…: the pre-start step failed, so the server was not launched` line and no PID line at all: that is a build failure, not a taken port, so report it rather than retrying the probe. A start that succeeds on a port other than `<qa_port>` means the adopter's command line lacks the stack's strict-port flag. **Read the log through Bash, never with the file-reading tool:** `tail -n 50 <the log path just captured>`, or `cat`. If the start fails because the port was taken between probe and bind, re-run step 1 and retry — **at most 3 total attempts**; after that, stop and surface "QA dev server failed to start" to the user.
3. **Readiness poll:** run the resolved path to `poll-dev-server.sh` with `<qa_port>` as its one argument. A non-zero exit (timeout) means "QA dev server failed to start" — stop and surface to the user. **A `0` exit counts only while your own dev-server process is still running:** run `ps -p <pid>` on step 2's PID — **bare**, with no `-o` format string — and grade its **exit status**: `0` means alive, non-zero means gone. If that PID is gone, another run's server answered: take step 2's retry path instead of recording `base_url`.

   **If the `ps` probe is refused**, do **not** proceed on the poll alone. Read the step-2 log for the server's own bind or exit error: if it shows one, take step 2's retry path; if it shows none, go on to step 4. If the log cannot be read either, report that the liveness check could not run and which route was refused, then **stop and let the user decide** whether to test against an unverified server.
4. Record `base_url = http://localhost:<qa_port>`.

You own this server. **You tear it down in step 5** — when QA finishes (PASS or FAIL) and on any halt (server-start failure, a qa-tester `blocker` (an `outcome` of `blocked` is not a halt), user abort). You do **not** own the QA user: the qa-tester reserves and releases the account each test needs itself (its "Which user" contract) — you never read creds, pass a user, or call `${CLAUDE_PLUGIN_ROOT}/scripts/reserve-qa-user.sh` / `${CLAUDE_PLUGIN_ROOT}/scripts/release-qa-user.sh`.

### 3. Bind this round's findings folder, then dispatch `qa-tester` once per UI-test case

**Resolve `<round>` to the next free slot, and bind `<qa_review_findings_dir>` to it.** Each `/devscene:branch-qa-test` invocation is one QA round, and this branch may already carry earlier rounds — written by a previous supervised run or by the semi-autonomous Phase E. Run `ls -d <state_dir>/qa_reviews/<branch>_qa_review <state_dir>/qa_reviews/<branch>_qa_review_* 2>/dev/null` (name the unsuffixed folder separately: a lone `_*` glob that matches nothing aborts the command in zsh) and pick the **next free** suffix: if no folder exists, `<round> = 1` and `<qa_review_findings_dir> = <state_dir>/qa_reviews/<branch>_qa_review/` (unsuffixed); otherwise `<round>` = one past the highest existing suffix and `<qa_review_findings_dir> = <state_dir>/qa_reviews/<branch>_qa_review_<round>/`. Same next-free rule as `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fixes_instructions_core.md` → `### QA.0 Resolve the round suffix, then augment the UI-test plan`. Reusing an occupied folder overwrites that round's merged index and its per-test finding files in place — a silent loss.

`iteration = 0` — and it stays `0` in **every** round: the round number lives in the folder segment, never in a file name (Phase E, `#### Notes on the QA-review paths`).

Read the UI-test plan **index** at `<state_dir>/ui_test_plans/<branch>_ui_test_plan.md` to get the ordered test-case list. **Loop over those test cases, in order**, dispatching `qa-tester` **once per case** with the **same per-single-test invocation contract as Phase E.1** (`test_ids` of one — a fresh agent session per test, each establishing its own starting state per `qa-tester.md` → `## Preconditions`):

```
ui_test_index: <state_dir>/ui_test_plans/<branch>_ui_test_plan.md
ui_test_files_dir: <state_dir>/ui_test_plans/<branch>/
test_ids: <N>
base_url: http://localhost:<qa_port>
findings_folder: <qa_review_findings_dir>
iteration: 0
# test_credentials — optional; omit it (the qa-tester self-reads the creds file). See below.
```

Read each dispatch's return as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states, keyed by test number; this step routes an `outcome` of `PASS`, `FAIL`, `blocked` or `blocker`. Do not branch to step 4 until you have looped every test in the index — except on an `outcome` of `blocker` or a third failing return (`## A return that fails the check`), which you surface immediately per step 4. A `blocked` return is collected like any other, and the loop goes on to dispatch the next test. You do not read or pass credentials — the qa-tester self-reads them (below).

**No auto-skip on `[x]` here.** The semi-autonomous Phase E skips readiness entries already marked `[x]` so QA resumes across rounds (it marks on pass). This supervised flow is non-committing and **never marks**, so any `[x]` in the index reflects prior automatic-flow history, not this session. It therefore does **not** auto-skip `[x]` entries: it runs the test cases the **operator selects** — by default the full index loop above, or a focused `test_ids` subset the operator asks for (e.g. re-run only the cases that failed). The skip-`[x]` resume behaviour is specific to the automatic semi-autonomous flow.

(The qa-tester saves a file for every test that passed or failed, per `${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md` → `## The saving rule`, and creates `<qa_review_findings_dir>` itself with the first one — do NOT `mkdir -p` here. It namespaces its per-dispatch artefacts by test id — `qa_review_0_t<N>.md` index, plus `finding_t<N>_<M>.md` findings for a failing test — so dispatches do not collide. This flow commits none of these files.)

**Where `test_credentials` come from.** The qa-tester reads them itself. Never read them, check for them or pass them. If they are **absent or empty**, each auth-gated test returns an `outcome` of `blocked`; it takes step 4's blocked arm, which is **not** a stop — relay each blocked test to the user.

**Test scenarios** (the project's own test-scenario rules, including any cross-account visibility rules it has) are documented in `.claude/qa_test_scenarios.md` — the adopter-side file `init` writes when `phases.qa` is `true`, and the single shared source the qa-tester and ui-tests-plan-writer also read. **That file holds the rules; `<qa_creds_path>` holds the account-specific values.** Do not re-derive gating semantics here.

### 4. Aggregate the per-test returns, present findings to the user, and STOP

Fold the per-test returns from step 3 into a single round outcome, mirroring **Phase E.2**:

- **An `outcome` of `blocked`** — record each `qa-tester.blocked_tests.test_id` and its `qa-tester.blocked_tests.cause` for this round and continue; do not stop. It wrote no file and is neither a pass nor a failure. Report every blocked test to the user, by id and cause, alongside the round outcome below.
- **Round PASS** — *only* if **every** per-test dispatch returned an `outcome` of `PASS` or an `outcome` of `blocked`. Report to the user that QA passed, naming each blocked test as `Test <T> — <cause>` (none named when no test was blocked) and, when at least one test passed, `<qa_review_findings_dir>` as the folder holding the passing tests' files, uncommitted. Tear down the dev server (step 5) and stop. (No index is assembled when the whole round passes, and — unlike the semi-autonomous Phase E — the UI-test index `**Test N**` checkboxes are **not** flipped to `[x]`: this flow never commits, so it reports PASS without marking the index.)
- **An `outcome` of `blocker`, or a third failing return** — this step's `error` route (dev server unreachable, etc.) → surface `qa-tester.blocker`, or the check that failed, to the user verbatim the moment any dispatch returns it — do not let later per-test dispatches mask it. Tear down the dev server (step 5) and stop. Do not continue.
- **Round FAIL** — if no dispatch took the `blocker` route but **at least one** returned an `outcome` of `FAIL`. The qa-tester wrote each failing test's namespaced per-dispatch artefacts to disk (`qa_review_0_t<N>.md` index + `finding_t<N>_<M>.md` findings in `<qa_review_findings_dir>`). **Assemble the merged round index** at `<qa_review_findings_dir>qa_review_<iteration>.md` (iteration `0`) exactly as Phase E.2 describes, from the indices the `FAIL` returns name — a `## Context` paragraph whose per-test roll-up counts pass, fail and blocked tests, plus a single `## Phase 2 Readiness — Ordered Fix List` enumerating every failing test's findings once, each pointing at its `finding_t<N>_<M>.md` — so the user (or a follow-up flow) reads one readiness list, not N fragmented ones. (Assembling the index is a workflow-document edit, the supervised counterpart to Phase E.2; you do **not** edit app code or the per-finding files.) Then **present the findings to the user** — point them at the merged index path and summarise the headline counts (total `must_fix` across tests, total findings) and each blocked test as `Test <T> — <cause>`. Do NOT paste the full review. **Do NOT auto-fix and do NOT commit** — this supervised flow stops here, exactly like `${CLAUDE_PLUGIN_ROOT}/instructions/code_review_instructions.md` ends with "the review is on disk, stop here, fixes happen in a separate session." Tell the user their options for applying the fixes:
  - Fix manually, then re-run `/devscene:branch-qa-test` to re-verify; or
  - Run a `/devscene:branch-implement-review`-style follow-up against the QA-review index (it carries the byte-identical `## Phase 2 Readiness — Ordered Fix List`, so it loops through the normal implementer and reviewer agents and the commit step); or
  - Run the **semi-autonomous QA loop** (Phase E of `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md`, reached through its `…_semi_autonomous.md` fork) if they want the fixes applied and committed automatically.

If anything in the findings is unclear or seems off, do not patch over it — ask the user clarification questions, or re-dispatch the qa-tester with a focused `test_ids` subset (e.g., re-run only the cases that failed). Re-running QA after a fix is a fresh round the **user** initiates, not something you loop automatically — that re-run resolves its own next-free round folder in step 3, so it never overwrites this round's artefacts.

### 5. Tear down the dev server

Kill the background dev-server process started in step 2 before exiting — on PASS, on FAIL, and on any halt — by running the resolved path to `kill-dev-server.sh` (the rule cited in step 2) with `<qa_port>` as its one argument. **Always pass `<qa_port>`**: a portless call kills the human's own dev server. The script is a no-op if nothing is listening. The supervised flow then ends: the review (if any) is on disk; fixes happen in a separate session the user chooses.
