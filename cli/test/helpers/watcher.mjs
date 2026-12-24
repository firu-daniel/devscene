/**
 * The driver the watcher suites share: the `autonomous-watcher.sh` that `init` writes, run one pass
 * at a time against a fixture repository, with the agent CLI and the notifier replaced by recorders.
 *
 * **The rule this module exists to enforce: a pass is observed only after the session it launched
 * has exited and been classified.** `tick` sources the written watcher and calls `tick; wait` in one
 * shell — the watcher header's own REPRO form — because the session is a background subshell of the
 * pass, and only the shell that spawned it can `wait` for it. A case reading the registry or the
 * clarification channel before that `wait` returns reads a half-finished exit.
 *
 * `node --test test` loads this file as a test file of its own, so nothing here runs at import time.
 *
 * ## Eleven non-obvious choices
 *
 * 1. **The stub sleeps before its body runs.** Not for the registry: its writes are serialized, so
 *    the pass's post-spawn `pid` write and the session's exit classification both survive whichever
 *    lands first. The sleep keeps a session launched in a pass `running` for the rest of that pass:
 *    `tick` goes on to `resume_paused_runs`, the inbox pass and `lane_release_if_idle`, which all
 *    read the record's status, and a stub that exited at once would be classified under them.
 * 2. **The notifier is replaced, not stubbed through an environment variable.** The recorder is the
 *    file the watcher executes, so no desktop banner or push can leave the machine whatever a host's
 *    push settings hold.
 * 3. **The cleanup pass is pushed out of reach** (`CLEANUP_INTERVAL_SECS`), because it runs on a
 *    process's first pass and acts on worktrees and branches, none of which these suites assert.
 * 4. **`tick` is bounded at {@link TICK_TIMEOUT_MS}**, through `runBash`'s process-group bound
 *    (`fixture.mjs`, choice 6), and by the test's own `t.signal`. A pass plus its `wait` for a stub
 *    that sleeps under a second is far below it. A case whose single pass launches more than one
 *    session, or whose sessions run the real analytics hook (choice 6), may pass a larger bound through
 *    `tick`'s `timeoutMs`. That bound and any `timeoutMs` a
 *    case passes are scaled by `HARNESS_TEST_TIME_SCALE` (`./timing.mjs`) — `tick` does not scale a
 *    passed `timeoutMs`, so its caller does — and at that variable's cap both stay below the suite's
 *    `--test-timeout` (`cli/package.json` → `scripts.test`, 1 800 000 ms) so a hung pass fails naming
 *    its command, and its session and `sleep`s are killed with it.
 * 5. **`tick` overrides the sourced sandbox probe** (`hr_sandbox_prereq_probe_var`) with
 *    {@link DEFAULT_SANDBOX_PROBE}, which reports nothing missing, so a pass launches on any host — a
 *    Linux host without `bubblewrap` or `socat` included. The override is test-only: the watcher
 *    carries no environment switch for it, because such a switch would be a bypass of the preflight.
 *    A suite that runs its own `tick` script instead of this `tick`
 *    (`cli/test/watcher-stall-reset-payloads.test.mjs` → `localStall`) defines the same override from
 *    {@link DEFAULT_SANDBOX_PROBE}.
 *    It overrides the keep-awake probe (`hr_keep_awake_probe_var`) the same way, with
 *    {@link DEFAULT_KEEP_AWAKE_PROBE}: an unsupported host is the silent `off` arm, so no suite built
 *    here starts a real `caffeinate` or `systemd-inhibit` or gains a `keep-awake:` log line. A suite
 *    running its own pass script defines the same override from {@link DEFAULT_KEEP_AWAKE_PROBE}, as
 *    `localStall` above does.
 *    It overrides the placeholder-host probe (`hr_placeholder_host_probe_var`) with
 *    {@link DEFAULT_PLACEHOLDER_HOST_PROBE}, unless a case passes `placeholderHost: true`, because a
 *    Linux CI host would otherwise take the bubblewrap arms of `spawn_engine` and the cap; a suite
 *    running its own pass script defines it from {@link DEFAULT_PLACEHOLDER_HOST_PROBE} too.
 * 6. **The run-analytics hook is off unless a case opts in** (`runAnalytics`). Its two commits add
 *    seconds to every launch pass, enough to push a pass past its bound under a loaded host, and only
 *    `cli/test/watcher-run-analytics.test.mjs` asserts them. Off, the installed `run-analytics.sh` is
 *    replaced by an executable `exit 0` that writes no file: `record_run_analytics` then commits
 *    nothing and logs nothing, where a non-executable or missing script would add a watcher-log line
 *    a suite asserting that log could trip on.
 * 7. **The hung session ({@link HUNG_BODY}) ends on the test's release, never on a timer.** Inside
 *    the sandbox `pgrep -P` cannot list processes, so the watchdog's kill reaches only the launch
 *    subshell, and `tee` and the formatter hold the test's pipes until the stub exits. A case
 *    releases it (creates `<REC>/`{@link HUNG_RELEASE}) only after the watchdog has acted: a stub
 *    freed before the kill exits 0 under a live subshell and the run reads `completed`. The wait's
 *    bound arm leaves `<REC>/`{@link HUNG_RELEASE_MISSED}, which {@link assertHungReleased} turns
 *    into a failure naming the release that never came.
 * 8. **The fixture's `sandbox.passEnv` lists {@link RECORDER_PASS_ENV}.** A local launch removes
 *    every exported name outside `autonomous-watcher.sh` → `SESSION_ENV_BASE` and that key, so a
 *    stub reading `$CLAR`, `$REC`, `$REGISTRY` or `$PLANT` would otherwise see nothing.
 * 9. **A stub `uv` leads every pass's `PATH`.** `init` writes the flow host into every fixture, so
 *    a bootstrap the watcher's cut runs reaches `setup-worktree.sh` step 6. The stub exits 0 there,
 *    which keeps that step off the network and out of the shared `uv` cache
 *    (`.claude/context/cli.md` → `## What "done" means here`), and inside the gate sandbox it keeps
 *    a real `uv sync` from exiting 2 and losing the copy. A first argument of `run` is a shipped
 *    launcher's hand-off, which builds nothing, so the stub `exec`s the real `uv` resolved on
 *    the host's `PATH` when the fixture was built — or exits 0 too where the host has none, and the
 *    suites gated on `walkerUnavailable()` skip. The main checkout's environment is a symbolic link
 *    for either value of `driver`, because two suites `unlink` it. Without `driver` it is
 *    `linkWalkerEnv`'s, to this checkout's environment, so a walker run from it has an environment to
 *    hand off to. With `driver: true` it points at a planted environment under the recorder
 *    directory: the stub answers a `run` naming `devscene-run-driver` with the stand-in (choice 11)
 *    and gives any other `run` this checkout's environment through `UV_PROJECT_ENVIRONMENT`. The
 *    planted `bin/` links this checkout's other `devscene-*` commands, because
 *    `hr_flow_host_missing` refuses a command absent there before `uv` is called.
 *    `watcherEnv` composes `PATH` after the caller's `env`, so a suite passing its own `PATH` keeps
 *    the stub ahead of it. A suite that stands its own `uv` in passes `pathPrefix`, which leads
 *    even this stub.
 * 10. **`CLAUDE_CONFIG_DIR` is empty unless a case passes its own**, so `hr_plugin_runtime_root_var`
 *    reads the plugin records under the fixture's `HOME`, where an inherited value would resolve the
 *    host's own plugin and start a real driver. Without `driver` that `HOME` holds none, and their
 *    absence is what keeps a launch on the stubbed engine session. With `driver: true` it holds an
 *    `installed_plugins.json` row naming a planted plugin directory with every file
 *    `autonomous-watcher.sh` → `planning_driver_ready` reads, so a launch takes the stand-in. A docs
 *    launch also needs `phases.docs` on, which its suite sets.
 * 11. **The stand-in driver runs one session per launch, and its answer follows from what that
 *    session left.** It launches the agent CLI once, with the flags in `session_exec`'s order, so a
 *    stub body, an argument assertion and the stream events work as under an engine session; the
 *    prompt is {@link STAND_IN_PROMPT}, never the watcher's. A non-zero session is exit 2 with an
 *    empty stdout. After a zero one: `stopped: pause` over a `PAUSE_ACK`, else `stopped: park` over
 *    an unanswered top-level question, else `consumed:` and `next: done`. It writes no ledger,
 *    because suites assert what the watcher does when there is none.
 */

