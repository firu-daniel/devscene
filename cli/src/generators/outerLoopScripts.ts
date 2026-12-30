/**
 * Generator: the outer-loop scripts — the run watcher, the git wrappers, the worktree tooling, the
 * flow host's environment provisioner, the
 * flow walker's hand-off with its flow graph, the planning driver's three libraries, the
 * test-suite runner, the gate launcher, the
 * prompt-injection screen, the run-analytics script with its two `jq` programs, the change-request fence's opt-out check, the
 * review sweep, and the shared library
 * they all source —
 * written into the adopter's configured `scriptsDir`.
 *
 * **The rule this module exists to enforce: {@link OUTER_LOOP_SCRIPTS} is the single declaration of
 * which outer-loop files ship, where each one lands, what mode it carries and which of them an
 * agent may be allowed to run.** A file is added to the set by adding its template and its row and
 * nothing else: the template path, the write, the invocation string and the permission profile's
 * decision are all derived from the row. A `.sh` name spelled as a string literal anywhere else in
 * the CLI is a second source for this table and will drift from it.
 *
 * ## Three non-obvious choices, and where each comes from
 *
 * 1. **These templates carry no `{{token}}` and are copied verbatim.** The wrapper generator
 *    renders tokens because a wrapper's body is a *detected* value; nothing here is. Every one of
 *    these scripts reads `<repo_root>/devscene.config.json` at run time through the one shared
 *    library the `lib` row below writes beside them, because a guard whose protected-branch set was
 *    frozen into a file when `init` ran enforces the wrong set the moment `protectedBranches` changes —
 *    and that failure is silent. Verbatim copies are also what makes both re-run contracts trivial
 *    here, `create-if-absent` under `init` and `replace-if-changed` under `init --upgrade`: there is
 *    no generated content for a second run to disagree about, so a row is current exactly when it
 *    carries its template's bytes and its table mode.
 * 2. **The set is written whatever the repository looks like — there is no selection rule.** The
 *    wrapper set has one (`selectWrapper`) because a wrapper exists only for a command that
 *    resolved. These scripts are the flow's own machinery rather than a view of the adopter's
 *    commands, so every row is written on every run, and the only question a consumer asks about a
 *    row is {@link OuterLoopScript.agentInvocable}.
 * 3. **The invocation string comes from `scriptInvocation`, in `generators/scripts.ts`.** That is
 *    the single producer of `bash <scriptsDir>/<file>`, and the permission profile derives its
 *    two allow forms from that exact string, and the run watcher's per-run copy twins the absolute
 *    one. Formatting the same shape here would be a second producer, and the two would disagree
 *    the first time either is corrected.
 *
 * ## Scope this release
 *
 * This module is the **writer**, the upgrade planner ({@link planOuterLoopScriptUpgrade}) and the
 * drift reader ({@link outerLoopScriptDrift}). The wrapper scripts are none of its business: each
 * holds the adopter's own command. The set below grows one row at a time as each script's template
 * lands, and the ordering rule is the one stated on {@link OUTER_LOOP_SCRIPTS}: a row arrives in
 * the same change as its template, never before it, so a generated permission profile can never
 * allow-list a file that was never written.
 */

import { readFileSync } from 'node:fs';
import { join } from 'node:path';

import { DEFAULTS, type HarnessConfig } from '../config/model.js';
import { lstatOrUndefined, readTemplate } from '../core/paths.js';
import { normalizeRepoDir } from '../core/repoPaths.js';
import type { WritePlan, WritePolicy } from '../core/writer.js';
import { scriptInvocation } from './scripts.js';

/**
 * One outer-loop file: what it is called, where under `scriptsDir` it lands, the mode it carries
 * and whether a dispatched agent is ever the thing that runs it.
 */