import assert from 'node:assert/strict';
import { accessSync, constants as fsConstants, existsSync, readFileSync } from 'node:fs';
import { chmod, copyFile, mkdir, readdir, readlink, symlink, unlink, writeFile } from 'node:fs/promises';
import { delimiter, dirname, join } from 'node:path';

import { flowHostEnvDir } from '../../dist/flowHost/layout.js';
import { ENV_MARKER_FILE } from '../../dist/flowHost/provision.js';
import { createFixture, INIT_SCRIPTS_DIR, runBash, runCli, WORKSPACE_ROOT } from './fixture.mjs';
import { scaleBound } from './timing.mjs';
import { linkWalkerEnv } from './walker.mjs';

const STATE_DIR = 'devscene';
const WATCHER_PATH = `${INIT_SCRIPTS_DIR}/autonomous-watcher.sh`;
const NOTIFY_PATH = `${INIT_SCRIPTS_DIR}/autonomous-notify.sh`;
const RUN_ANALYTICS_PATH = `${INIT_SCRIPTS_DIR}/run-analytics.sh`;
const REGISTRY_PATH = `${STATE_DIR}/autonomous_logs/registry.json`;
const WATCHER_LOG_PATH = `${STATE_DIR}/autonomous_logs/watcher.log`;

/** The recorders' own directory inside the fixture — never on the machine's `PATH`. */
const RECORDER_DIR = 'watcher-test';
const PROMPT_DELIMITER = '----- end of prompt -----';

/** The console script the watcher's driver launch names. */
const DRIVER_COMMAND = 'devscene-run-driver';

/** The prompt of the one session the stand-in driver runs (choice 11). */
const STAND_IN_PROMPT = 'stand-in driver session';

/** Every file `planning_driver_ready` reads under the plugin's root, over the three engines. */
const DRIVER_PLUGIN_FILES = [
  '.claude-plugin/plugin.json',
  'instructions/task_plan_writing_instructions_core.md',
  'instructions/plan_orchestration_instructions_core.md',
  'instructions/prompt_injection_screen.md',
  'instructions/user_review_fix_plan_writing_instructions_core.md',
  'instructions/user_review_fixes_instructions_core.md',
  'instructions/docs_orchestration_instructions_autonomous.md',
  'commands/branch-start-user-review-fix-autonomous.md',
];

/** One watcher pass's bound, scaled (choice 4 in the module header). */
export const TICK_TIMEOUT_MS = scaleBound(60_000);

/** The body `tick` gives the sourced probe unless a case passes its own (choice 5). */
export const DEFAULT_SANDBOX_PROBE = 'HR_SANDBOX_HOST=macos; HR_SANDBOX_MISSING=; HR_SANDBOX_REFUSAL=; return 0';

/** The keep-awake probe body `tick` defines unless a case passes its own (choice 5). */
export const DEFAULT_KEEP_AWAKE_PROBE = 'HR_KEEP_AWAKE_HOST=unsupported; HR_KEEP_AWAKE_TOOL=; return 0';

/** The placeholder-host probe body `tick` defines unless a case passes `placeholderHost: true` (choice 5). */
export const DEFAULT_PLACEHOLDER_HOST_PROBE = 'HR_PLACEHOLDER_HOST=0; return 0';

const PLACEHOLDER_HOST_ON_PROBE = 'HR_PLACEHOLDER_HOST=1; return 0';

/**
 * The variables the suites hand a session's stub through the watcher's environment, written to the
 * fixture's `sandbox.passEnv` (choice 8). A suite that sets its own `passEnv` replaces this list.
 */
export const RECORDER_PASS_ENV = Object.freeze(['CLAR', 'REC', 'REGISTRY', 'PLANT']);

/** The control file under the case's `REC` directory whose creation releases the hung session (choice 7). */
export const HUNG_RELEASE = 'release';

/** The marker the hung session leaves under `REC` when its bound passed with no release (choice 7). */
export const HUNG_RELEASE_MISSED = 'release-missed';

/**
 * How long, in seconds, the hung session waits silently for {@link HUNG_RELEASE}. A ceiling, so it
 * is scaled (`./timing.mjs`). At any scale of 2/3 or more (the default is 2) it is no shorter than
 * the fixed `sleep 60` it replaces, which had been raised to 60 s because under load a shorter one
 * ended before the watchdog's second check. It stays below
 * the stalled-pass timeout at every scale: hung wait `scaleBound(60_000)` ms + this bound
 * `scaleBound(90)` s = 150 × scale s, under `scaleBound(180_000)` ms = 180 × scale s
 * (`watcher-stall-reset-payloads.test.mjs` → `RUN_TIMEOUT_MS`; `watcher-placeholder-host.test.mjs`
 * → `STALL_TIMEOUT_MS`).
 */