export interface OuterLoopScript {
  /** File name, in `cli/templates/scripts/` and in the adopter's `scriptsDir` alike. */
  readonly file: string;
  /**
   * The subdirectory of `scriptsDir` the file lands in, mirrored in the template tree. Absent means
   * directly in `scriptsDir`, which is where every *invoked* script lives.
   */
  readonly subdir?: 'lib' | 'flows';
  /**
   * The file mode. `0o755` for a script something executes; `0o644` for one that is only ever
   * sourced or read as data, because an executable bit on a sourced library invites a caller to run
   * it instead.
   */
  readonly mode: number;
  /**
   * **The input to the permission profile's entries for these scripts, and the only one.** `true`
   * exactly when a *dispatched agent* or *the orchestrating session* is the thing that runs the
   * file — the git wrappers an agent is told to commit, push and refresh its branch through, the
   * scratch runner it executes a probe or a mutation check with, the flow walker the
   * orchestrating session steps a flow with, the test-suite runner that session grades a gate
   * round with, the prompt-injection screen that session pre-scans task data with, and the review
   * sweep the end-of-branch reviewer runs from the main checkout. The one exception is the gate
   * launcher, `true` though neither runs it: the comment above its row in {@link OUTER_LOOP_SCRIPTS}
   * gives the reason. The watcher, the daemon wrappers, the remote-run
   * script and the worktree and cleanup scripts are run by the watcher process (or the remote job)
   * or by a person, so they are
   * `false`: the flag records which of those two runs a script, and the profile follows it so an
   * agent is not handed an entry for a script nothing dispatches it to run.
   *
   * **This flag decides the permission profile and nothing else.** It does not make a script
   * unreachable: the plugin's script-allowlist guard auto-allows a `.sh` under `scriptsDir`
   * whose basename it does not deny (bounded by that guard's construct scan, which withholds the
   * allow from a command carrying `$(…)`, a backtick, `|`, `<`, a non-`${IDENT}` braced form, or a
   * `>` that is neither a descriptor duplication nor a redirection to the literal `/dev/null`), so a
   * row that must not be agent-runnable needs an entry in
   * that guard's `DENY_SCRIPT_BASENAMES` as well as `agentInvocable: false` here. The `false` rows
   * that carry that entry are `autonomous-watcher.sh`, `restart-watcher.sh`,
   * `cleanup-merged-worktrees.sh` and `remote-run.sh` — the last because a run that could dispatch
   * runs could start runs about itself (the guard is `plugin/hooks/autonomous-script-allowlist-guard.sh`).
   * For the worktree scripts, the flow host's provisioner, the notifier, the stream formatter, the run-analytics script,
   * the docs-retrieval server launcher — which the agent runner starts from `.mcp.json` — and the
   * change-request fence's opt-out check, which an interactive session runs, and the run-copy
   * restore, which acts only as the main checkout's copy aimed at a run copy — a session's own copy
   * meets its not-a-run-copy line, and from a run copy the guard does not vouch for the main
   * checkout's copy —
   * `false` is a calling convention rather than a gate: the guard auto-allows them, deliberately.
   *
   * A row is added by the change that adds its template, so this flag can only ever describe a
   * file that is really written — which is what keeps a generated profile from allow-listing a
   * path that resolves to nothing.
   */
  readonly agentInvocable: boolean;
  /**
   * The main checkout's copy of this script is a named `sandbox.excludedCommands` entry
   * (`generators/sandboxProfile.ts`). Absent means it runs sandboxed in every spelling.
   *
   * Set on the git wrappers an agent commits, pushes and refreshes through: sandboxed on macOS, a
   * commit cannot write a linked worktree's record (`docs/sandbox-verification.md` G1, F1) and a push
   * or fetch cannot reach an SSH remote (P1, F3). Set also on the gate launcher, whose main-checkout
   * copy starts the gate worker under a `bwrap` sandbox of its own on a bubblewrap host, because a
   * process a sandboxed call detaches there did not outlive the call (`docs/sandbox-verification.md`
   * F10). Set it only on a script carrying the
   * excluded-wrapper checks `templates/scripts/lib/harness-run-lib.sh` → the header's `JURISDICTION`
   * paragraph names (`hr_wrapper_main_of`, `hr_wrapper_target_check_var`,
   * `hr_worktree_config_check_var`, `hr_pinned_hooks_path`, `hr_wrapper_branch_var`), plus
   * `hr_git_env_drop` and the main checkout's protected set, as `commit-on-branch.sh`'s header
   * applies them. A script running no git command in its target — the launcher — owes
   * `hr_pinned_hooks_path` and `hr_worktree_config_check_var` nothing.
   */
  readonly runsUnsandboxed?: true;
}