export const HUNG_RELEASE_BOUND_SECS = scaleBound(90);

/**
 * The hung session's stub body. First launch: mark `hung`, print until `<REC>/go`, mark `silent`,
 * then wait silently — nothing on stdout or stderr, so the watchdog keeps reading it as silent —
 * for `<REC>/release`, leaving `<REC>/release-missed` if `boundSecs` pass first. Relaunch: mark
 * `relaunched`, then copy the registry to `<REC>/resumed-registry.json`, the copy's stderr to
 * `<REC>/resumed-cp.err`. Bash 3.2 forms only.
 *
 * @param {number} boundSecs whole seconds, measured on bash's own `SECONDS`.
 * @returns {string}
 */
export function hungBody(boundSecs) {
  return [
    'if [ ! -e "$REC/hung" ]; then',
    '  : > "$REC/hung"',
    '  until [ -e "$REC/go" ]; do echo "{}"; sleep 0.2; done',
    '  : > "$REC/silent"',
    `  end=$((SECONDS + ${boundSecs}))`,
    `  until [ -e "$REC/${HUNG_RELEASE}" ]; do`,
    '    if [ "$SECONDS" -ge "$end" ]; then',
    `      : > "$REC/${HUNG_RELEASE_MISSED}"`,
    '      break',
    '    fi',
    '    sleep 0.2',
    '  done',
    'else',
    '  : > "$REC/relaunched"',
    '  cp "$REGISTRY" "$REC/resumed-registry.json" 2>"$REC/resumed-cp.err" || :',
    'fi',
  ].join('\n');
}

/** {@link hungBody} at {@link HUNG_RELEASE_BOUND_SECS}. */
export const HUNG_BODY = hungBody(HUNG_RELEASE_BOUND_SECS);

/**
 * The job-mode release trigger: whether `notifications` (the `notifications()` shape) holds a
 * `failed` or `resumed` entry for `branch` whose detail names `stall-watchdog`. That notification
 * is the watchdog's last act on either arm of `autonomous-watcher.sh` → `check_stalled_runs`: the
 * give-up arm sends `notify failed "$b" "$log_path" "(stall-watchdog: $why)"` after
 * `registry_set "$b" status failed pid ""`, and the resume arm sends
 * `notify resumed … "(stall-watchdog restart #…)"` after `spawn_engine`. `notify` calls the
 * recorder in job mode too.
 *
 * @param {{ event: string, branch: string, detail: string }[]} notifications
 * @param {string} branch
 * @returns {boolean}
 */
export function stallVerdictNotified(notifications, branch) {
  return notifications.some(
    (entry) =>
      entry.branch === branch &&
      (entry.event === 'failed' || entry.event === 'resumed') &&
      entry.detail.includes('stall-watchdog'),
  );
}

/**
 * Fail when the hung session's bound passed with no release (choice 7).
 *
 * @param {string} rec the case's `REC` directory.
 */
export function assertHungReleased(rec) {
  const missed = join(rec, HUNG_RELEASE_MISSED);
  assert.ok(
    !existsSync(missed),
    `the hung session was never released: no ${join(rec, HUNG_RELEASE)} within ${HUNG_RELEASE_BOUND_SECS} s of \`silent\` — the case's release trigger did not fire`,
  );
}

/** The task engine's ledger ids, in ledger order: the set `hr_ledger_phases` must find all closed. */
const TASK_LEDGER_IDS = ['P1', 'P2', 'P3', 'A', 'A1.5g', 'A1.5f', 'A2g', 'A2f', 'Bg', 'Bm', 'C', 'C2g', 'C2m', 'C2f', 'E', 'G', 'Dd', 'Ds', 'Do', 'Dc', 'D'];

/**
 * A stub body (Bash 3.2) writing a finished task ledger — every id `[x]` — at
 * `<stateDir>/flow_progress/<branch>_progress.md`, relative to the session's working directory, which
 * is the run's working copy. `autonomous-watcher.sh` → `classify_run_exit` reads it: a resumed,
 * stall-restarted or previously parked session's zero exit is `completed` only over a finished
 * ledger, and `paused` / `unfinished` without one. The line shape is
 * `watcher-ledger-classification.test.mjs` → `ledger`'s.
 *
 * @param {string} branch
 * @param {string} [stateDir]
 * @returns {string}
 */