/**
 * The run watcher's file name, named on its own because a second consumer needs it: `daemon/backend.ts`
 * resolves the script the daemon runs as `<repoRoot>/<scriptsDir>/<this>`, and the daemon and the
 * writer disagreeing about the name would install a unit whose program was never written.
 *
 * It is still one declaration — the row below is built from it — so the file is renamed here and
 * nowhere else.
 */
export const WATCHER_SCRIPT_NAME = 'autonomous-watcher.sh';

/**
 * The watcher restart script's file name, named on its own for the same reason
 * {@link WATCHER_SCRIPT_NAME} is: the `init --upgrade` report prints this script's invocation, because
 * a running watcher keeps the code it already parsed, and a report disagreeing with the writer would
 * tell the operator to run a file that was never written.
 *
 * The row below is built from it, so the file is renamed here and nowhere else.
 */
export const RESTART_WATCHER_SCRIPT_NAME = 'restart-watcher.sh';

/**
 * The notifier's file name, named on its own for the same reason {@link WATCHER_SCRIPT_NAME} is:
 * `doctor --test-notification` runs this file, so the command and the writer would otherwise be two
 * spellings of one name — the second source this module's header refuses.
 *
 * The row below is built from it, so the file is renamed here and nowhere else.
 */
export const NOTIFY_SCRIPT_NAME = 'autonomous-notify.sh';

/**
 * The docs-retrieval server launcher's file name, named on its own for the same reason
 * {@link WATCHER_SCRIPT_NAME} is: `generators/repoRoot.ts` → `retrievalWiring` joins it into
 * `.mcp.json`'s launcher argument, and that argument and the writer disagreeing would declare a
 * server whose program was never written.
 *
 * The row below is built from it, so the file is renamed here and nowhere else.
 */
export const DOCS_SEARCH_SERVER_SCRIPT_NAME = 'docs-search-server.sh';

/**
 * The run library's file name, named on its own for the same reason {@link WATCHER_SCRIPT_NAME} is:
 * `generators/writeProtection.ts` → `libraryDir` looks its row up to take the `subdir` it joins into
 * the write-protected paths, and a literal there would let a rename here surface only as an `init`
 * fault.
 *
 * The row below is built from it, so the file is renamed here and nowhere else.
 */
export const RUN_LIBRARY_SCRIPT_NAME = 'harness-run-lib.sh';

/**
 * The change-request fence's opt-out check's file name, named on its own for the same reason
 * {@link WATCHER_SCRIPT_NAME} is: `generators/claudeContext.ts` writes its invocation into the fence,
 * `generators/projectSettings.ts` allow-lists that invocation and `doctor/checks.ts` looks for it, and
 * any of them disagreeing with the writer would name a script that was never written.
 *
 * The row below is built from it, so the file is renamed here and nowhere else.
 */
export const TASK_OFFER_CHECK_SCRIPT_NAME = 'task-offer-check.sh';

/**
 * The walker's environment provisioner's file name, named on its own for the same reason
 * {@link WATCHER_SCRIPT_NAME} is: `flowHost/provision.ts` runs this file and `upgrade/report.ts` prints
 * its invocation, and either disagreeing with the writer would name a script that was never written.
 *
 * The row below is built from it, so the file is renamed here and nowhere else.
 */
export const FLOW_HOST_PROVISION_SCRIPT_NAME = 'flow-host-provision.sh';

/**
 * The whole outer-loop set, in the order `init` writes it: the shared library first, because every
 * other row sources it, and each further library or data file before the script that sources or
 * reads it.
 *
 * **Declared once, here.** One row is one line, and adding a script is adding its template plus its
 * row — no condition threaded through the writer, no second list to keep in step.
 */