export function finishedLedgerBody(branch, stateDir = STATE_DIR) {
  const lines = [`# Flow progress — ${branch}   (engine: task)`, '', '## Run mode', '- skipped: none', ''];
  for (const id of TASK_LEDGER_IDS) lines.push(`- [x] ${`${id}.`.padEnd(8)} label for ${id}`);
  const dir = `${stateDir}/flow_progress`;
  return [
    `mkdir -p ${shellQuote(dir)}`,
    `printf '%s\\n' ${lines.map(shellQuote).join(' ')} > ${shellQuote(`${dir}/${branch}_progress.md`)}`,
  ].join('\n');
}

/** The seed `init`'s own tests use: a repository whose stack detection resolves every command. */
function nodeProjectFiles() {
  return {
    'package.json': {
      name: 'fixture-project',
      private: true,
      version: '0.0.0',
      scripts: { typecheck: 'echo typecheck', test: 'echo test', build: 'echo build', dev: 'echo dev' },
    },
    'README.md': '# fixture project\n',
  };
}

/** The first executable `name` on this process's `PATH`, or `null`. */
function resolveOnPath(name) {
  for (const entry of (process.env.PATH ?? '').split(delimiter)) {
    if (entry === '') continue;
    try {
      accessSync(join(entry, name), fsConstants.X_OK);
      return join(entry, name);
    } catch {
      // Not here; keep looking.
    }
  }
  return null;
}

function onPath(name) {
  return resolveOnPath(name) !== null;
}