export const OUTER_LOOP_SCRIPTS: ReadonlyArray<OuterLoopScript> = Object.freeze([
  Object.freeze({ file: RUN_LIBRARY_SCRIPT_NAME, subdir: 'lib', mode: 0o644, agentInvocable: false }),
  // Sourced by `commit-on-branch.sh` from its own `lib/`, and by nothing else; never run. Run
  // directly, it only defines functions, so `false` is a calling convention and no `DENY_SCRIPT_BASENAMES` entry is owed.
  Object.freeze({ file: 'unit-commit-lib.sh', subdir: 'lib', mode: 0o644, agentInvocable: false }),
  Object.freeze({ file: 'commit-on-branch.sh', mode: 0o755, agentInvocable: true, runsUnsandboxed: true }),
  Object.freeze({ file: 'push-branch.sh', mode: 0o755, agentInvocable: true, runsUnsandboxed: true }),
  Object.freeze({ file: 'refresh-branch.sh', mode: 0o755, agentInvocable: true, runsUnsandboxed: true }),
  // The one row that executes an ARGUMENT, so its safety is in the script rather than in this flag:
  // it runs a file only from `<state_dir>/scratch/` and refuses every other path. It carries NO
  // `DENY_SCRIPT_BASENAMES` entry in the script-allowlist guard, and that omission is the decision —
  // the guard route is what makes the runner reachable on an adoption whose profile has not been
  // regenerated, which is the whole point of shipping it as a script rather than as an interpreter
  // allow entry.
  Object.freeze({ file: 'scratch-run.sh', mode: 0o755, agentInvocable: true }),
  // The graph `devscene-flow-walker` walks: `flow-walker.sh` passes this directory as `--flows`,
  // and the watcher hands it as `--flows` to the run driver `devscene-run-driver`.
  Object.freeze({ file: 'task_plan_writing.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The setup graph the watcher's `--flows` directory carries for the run driver
  // `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'task_setup.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The user-review setup graph the watcher's `--flows` directory carries for the run driver
  // `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'user_review_setup.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The docs catalog setup graph the watcher's `--flows` directory carries for the run driver
  // `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'docs_catalog_setup.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The docs catalog documents graph the watcher's `--flows` directory carries for the run driver
  // `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'docs_catalog_documents.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The user-review fix-planning graph the watcher's `--flows` directory carries for the run driver
  // `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'user_review_fix_planning.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The user-review fix-implementation graph the watcher's `--flows` directory carries for the run
  // driver `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'user_review_fixes.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The user-review UI-test plan update graph the watcher's `--flows` directory carries for the run
  // driver `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'user_review_ui_test_plan.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The user-review interactive-tests graph. Only a user-review round typed in a terminal walks it,
  // through `flow-walker.sh run`: a headless run skips the interactive tests.
  Object.freeze({ file: 'user_review_interactive_tests.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The graph of the fixes for a failed test round of a user-review round. Only a user-review round
  // typed in a terminal walks it: a headless run skips the interactive tests.
  Object.freeze({ file: 'user_review_interactive_test_fixes.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The user-review Run gates graph the watcher's `--flows` directory carries for the run driver
  // `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'user_review_run_gates.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The user-review docs-phase graph the watcher's `--flows` directory carries for the run driver
  // `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'user_review_docs_survey.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The user-review branch-statistics graph the watcher's `--flows` directory carries for the run
  // driver `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'user_review_branch_statistics.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The user-review improvement-observations graph the watcher's `--flows` directory carries for the
  // run driver `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'user_review_improvement_observations.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The user-review clarification-digest graph the watcher's `--flows` directory carries for the
  // run driver `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'user_review_clarification_digest.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The user-review run-complete graph the watcher's `--flows` directory carries for the run
  // driver `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'user_review_run_complete.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The implementation graph the watcher's `--flows` directory carries for the run driver
  // `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'task_implementation.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The parity-review graph the watcher's `--flows` directory carries for the run driver
  // `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'task_parity_review.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The architecture-review graph the watcher's `--flows` directory carries for the run driver
  // `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'task_architecture_review.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The branch-review graph the watcher's `--flows` directory carries for the run driver
  // `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'task_branch_review.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The skeptic-review graph the watcher's `--flows` directory carries for the run driver
  // `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'task_skeptic_review.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The interactive-tests graph. Only a task run typed in a terminal walks it, through
  // `flow-walker.sh run`: a headless run skips the interactive tests.
  Object.freeze({ file: 'task_interactive_tests.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The graph of the fixes for a failed round of interactive tests. Only a task run typed in a
  // terminal walks it: a headless run skips the interactive tests.
  Object.freeze({ file: 'task_interactive_test_fixes.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The Run gates graph the watcher's `--flows` directory carries for the run driver
  // `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'task_run_gates.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The docs-phase graph the watcher's `--flows` directory carries for the run driver
  // `devscene-run-driver`: the survey, each document's write, review and commit, and the index.
  // No session walks it.
  Object.freeze({ file: 'task_docs_survey.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The branch-statistics graph the watcher's `--flows` directory carries for the run driver
  // `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'task_branch_statistics.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The improvement-observations graph the watcher's `--flows` directory carries for the run driver
  // `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'task_improvement_observations.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The clarification-digest graph the watcher's `--flows` directory carries for the run driver
  // `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'task_clarification_digest.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // The run-complete graph the watcher's `--flows` directory carries for the run driver
  // `devscene-run-driver`; no session walks it.
  Object.freeze({ file: 'task_run_complete.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }),
  // Run by the orchestrating session; no `DENY_SCRIPT_BASENAMES` entry, because it must be reachable.
  Object.freeze({ file: 'flow-walker.sh', mode: 0o755, agentInvocable: true }),
  // Run by the flow host alone; no session's instructions issue it. `agentInvocable` stays `true` so
  // the generated permission profile does not change. It carries no `DENY_SCRIPT_BASENAMES` entry.
  Object.freeze({ file: 'run-summary.sh', mode: 0o755, agentInvocable: true }),
  // Run by the orchestrating session in the Run gates phase; no `DENY_SCRIPT_BASENAMES` entry,
  // because it must be reachable.
  Object.freeze({ file: 'run-test-suite.sh', mode: 0o755, agentInvocable: true }),
  // Run by the run driver's Run gates rows alone; no session's instructions issue it. `agentInvocable`
  // stays `true` so the generated permission profile does not change. It carries no
  // `DENY_SCRIPT_BASENAMES` entry.
  Object.freeze({ file: 'launch-sandboxed-gates.sh', mode: 0o755, agentInvocable: true, runsUnsandboxed: true }),
  // Run by the flow host alone; no session's instructions issue it. `agentInvocable` stays `true` so
  // the generated permission profile does not change. No `runsUnsandboxed`: it needs no network and
  // must stay sandboxed.
  Object.freeze({ file: 'prompt-injection-screen.sh', mode: 0o755, agentInvocable: true }),
  Object.freeze({ file: 'create-worktree.sh', mode: 0o755, agentInvocable: false }),
  Object.freeze({ file: 'setup-worktree.sh', mode: 0o755, agentInvocable: false }),
  Object.freeze({ file: 'restore-run-copy.sh', mode: 0o755, agentInvocable: false }),
  // Run by `init`, a person and `doctor`'s remedy, outside the sandbox; `false` is a calling
  // convention, and no `DENY_SCRIPT_BASENAMES` entry is owed: it takes no argument and, sandboxed,
  // fails closed having changed nothing outside `<scriptsDir>/python/.venv`.
  Object.freeze({ file: FLOW_HOST_PROVISION_SCRIPT_NAME, mode: 0o755, agentInvocable: false }),
  // Started by the agent runner from `.mcp.json`, never by a dispatched agent's Bash call, so `false`
  // is a calling convention. No `DENY_SCRIPT_BASENAMES` entry: the guard auto-allowing it runs
  // nothing destructive.
  Object.freeze({ file: DOCS_SEARCH_SERVER_SCRIPT_NAME, mode: 0o755, agentInvocable: false }),
  Object.freeze({ file: 'cleanup-merged-worktrees.sh', mode: 0o755, agentInvocable: false }),
  Object.freeze({ file: 'autonomous-format-stream.sh', mode: 0o755, agentInvocable: false }),
  Object.freeze({ file: 'run-analytics.jq', subdir: 'lib', mode: 0o644, agentInvocable: false }),
  Object.freeze({ file: 'run-analytics-report.jq', subdir: 'lib', mode: 0o644, agentInvocable: false }),
  // Run by the watcher after each session. An agent reaching it through the script-allowlist guard
  // can only append sessions, and the finished Run gates rounds it reads and the matching lines of
  // their logs from the branch's `<state_dir>/test_run_logs/` lane, to
  // `<state_dir>/run_analytics/<branch>/` for the branch and checkout it names, and never rewrites
  // a recorded one, so `false` is a calling convention and it carries no `DENY_SCRIPT_BASENAMES`
  // entry.
  Object.freeze({ file: 'run-analytics.sh', mode: 0o755, agentInvocable: false }),
  Object.freeze({ file: NOTIFY_SCRIPT_NAME, mode: 0o755, agentInvocable: false }),
  Object.freeze({ file: WATCHER_SCRIPT_NAME, mode: 0o755, agentInvocable: false }),
  Object.freeze({ file: RESTART_WATCHER_SCRIPT_NAME, mode: 0o755, agentInvocable: false }),
  // Run by the watcher, the remote job or a person. Carries a `DENY_SCRIPT_BASENAMES` entry: a run that
  // could dispatch runs could start runs about itself.
  Object.freeze({ file: 'remote-run.sh', mode: 0o755, agentInvocable: false }),
  // Run by an interactive session's fence; `false` is a calling convention, and it carries no
  // `DENY_SCRIPT_BASENAMES` entry because it is read-only and prints one path.
  Object.freeze({ file: TASK_OFFER_CHECK_SCRIPT_NAME, mode: 0o755, agentInvocable: false }),
  // Run by `branch-reviewer` from the main checkout; no `DENY_SCRIPT_BASENAMES` entry, because it
  // must be reachable. No `runsUnsandboxed`: it only reads.
  Object.freeze({ file: 'review-sweep.sh', mode: 0o755, agentInvocable: true }),
] as const);

/** The templates' subdirectory under `cli/templates/`, addressed as {@link readTemplate} wants it. */
const TEMPLATE_DIR = 'scripts';

/**
 * The one bit {@link outerLoopScriptDrift} compares. Git records only this one, so a checkout under a
 * stricter umask differs from the table in its group and other bits without having drifted.
 */
const OWNER_EXECUTE_BIT = 0o100;

/** Everything {@link writeOuterLoopScripts} and {@link planOuterLoopScriptUpgrade} need. */
export interface OuterLoopScriptsOptions {
  /** The resolved repository root the scripts are written under. */
  readonly repoRoot: string;
  /** The config `init` is about to write, or the one already on disk on a re-run. */
  readonly config: HarnessConfig;
  /** The command's write plan; this generator enqueues into it and never touches `fs` itself. */
  readonly plan: WritePlan;
}

/** One outer-loop script that was written, or that a `--dry-run` reported it would write. */
export interface WrittenOuterLoopScript extends OuterLoopScript {
  /**
   * The **repo-relative** `bash <scriptsDir>/<file>` this script is invoked by — `scriptInvocation`'s
   * return value, unmodified, and form (i) of the three the permission profile emits for a row that
   * is {@link OuterLoopScript.agentInvocable}.
   */
  readonly invocation: string;
}

/** What the generator produced, for the profile generator and for `init`'s summary. */
export interface OuterLoopScriptsResult {
  /** The `scriptsDir` actually used: the config's value or the schema default, without a trailing `/`. */
  readonly scriptsDir: string;
  /**
   * The scripts that were written, in {@link OUTER_LOOP_SCRIPTS} order.
   *
   * **Read this, not the table, to decide what may be allow-listed**, and read each row's
   * `agentInvocable` to decide whether it may be at all.
   */
  readonly written: readonly WrittenOuterLoopScript[];
  /** Informational lines, one each, for the reporter's `info` — as `init` drains every generator's. */
  readonly notes: readonly string[];
}

/** How the scripts on disk differ from the shipped set. Paths are relative to `scriptsDir`, in table order. */
export interface OuterLoopScriptDrift {
  /** Rows with nothing at their path. */
  readonly missing: readonly string[];
  /** Rows whose bytes or executable bit differ, or whose path holds something other than a regular file. */
  readonly changed: readonly string[];
}

/**
 * A row's path relative to `scriptsDir`, which is also its path under `cli/templates/scripts/`.
 *
 * Exported because the permission profile needs the same answer: its repo-root-absolute form is
 * that path joined to the root, and the run watcher's per-run twin is the same path under the run
 * copy, and a row in a subdirectory is the case where re-deriving it from `file` alone would name a
 * file that is not there.
 */
export function outerLoopRelativePath(script: OuterLoopScript): string {
  return script.subdir === undefined ? script.file : `${script.subdir}/${script.file}`;
}

/**
 * The directory these scripts are written into: the configured `scriptsDir`, normalized, or the
 * schema's default for an unset key.
 *
 * The one expression for it, because a reader that wanted the same answer would otherwise spell it
 * again — and a resolver disagreeing with the writer by a trailing slash or by a default names a
 * file that was never written there.
 */
export function outerLoopScriptsDir(config: HarnessConfig): string {
  return normalizeRepoDir(config.scriptsDir ?? DEFAULTS.scriptsDir);
}

/**
 * The repo-relative invocation of the change-request fence's opt-out check —
 * `bash <scriptsDir>/task-offer-check.sh`, {@link scriptInvocation}'s string for its row.
 *
 * The one producer the fence text, the settings allow rule and `doctor` read, so the command the
 * fence tells a session to run and the rule that allows it cannot drift apart.
 */
export function taskOfferCheckInvocation(config: HarnessConfig): string {
  return scriptInvocation(outerLoopScriptsDir(config), TASK_OFFER_CHECK_SCRIPT_NAME);
}

/**
 * The exact `Bash(…)` permission rule for {@link taskOfferCheckInvocation}. No `:*` suffix, so it
 * matches the bare invocation and nothing else.
 */
export function taskOfferCheckRule(config: HarnessConfig): string {
  return `Bash(${taskOfferCheckInvocation(config)})`;
}

/**
 * Where one of these scripts lands in a wired repository — `<repoRoot>/<scriptsDir>/<relativePath>`.
 *
 * `relativePath` is {@link outerLoopRelativePath}'s answer for the row, which for every row outside
 * `lib/` is the file name itself. Both readers of a written script — `daemon/backend.ts` for the
 * watcher the daemon runs, and `doctor` for the notifier `--test-notification` invokes — resolve it
 * through this function rather than joining the three parts again, so no reader can look for a
 * script somewhere the writer would not have put it.
 */
export function outerLoopScriptPath(repoRoot: string, config: HarnessConfig, relativePath: string): string {
  return join(repoRoot, outerLoopScriptsDir(config), ...relativePath.split('/'));
}

/** The scripts a running daemon has already loaded: the watcher and the libraries it sources. */
export function daemonLoadedScriptPaths(repoRoot: string, config: HarnessConfig): ReadonlySet<string> {
  return new Set(
    OUTER_LOOP_SCRIPTS.filter(({ file, subdir }) => file === WATCHER_SCRIPT_NAME || subdir === 'lib').map((script) =>
      outerLoopScriptPath(repoRoot, config, outerLoopRelativePath(script)),
    ),
  );
}

/** A shipped script's text, addressed by its path relative to `scriptsDir`. */
function shippedScript(relativePath: string): string {
  return readTemplate(`${TEMPLATE_DIR}/${relativePath}`);
}

/**
 * Enqueue `ensure-dir` on the scripts directory and on every subdirectory a row asks for, then one
 * write per row under `policy`, carrying the row's template unchanged and its mode.
 */
function enqueueOuterLoopScripts(
  { repoRoot, config, plan }: OuterLoopScriptsOptions,
  policy: WritePolicy,
): Pick<OuterLoopScriptsResult, 'scriptsDir' | 'written'> {
  const scriptsDir = outerLoopScriptsDir(config);
  const written: WrittenOuterLoopScript[] = [];
  const ensured = new Set<string>();

  plan.add({ path: join(repoRoot, scriptsDir), policy: 'ensure-dir', label: 'outer-loop scripts directory' });

  for (const script of OUTER_LOOP_SCRIPTS) {
    const { subdir } = script;
    if (subdir !== undefined && !ensured.has(subdir)) {
      ensured.add(subdir);
      plan.add({
        path: join(repoRoot, scriptsDir, subdir),
        policy: 'ensure-dir',
        label: `outer-loop scripts directory ${subdir}`,
      });
    }

    const relative = outerLoopRelativePath(script);
    plan.add({
      path: join(repoRoot, scriptsDir, ...relative.split('/')),
      policy,
      content: shippedScript(relative),
      label: `outer-loop script ${relative}`,
      mode: script.mode,
    });
    written.push({ ...script, invocation: scriptInvocation(scriptsDir, relative) });
  }

  return { scriptsDir, written };
}

/**
 * Enqueue the outer-loop scripts for the configured `scriptsDir`: `ensure-dir` on the directory and
 * on every subdirectory a row asks for, then one `create-if-absent` write per row, its content read
 * from the matching template and copied through unchanged.
 *
 * This artifact has two re-run contracts. `create-if-absent` is `init`'s, and it means what it says:
 * an adopter who edited a generated script keeps that edit byte-for-byte on the next `init`, and
 * `--force` overwrites only after the write engine has taken a `.bak` of what was there.
 * `replace-if-changed` is `init --upgrade`'s, and {@link planOuterLoopScriptUpgrade} enqueues it.
 *
 * Nothing here touches the filesystem: the generator plans, and `init` applies the plan once.
 */
export function writeOuterLoopScripts(options: OuterLoopScriptsOptions): OuterLoopScriptsResult {
  const { scriptsDir, written } = enqueueOuterLoopScripts(options, 'create-if-absent');

  const notes =
    written.length === 0
      ? []
      : [
          `${written.length} outer-loop ${written.length === 1 ? 'script was' : 'scripts were'} written into ${scriptsDir}/: they are copied verbatim rather than generated, because each one reads devscene.config.json at run time instead of carrying values frozen in when init ran — so a re-run leaves an edited copy exactly as it is, and --force regenerates it after copying the current file to <name>.bak`,
        ];

  return { scriptsDir, written, notes };
}

/**
 * Enqueue the same directories and rows as {@link writeOuterLoopScripts} under `replace-if-changed`,
 * which brings each row to its shipped bytes and mode. It carries no notes: the plain-`init` note
 * says an edited copy is kept, which this plan does not do.
 */
export function planOuterLoopScriptUpgrade(options: OuterLoopScriptsOptions): OuterLoopScriptsResult {
  return { ...enqueueOuterLoopScripts(options, 'replace-if-changed'), notes: [] };
}

/** `ENOTDIR` counts as absent: a regular file where a row's directory belongs leaves the row missing. */
const SCRIPT_ABSENT_CODES: readonly string[] = ['ENOENT', 'ENOTDIR'];

/**
 * Which rows differ from what this CLI ships. Bytes are compared as buffers, so an invalid UTF-8
 * sequence cannot decode into a match. Reads only.
 */
export function outerLoopScriptDrift(repoRoot: string, config: HarnessConfig): OuterLoopScriptDrift {
  const missing: string[] = [];
  const changed: string[] = [];

  for (const script of OUTER_LOOP_SCRIPTS) {
    const relative = outerLoopRelativePath(script);
    const path = outerLoopScriptPath(repoRoot, config, relative);
    const stats = lstatOrUndefined(path, SCRIPT_ABSENT_CODES);
    if (stats === undefined) {
      missing.push(relative);
      continue;
    }
    const current =
      stats.isFile() &&
      (Number(stats.mode) & OWNER_EXECUTE_BIT) === (script.mode & OWNER_EXECUTE_BIT) &&
      readFileSync(path).equals(Buffer.from(shippedScript(relative), 'utf8'));
    if (!current) changed.push(relative);
  }

  return { missing, changed };
}