/** A shell single-quoted literal, so a fixture path is one word whatever it contains. */
function shellQuote(value) {
  return `'${value.replaceAll("'", `'\\''`)}'`;
}

function readText(path) {
  return existsSync(path) ? readFileSync(path, 'utf8') : '';
}

async function sortedNames(path, exclude) {
  if (!existsSync(path)) return [];
  return (await readdir(path)).filter((name) => name !== exclude).sort();
}

/**
 * The stand-in driver (choice 11). Each call claims the next `<launchesDir>/<n>/` and leaves its
 * argument vector in `argv` and the clarification channel's top level in `top-level`, as
 * NUL-terminated words; `top-level` appears last, by rename, so {@link readLaunches} never sees half
 * a record. Bash 3.2 forms only.
 */
function standInDriverSource(launchesDir) {
  return [
    '#!/usr/bin/env bash',
    `calls=${shellQuote(launchesDir)}`,
    'n=1',
    'until mkdir "$calls/$n" 2>/dev/null; do',
    '  [ -d "$calls/$n" ] || { echo "stand-in driver: cannot record under $calls" >&2; exit 99; }',
    '  n=$((n + 1))',
    'done',
    `printf '%s\\0' "$@" > "$calls/$n/argv"`,
    'while [ "$#" -gt 0 ]; do',
    '  case "$1" in',
    '    --) shift; break ;;',
    '    --branch) branch="$2" ;;',
    '    --worktree) worktree="$2" ;;',
    '    --log) log="$2" ;;',
    '    --formatter) formatter="$2" ;;',
    '  esac',
    '  shift',
    'done',
    `state="$worktree/${STATE_DIR}"`,
    'clar="$state/clarifications/$branch"',
    'for entry in "$clar"/*; do',
    '  [ -e "$entry" ] || continue',
    `  [ "\${entry##*/}" = answered ] || printf '%s\\0' "\${entry##*/}"`,
    'done > "$calls/$n/top-level.tmp"',
    'mv "$calls/$n/top-level.tmp" "$calls/$n/top-level"',
    'agent_cli="$1"',
    'shift',
    'lead=()',
    'while [ "$#" -gt 0 ] && [ "$1" != --add-dir ]; do lead+=("$1"); shift; done',
    `"$agent_cli" -p ${shellQuote(STAND_IN_PROMPT)} "\${lead[@]}" --output-format stream-json --verbose "$@" |`,
    '  tee -a "${log%.log}.stream.jsonl" |',
    '  "$formatter" >> "$log"',
    '[ "${PIPESTATUS[0]}" -eq 0 ] || exit 2',
    'if [ -e "$state/PAUSE_ACK" ]; then echo "stopped: pause"; exit 3; fi',
    'for question in "$clar"/question_*.md; do',
    '  [ -e "$question" ] || continue',
    '  index="${question##*/question_}"',
    '  index="${index%.md}"',
    '  case "$index" in "" | *[!0-9]*) continue ;; esac',
    '  [ -e "$clar/answer_$index.md" ] || { echo "stopped: park"; exit 3; }',
    'done',
    `printf 'consumed:\\nnext: done\\n'`,
    '',
  ].join('\n');
}

/** The calls {@link standInDriverSource} recorded, in order. */
function readLaunches(launchesDir) {
  const words = (path) => readFileSync(path, 'utf8').split('\0').slice(0, -1);
  const calls = [];
  for (let n = 1; existsSync(join(launchesDir, String(n), 'top-level')); n += 1) {
    const argv = words(join(launchesDir, String(n), 'argv'));
    const topLevel = words(join(launchesDir, String(n), 'top-level')).sort();
    calls.push({ engine: argv[argv.indexOf('--engine') + 1], argv, topLevel });
  }
  return calls;
}

/**
 * Plant what `planning_driver_ready` asks for (choices 9 to 11), in place of the link
 * `linkWalkerEnv` made, and return the stub `uv`'s lines for a `run`.
 */
async function plantDriver({ dir, config, recorderDir, launchesDir, realUv }) {
  const link = join(dir, flowHostEnvDir(config));
  const checkoutEnv = await readlink(link);
  const environment = join(recorderDir, 'driver-env');
  const bin = join(environment, 'bin');
  const driverPath = join(bin, DRIVER_COMMAND);
  await mkdir(launchesDir, { recursive: true });
  await mkdir(bin, { recursive: true });
  await writeFile(join(environment, ENV_MARKER_FILE), 'home = /nonexistent\n', 'utf8');
  await writeFile(driverPath, standInDriverSource(launchesDir), 'utf8');
  await chmod(driverPath, 0o755);
  for (const name of await sortedNames(join(checkoutEnv, 'bin'), DRIVER_COMMAND)) {
    if (name.startsWith('devscene-')) await symlink(join(checkoutEnv, 'bin', name), join(bin, name));
  }
  await unlink(link);
  await symlink(environment, link);

  const plugin = join(recorderDir, 'plugin');
  for (const file of DRIVER_PLUGIN_FILES) {
    await mkdir(dirname(join(plugin, file)), { recursive: true });
    await copyFile(join(WORKSPACE_ROOT, 'plugin', file), join(plugin, file));
  }
  const records = join(dir, 'home', '.claude', 'plugins');
  await mkdir(records, { recursive: true });
  await writeFile(
    join(records, 'installed_plugins.json'),
    JSON.stringify({ version: 2, plugins: { 'devscene@devscene': [{ scope: 'user', installPath: plugin }] } }),
    'utf8',
  );

  return [
    'if [ "${1-}" = run ]; then',
    '  at=0',
    '  for word in "$@"; do',
    '    at=$((at + 1))',
    `    if [ "$word" = ${DRIVER_COMMAND} ]; then shift "$at"; exec ${shellQuote(driverPath)} "$@"; fi`,
    '  done',
    ...(realUv === null ? [] : [`  UV_PROJECT_ENVIRONMENT=${shellQuote(checkoutEnv)} exec ${shellQuote(realUv)} "$@"`]),
    'fi',
  ];
}

/**
 * Build a fixture `init` has wired, with the agent and the notifier recorded, or skip the test and
 * return `null` when `bash` or `jq` does not resolve — the watcher refuses to start without either.
 *
 * @param {import('node:test').TestContext} t
 * @param {{ branch?: string, runAnalytics?: boolean, pathPrefix?: string, driver?: boolean }} [options]
 *   `pathPrefix`, a directory placed first on every pass's `PATH` (choice 9); `driver`, whether a
 *   launch finds a run driver that starts, the stand-in (choices 9 to 11).
 */
export async function createWatcherFixture(
  t,
  { branch = 'feat_x', runAnalytics = false, pathPrefix = '', driver = false } = {},
) {
  for (const tool of ['bash', 'jq']) {
    if (!onPath(tool)) {
      t.skip(`${tool} does not resolve on this process's PATH, so ${WATCHER_PATH} cannot be driven here`);
      return null;
    }
  }

  const { dir, cleanup } = await createFixture({ files: nodeProjectFiles() });
  t.after(cleanup);

  const init = await runCli(dir, ['init']);
  assert.equal(init.status, 0, `init exited ${init.status}\n${init.stdout}\n${init.stderr}`);

  // Choice 8: a local session keeps only the allow-list, so the recorders' own variables are listed.
  const configPath = join(dir, 'devscene.config.json');
  const config = JSON.parse(readFileSync(configPath, 'utf8'));
  config.sandbox = { ...(config.sandbox ?? {}), passEnv: [...RECORDER_PASS_ENV] };
  await writeFile(configPath, `${JSON.stringify(config, null, 2)}\n`, 'utf8');

  if (!runAnalytics) {
    const analyticsPath = join(dir, RUN_ANALYTICS_PATH);
    await writeFile(analyticsPath, '#!/usr/bin/env bash\nexit 0\n', 'utf8');
    await chmod(analyticsPath, 0o755);
  }

  const clarDir = join(dir, STATE_DIR, 'clarifications', branch);
  const recorderDir = join(dir, RECORDER_DIR);
  const stubPath = join(recorderDir, 'agent-stub.sh');
  const stubBodyPath = join(recorderDir, 'agent-stub-body.sh');
  const promptsPath = join(recorderDir, 'prompts.txt');
  const notificationsPath = join(recorderDir, 'notifications.txt');
  const launchesDir = join(recorderDir, 'launches');
  const logPath = join(dir, STATE_DIR, 'autonomous_logs', `${branch}.log`);

  await mkdir(recorderDir, { recursive: true });
  // `$2` is the argument after `-p`: the watcher's launch line is `"$AGENT_CLI" -p "$launch_prompt" …`.
  await writeFile(
    stubPath,
    [
      '#!/usr/bin/env bash',
      `printf '%s\\n%s\\n' "$2" ${shellQuote(PROMPT_DELIMITER)} >> ${shellQuote(promptsPath)}`,
      'sleep 0.3',
      `. ${shellQuote(stubBodyPath)}`,
      'exit 0',
      '',
    ].join('\n'),
    'utf8',
  );
  await chmod(stubPath, 0o755);
  await writeFile(stubBodyPath, ':\n', 'utf8');

  // Choice 9.
  linkWalkerEnv(dir);
  const uvBin = join(recorderDir, 'bin');
  await mkdir(uvBin, { recursive: true });
  const realUv = resolveOnPath('uv');
  let uvRun = realUv === null ? [] : [`if [ "\${1-}" = run ]; then exec ${shellQuote(realUv)} "$@"; fi`];
  if (driver) uvRun = await plantDriver({ dir, config, recorderDir, launchesDir, realUv });
  await writeFile(join(uvBin, 'uv'), ['#!/usr/bin/env bash', ...uvRun, 'exit 0', ''].join('\n'), 'utf8');
  await chmod(join(uvBin, 'uv'), 0o755);

  const notifyPath = join(dir, NOTIFY_PATH);
  await writeFile(
    notifyPath,
    `#!/usr/bin/env bash\nprintf '%s\\t%s\\t%s\\n' "$1" "$2" "\${4-}" >> ${shellQuote(notificationsPath)}\n`,
    'utf8',
  );
  await chmod(notifyPath, 0o755);

  const ensureClarDir = () => mkdir(clarDir, { recursive: true });
  const watcherPath = join(dir, WATCHER_PATH);
  /** The environment a pass runs under: recorders in, the usage gate, stall check and cleanup out. */
  const watcherEnv = (env = {}) => ({
    DEVSCENE_AGENT_CLI: stubPath,
    CLAR: clarDir,
    AUTO_TAIL_TERMINAL: '0',
    USAGE_CHECK_ENABLED: '0',
    STALL_CHECK_ENABLED: '0',
    USAGE_LANE_STATE_ENABLED: '0',
    USAGE_LANE_LOCK_ENABLED: '0',
    CLEANUP_INTERVAL_SECS: '999999999999',
    HOME: join(dir, 'home'),
    XDG_CONFIG_HOME: join(dir, 'home', '.config'),
    XDG_STATE_HOME: join(dir, 'home', '.local', 'state'),
    // Choice 10.
    CLAUDE_CONFIG_DIR: '',
    ...env,
    PATH: `${pathPrefix === '' ? '' : `${pathPrefix}${delimiter}`}${uvBin}${delimiter}${env.PATH ?? process.env.PATH ?? ''}`,
  });

  return {
    dir,
    branch,
    clarDir,
    watcherPath,
    watcherEnv,
    async writeQuestion(n, body) {
      await ensureClarDir();
      await writeFile(join(clarDir, `question_${n}.md`), body, 'utf8');
    },
    async writeAnswer(n, body) {
      await ensureClarDir();
      await writeFile(join(clarDir, `answer_${n}.md`), body, 'utf8');
    },
    topLevel: () => sortedNames(clarDir, 'answered'),
    archived: () => sortedNames(join(clarDir, 'answered')),
    /** The body the stub runs in the run's working copy, with `CLAR` set to `clarDir`, before exit 0. */
    setStub: (shellBody) => writeFile(stubBodyPath, `${shellBody}\n`, 'utf8'),
    /**
     * Writes the one registry record. It defaults to `copy_kind: 'clone'` because the watcher
     * skips a parked or paused record with no `copy_kind` instead of resuming it; the fixture's
     * copy is the main checkout itself, which the run-copy check accepts. A `fields` key overrides
     * the default, and `copy_kind: undefined` drops it from the written record.
     */
    async seedRecord(fields = {}) {
      const record = { status: 'parked', worktree: dir, log_path: logPath, engine: 'task', copy_kind: 'clone', ...fields };
      await writeFile(join(dir, REGISTRY_PATH), `${JSON.stringify({ runs: { [branch]: record } }, null, 2)}\n`, 'utf8');
    },
    record: () => JSON.parse(readFileSync(join(dir, REGISTRY_PATH), 'utf8')).runs[branch],
    /**
     * One pass; `sandboxProbe` and `keepAwakeProbe` are shell function bodies replacing
     * {@link DEFAULT_SANDBOX_PROBE} and {@link DEFAULT_KEEP_AWAKE_PROBE}; `placeholderHost: true`
     * replaces {@link DEFAULT_PLACEHOLDER_HOST_PROBE} with one reporting a bubblewrap host;
     * `timeoutMs` replaces {@link TICK_TIMEOUT_MS} for a pass that launches more than one session
     * (choice 4).
     */
    async tick(
      env = {},
      {
        sandboxProbe = DEFAULT_SANDBOX_PROBE,
        keepAwakeProbe = DEFAULT_KEEP_AWAKE_PROBE,
        placeholderHost = false,
        timeoutMs = TICK_TIMEOUT_MS,
      } = {},
    ) {
      const placeholderProbe = placeholderHost === true ? PLACEHOLDER_HOST_ON_PROBE : DEFAULT_PLACEHOLDER_HOST_PROBE;
      const script = `. "$1" status >/dev/null\nhr_sandbox_prereq_probe_var() {\n${sandboxProbe}\n}\nhr_keep_awake_probe_var() {\n${keepAwakeProbe}\n}\nhr_placeholder_host_probe_var() {\n${placeholderProbe}\n}\ntick; wait`;
      const result = await runBash(
        dir,
        ['-c', script, '_', watcherPath],
        watcherEnv(env),
        { timeoutMs, signal: t.signal },
      );
      assert.equal(result.status, 0, `the watcher pass exited ${result.status}\n${result.stdout}\n${result.stderr}`);
      return result;
    },
    prompts: () =>
      readText(promptsPath)
        .split(`${PROMPT_DELIMITER}\n`)
        .slice(0, -1)
        .map((entry) => entry.replace(/\n$/, '')),
    /**
     * Each launch the stand-in driver took, in order (choice 11): its engine, its arguments, and the
     * clarification channel's top level when it was called, sorted and without `answered`. Empty
     * without `driver: true`.
     *
     * @returns {{ engine: string, argv: string[], topLevel: string[] }[]}
     */
    launches: () => readLaunches(launchesDir),
    notifications: () =>
      readText(notificationsPath)
        .split('\n')
        .filter((line) => line !== '')
        .map((line) => {
          const [event, lineBranch, detail = ''] = line.split('\t');
          return { event, branch: lineBranch, detail };
        }),
    watcherLog: () => readText(join(dir, WATCHER_LOG_PATH)),
  };
}
