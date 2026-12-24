/**
 * The watcher's half of the run driver's hand-off, end to end through the
 * `autonomous-watcher.sh` that `init` writes: `planning_driver_ready` and the driver → engine
 * sequence in `spawn_engine`'s launch subshell, locally and in job mode.
 *
 * **The rule this suite enforces: every launch and resume asks for the driver, whatever
 * `execution.scriptDrivenPlanning` holds, absent and not a boolean included; a launch whose driver
 * cannot start, on any engine, fresh, resumed or in a job, is refused: no driver call, no engine
 * session, the record `failed` with the cause and its remedy in `launch_refused`, in one `failed`
 * notification and in one `not launching` line, and never retried by a job; a task run with nothing
 * left to do is `completed` with neither driver nor session, whether or not the driver could start;
 * a new task launch over a ledger with no open entry, and any task launch over a user-review ledger,
 * is `failed` with neither, naming a new branch name as the remedy, with `launch_refused` empty; when ready, a task launch is one `uv run … devscene-run-driver --engine task`
 * call, then — only on the driver's hand-off to a ledger entry — one engine session, in local and
 * job mode alike, and no session carries the retired `PLANNING IS SCRIPT-DRIVEN ON THIS LAUNCH`
 * clause; a launch with `phases.qa` `true`, local or job, passes the driver `--remote-skipped qa`;
 * a hand-off is exactly a `consumed:` line then a
 * `next:` line, and `next: done` launches no engine session; the hand-off archives exactly the
 * answered pairs the driver's `consumed:` line names; a clean stop archives exactly the pairs its
 * optional second `consumed:` line names, and nothing when that line is absent or unreadable; a
 * `stopped: park` leaves at the top level, for a later drive, the pairs an optional `held:`
 * line names, and a `held:` line after any other stop is unreadable; a
 * local `stopped: budget` pauses with one `paused` notification naming the remaining time, and a
 * local launch never hands the driver `HARNESS_JOB_DEADLINE_EPOCH`; in a job the same stop is
 * `paused` / `deadline` / `continue`, silent and never auto-resumed, unless a user pause outranks it; and
 * a launch whose planning, Phase A, implemented-branch review, branch review, skeptic review, Run
 * gates, docs-survey, branch-statistics, improvement-observations, clarification-digest and
 * run-complete entries (`A1.5g`, `A1.5f`, `A2g`, `A2f`, `Bg`, `Bm`, `C`, `C2g`, `C2m`, `C2f`, `G`,
 * `Dd`, `Ds`, `Do`, `Dc`, `D`)
 * are no longer pending calls the driver only while an answered pair the driver raised waits or the
 * configuration holds an end-of-run check, and with such a check a driver stop other than a park
 * over a finished ledger is `paused` / `unfinished`, never `completed`, for `task` and
 * `user_review` alike; that entry
 * list is the flow host's `PARITY_REVIEW_ENTRIES`, `ARCHITECTURE_REVIEW_ENTRIES`,
 * `BRANCH_REVIEW_ENTRIES`, `CODE_REVIEW_ENTRY`, `SKEPTIC_REVIEW_ENTRIES`, `RUN_GATES_ENTRY`,
 * `DOCS_ENTRY`, `STATISTICS_ENTRY`, `OBSERVATIONS_ENTRY`, `CLARIFICATION_DIGEST_ENTRY` then `RUN_COMPLETE_ENTRY`,
 * and the watcher's raised-by suffix is its
 * `RAISED_BY_SUFFIX`, byte for byte; and a `user_review` round takes the same sequence with
 * `--engine user_review` at every launch and resume, whatever its ledger holds, its engine session's
 * prompt carrying `THE RUN DRIVER STARTED THIS ROUND` and that where `RG` is open it runs Phase G from G.0,
 * after a hand-off at `next: RG` or `next: R5o` alike, which sends it to the command's step 7 at the
 * ledger's first open entry, the pause clause, no resume clause and, with `phases.qa` on, no ask for
 * the UI-test plan update the driver made; its `stopped: budget` pauses as a task's does, and the next job
 * calls the driver again; and
 * a round an engine session finished is `completed`, whatever end-of-run check is configured; and a
 * `docs` run with `phases.docs` `true` in the main checkout and in the run copy is one `--engine docs` driver call at every launch and
 * resume, whatever any ledger holds and never with `--remote-skipped`, and never an engine session:
 * `next: done` ends the launch and any other `next:` line is a failed drive that archives nothing;
 * and its zero exit is
 * `paused` / `unfinished` while its checklist has an open entry, and over a finished one when the driver
 * stopped on any kind but a park, with or without an end-of-run check configured, naming the closing
 * steps still owed unless it answered `stopped: unfinished`; any other finished checklist is
 * `completed`, one an engine session finished included, whatever check is configured; and
 * a driver that answered `stopped: unfinished` launches no
 * session, its log line — and, locally, its one `paused` notification — naming the driver and the run
 * log, a job relaunching it under the bounded auto-resume, and a resume calling the driver first.**
 *
 * The driver is a stub `uv` placed first on the watcher's `PATH` (`createWatcherFixture`'s
 * `pathPrefix`), beside an environment planted at `<scripts_dir>/python/.venv` in place of the
 * borrowed one: a `pyvenv.cfg` marker and an executable `bin/devscene-run-driver` that nothing
 * runs. The stub records its argv, four environment values and its environment's names to the calls log, writes the
 * engine's ledger when none exists — as the driver's setup row does on a fresh drive; none for `docs` — then plays the case's
 * scripted answer — an exit status, a stdout line and the files the driver would have left on
 * disk. No case runs Python: the driver's own walk, parks and stops are `devscene-flow-host`'s
 * `pytest` suites'.
 *
 * The runtime root is planted in the agent runner's records under a `CLAUDE_CONFIG_DIR` each case
 * creates under the system temp directory: an `installed_plugins.json` `user` row by default, and a
 * `directory`-sourced marketplace — the job's own install shape — for the job case. The stub agent
 * CLI is the engine session and records each argv. Every literal this suite asserts on is spelled
 * in this file.
 */

import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { copyFile, mkdir, mkdtemp, realpath, rm, unlink, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';

import { FLOW_HOST_DIRNAME, FLOW_HOST_PACKAGES, FLOW_HOST_SOURCE_DIRNAME } from '../dist/flowHost/layout.js';
import { INIT_SCRIPTS_DIR, WORKSPACE_ROOT, runBash, runGit } from './helpers/fixture.mjs';
import { scaleBound } from './helpers/timing.mjs';
import { DEFAULT_KEEP_AWAKE_PROBE, DEFAULT_PLACEHOLDER_HOST_PROBE, TICK_TIMEOUT_MS, createWatcherFixture } from './helpers/watcher.mjs';

const BRANCH = 'feat_x';
const STATE_DIR = 'devscene';
const CLAUSE = 'PLANNING IS SCRIPT-DRIVEN ON THIS LAUNCH';
const HEADLESS_QA_CLAUSE = /This run is a headless launch by the watcher, locally or in a GitHub Actions job/;
const ROUND_STARTED = 'THE RUN DRIVER STARTED THIS ROUND';
const ROUND_COMMAND = 'commands/branch-start-user-review-fix-autonomous.md';
const ROUND_SCREEN = 'instructions/prompt_injection_screen.md';
const ROUND_CORE = 'instructions/user_review_fix_plan_writing_instructions_core.md';
const ROUND_FIXES_CORE = 'instructions/user_review_fixes_instructions_core.md';
const ROUND_ORCHESTRATION_CORE = 'instructions/plan_orchestration_instructions_core.md';
const ROUND_FILES = [ROUND_SCREEN, ROUND_CORE, ROUND_FIXES_CORE, ROUND_ORCHESTRATION_CORE, ROUND_COMMAND];
const DOCS_CORE = 'instructions/docs_orchestration_instructions_autonomous.md';
const DOCS_FILES = [ROUND_SCREEN, DOCS_CORE];
const ROUND_HANDOFF_QA_SCOPE =
  "ledger's remote-skipped line, skip Phase QA's QA run (ledger entry R4) for this run, and do not start a dev server or a browser. ";
const PLUGIN_NAME = 'devscene';
const CORE = 'task_plan_writing_instructions_core.md';
const ORCHESTRATION_CORE = 'plan_orchestration_instructions_core.md';
const PLUGIN_KEY = 'devscene@devscene';
/** Every plugin file each engine's driver reads. */
const PLUGIN_FILES = {
  task: ['.claude-plugin/plugin.json', `instructions/${CORE}`, `instructions/${ORCHESTRATION_CORE}`],
  user_review: ['.claude-plugin/plugin.json', ...ROUND_FILES],
  docs: ['.claude-plugin/plugin.json', ...DOCS_FILES],
};
const DRIVER = 'devscene-run-driver';
const DRIVER_ENTRY = 'devscene_flow_host.commands.run_driver:main';
const LIB = 'cli/templates/scripts/lib/harness-run-lib.sh';
const PYPROJECT = 'devscene-flow-host/pyproject.toml';
const WATCHER = 'cli/templates/scripts/autonomous-watcher.sh';
const RUN_RECORDS = 'devscene-flow-host/src/devscene_flow_host/host/run_records.py';
const LEDGER_RECORDS = 'devscene-flow-host/src/devscene_flow_host/records/ledger.py';
const GRAPH = 'cli/templates/scripts/flows/task_plan_writing.graph.json';
const FORMATTER = 'autonomous-format-stream.sh';
const LEDGER = `${STATE_DIR}/flow_progress/${BRANCH}_progress.md`;
const TASK_PROMPT = `${STATE_DIR}/task_prompts/${BRANCH}_task_prompt.md`;
const REVIEW = `${STATE_DIR}/user_reviews/${BRANCH}_review.md`;
const CHECKLIST = `${STATE_DIR}/docs_catalog/${BRANCH}_docs.md`;
const CLAR = `${STATE_DIR}/clarifications/${BRANCH}`;
const RUN_LOG = `${STATE_DIR}/autonomous_logs/${BRANCH}.log`;
const WORK_INTERVALS = `${STATE_DIR}/autonomous_logs/${BRANCH}.work-intervals.jsonl`;
const UNDELIVERED_DETAIL = 'paused itself on API overload: three consecutive planning dispatches undelivered — ';
const ROUND_UNDELIVERED_DETAIL = 'paused itself on API overload: three consecutive round start, fix planning, fixes, UI-test plan update and Run gates dispatches undelivered — ';
const DOCS_UNDELIVERED_DETAIL = 'paused itself on API overload: three consecutive docs run dispatches undelivered — ';
const BUDGET_DETAIL = "stopped before a set that did not fit the job's remaining time — ";
const PAUSE_TS = '2026-12-05T00:00:00Z';
/** The driver's budget stop, with the pause record its `write_pause` leaves. */
const BUDGET_STOP = {
  status: 3,
  stdout: 'stopped: budget',
  files: {
    [`${STATE_DIR}/PAUSE_ACK`]: `${PAUSE_TS}\n`,
    [`${STATE_DIR}/PAUSE_PROGRESS.md`]: `\n## ${PAUSE_TS} — ${BRANCH} paused (script-driven planning)\n- phase: P1\n- next step: P1\n`,
  },
};

/** One pass that launches the driver and an engine session. */
const PASS_TIMEOUT_MS = scaleBound(180_000);

/**
 * The agent CLI stub. argv[2] is its own directory; the rest is the watcher's argv. Every session
 * is the engine: it records the channel's top level and closes every open entry of the ledger and of
 * the docs checklist.
 */
const AGENT_STUB_SOURCE = String.raw`
import { appendFileSync, existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';

const dir = process.argv[2];
const argv = process.argv.slice(3);
const at = argv.indexOf('-p');
const prompt = at === -1 ? '' : argv[at + 1];
const cwd = process.cwd();
const record = (entry) => appendFileSync(join(dir, 'calls.log'), JSON.stringify({ ...entry, argv }) + '\n');
const put = (rel, text) => { mkdirSync(dirname(join(cwd, rel)), { recursive: true }); writeFileSync(join(cwd, rel), text); };
const names = (rel) => (existsSync(join(cwd, rel)) ? readdirSync(join(cwd, rel)).filter((n) => n !== 'answered').sort() : []);
// helpers/watcher.mjs → choice 1: a session launched in a pass stays running for the rest of it.
const linger = () => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 300);

record({ kind: 'engine', prompt, topLevel: names('${CLAR}'), answered: names('${CLAR}/answered') });
linger();
for (const rel of ['${LEDGER}', '${CHECKLIST}']) {
  if (!existsSync(join(cwd, rel))) continue;
  put(rel, readFileSync(join(cwd, rel), 'utf8').replaceAll('- [ ] ', '- [x] '));
}
`;

/**
 * The `uv` stub. argv[2] is its own directory; the rest is the watcher's argv. Every call is
 * recorded with the four environment values, the names of its whole environment and, as the engine
 * stub does, the clarification channel's top level; a `run` call copies the run's work-intervals file,
 * as it stands at the call, to `intervals-at-call.jsonl`, then writes the task ledger with only
 * `P0` closed when none exists — the driver's setup row on a fresh drive, its `- remote-skipped:`
 * line and `E` entry following `--remote-skipped`; for `--engine user_review`, a round-1 ledger with
 * only `R0` closed, its `R4` entry following the flag; for `--engine docs`, no ledger — and plays `mode.json`'s `driver` answer:
 * first, with `waitFor` set, waiting up to `waitMs` for that working-copy path to exist; then
 * `files` (paths relative to the working copy) written, `stdout` printed as one line, `status`
 * returned. Any other call exits 0.
 */
const UV_STUB_SOURCE = String.raw`
import { appendFileSync, copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';

const dir = process.argv[2];
const argv = process.argv.slice(3);
const cwd = process.cwd();
const names = (rel) => (existsSync(join(cwd, rel)) ? readdirSync(join(cwd, rel)).filter((n) => n !== 'answered').sort() : []);
const env = {};
for (const name of ['DEVSCENE_MAIN_REPO', 'CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS', 'UV_PROJECT_ENVIRONMENT', 'PYTHONPATH']) {
  env[name] = process.env[name] ?? null;
}
appendFileSync(join(dir, 'calls.log'), JSON.stringify({ kind: 'uv', argv, env, envNames: Object.keys(process.env), topLevel: names('${CLAR}') }) + '\n');
if (argv[0] !== 'run') process.exit(0);
const intervals = join(env.DEVSCENE_MAIN_REPO, '${WORK_INTERVALS}');
if (existsSync(intervals)) copyFileSync(intervals, join(dir, 'intervals-at-call.jsonl'));
const put = (rel, text) => { mkdirSync(dirname(join(cwd, rel)), { recursive: true }); writeFileSync(join(cwd, rel), text); };
if (argv[argv.indexOf('--engine') + 1] !== 'docs' && !existsSync(join(cwd, '${LEDGER}'))) {
  const config = JSON.parse(readFileSync(join(cwd, 'devscene.config.json'), 'utf8'));
  const on = (name) => ((config.phases ?? {})[name] === true ? 'true' : 'false');
  const flag = argv.indexOf('--remote-skipped');
  const remote = flag === -1 ? 'none' : argv[flag + 1];
  const later = ['A', 'A1.5g', 'A1.5f', 'A2g', 'A2f', 'Bg', 'Bm', 'C', 'C2g', 'C2m', 'C2f', 'E', 'G', 'Dd', 'Ds', 'Do', 'Dc', 'D'];
  const mark = (id) => (id === 'E' && remote.split(',').includes('qa') ? '- [-] ' : '- [ ] ');
  if (argv[argv.indexOf('--engine') + 1] === 'user_review') put('${LEDGER}', [
    '# Flow progress — ${BRANCH}   (engine: user_review, round 1)',
    '',
    '## Run mode',
    '- remote-skipped: ' + remote,
    '',
    '- [x] R0. label for R0',
    ...['R1', 'R2', 'R3', 'RU', 'R4', 'RG', 'R5d', 'R5s', 'R5o', 'R5c', 'R5'].map(
      (id) => (id === 'R4' && remote.split(',').includes('qa') ? '- [-] ' : '- [ ] ') + id + '. label for ' + id,
    ),
    '',
  ].join('\n'));
  else put('${LEDGER}', [
    '# Flow progress — ${BRANCH}   (engine: task)',
    '',
    '## Run mode',
    '- phases: parity=' + on('parity') + ', qa=' + on('qa') + ', docs=' + on('docs'),
    '- remote-skipped: ' + remote,
    '',
    '## Planning',
    '- [x] P0. Untrusted input screened (prompt-injection-reviewer SAFE)',
    '- [ ] P1. Task plan converged',
    '- [ ] P2. UI-test plan converged — or no_ui',
    '- [ ] P3. Plans committed & pushed',
    '',
    '## Implementation',
    ...later.map((id) => mark(id) + (id + '.').padEnd(8) + ' label for ' + id),
    '',
  ].join('\n'));
}
const { driver } = JSON.parse(readFileSync(join(dir, 'mode.json'), 'utf8'));
const until = Date.now() + (driver.waitMs ?? 0);
while (driver.waitFor && !existsSync(join(cwd, driver.waitFor)) && Date.now() < until) {
  Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 100);
}
for (const [rel, text] of Object.entries(driver.files ?? {})) put(rel, text);
if (driver.stdout !== '') process.stdout.write(driver.stdout + '\n');
process.exit(driver.status);
`;

/** A docs checklist whose first entry is done. */
const DOCS_CHECKLIST = [
  '# Docs checklist',
  '',
  '- [x] `first-panel` · feature · docs/features/first-panel.md',
  '- [ ] `second-panel` · feature · docs/features/second-panel.md',
  '- [ ] `INDEX` · concept · docs/README.md',
  '',
].join('\n');

/** {@link DOCS_CHECKLIST} with every entry done. */
const DOCS_CHECKLIST_DONE = DOCS_CHECKLIST.replaceAll('- [ ] ', '- [x] ');

/** The hand-off at `A` with nothing consumed: the default answer. */
const HANDOFF = { status: 0, stdout: 'consumed:\nnext: A' };

/**
 * A watcher fixture on `feat_x`, a plugin directory under the system temp directory holding
 * `plugin.json`, the planning core and the orchestration core, the agent runner's records naming it under a temp
 * `CLAUDE_CONFIG_DIR`, the two stubs, and the flow host's environment replaced by a planted one.
 *
 * `key` is `execution.scriptDrivenPlanning`, any JSON value, committed with the fixture; `null`, the
 * default, leaves it out.
 * `layout` is how the records name the plugin: `installed`, an `installed_plugins.json` `user` row
 * whose `installPath` is the plugin; `directory`, a `directory`-sourced marketplace whose manifest's
 * `./plugin` source is the plugin, beside an install row naming a cache directory that does not
 * exist; `none`, no records at all.
 *
 * @param {import('node:test').TestContext} t
 * @param {{ engine?: 'task' | 'user_review' | 'docs', key?: unknown, layout?: 'installed' | 'directory' | 'none', qa?: boolean, docs?: boolean, driverScript?: boolean, endOfRunChecks?: object[] }} [options]
 *   `engine` is the run `armPauseResume` and `job` start; `user_review` also commits a review file and
 *   gives the plugin directory the round's files in place of the two cores, and `docs` commits a
 *   checklist and gives it the docs run's files;
 *   `docs` is `phases.docs` for the `docs` engine, on by default; any other engine keeps `init`'s value;
 *   `qa: true` turns `phases.qa` on;
 *   `driverScript: false` leaves `bin/devscene-run-driver` out of the planted environment;
 *   `endOfRunChecks` is that key's value, left out when undefined.
 */
async function pilotFixture(
  t,
  { engine = 'task', key = null, layout = 'installed', qa = false, docs = true, driverScript = true, endOfRunChecks = undefined } = {},
) {
  const root = await realpath(await mkdtemp(join(tmpdir(), 'watcher-planning-driver-')));
  t.after(() => rm(root, { recursive: true, force: true }));
  const stubDir = join(root, 'stub');
  const uvBin = join(root, 'uv-bin');
  await mkdir(stubDir);
  await mkdir(uvBin);

  const f = await createWatcherFixture(t, { branch: BRANCH, pathPrefix: uvBin });
  if (f === null) return null;

  const configPath = join(f.dir, 'devscene.config.json');
  const config = JSON.parse(readFileSync(configPath, 'utf8'));
  if (key !== null) config.execution = { ...(config.execution ?? {}), scriptDrivenPlanning: key };
  if (qa) config.phases = { ...(config.phases ?? {}), qa: true };
  if (engine === 'docs') config.phases = { ...(config.phases ?? {}), docs };
  if (endOfRunChecks !== undefined) config.endOfRunChecks = endOfRunChecks;
  await writeFile(configPath, `${JSON.stringify(config, null, 2)}\n`, 'utf8');

  await mkdir(join(f.dir, STATE_DIR, 'task_prompts'), { recursive: true });
  await writeFile(join(f.dir, TASK_PROMPT), '# Task prompt\n\nAdd a fixture feature.\n', 'utf8');
  await runGit(f.dir, ['checkout', '--quiet', '-b', BRANCH]);
  await runGit(f.dir, ['add', '--', 'devscene.config.json', TASK_PROMPT]);
  if (engine === 'user_review') {
    await mkdir(join(f.dir, STATE_DIR, 'user_reviews'), { recursive: true });
    await writeFile(join(f.dir, REVIEW), '# Review\n\nFix the button.\n', 'utf8');
    await runGit(f.dir, ['add', '--', REVIEW]);
  }
  if (engine === 'docs') {
    await mkdir(join(f.dir, STATE_DIR, 'docs_catalog'), { recursive: true });
    await writeFile(join(f.dir, CHECKLIST), DOCS_CHECKLIST, 'utf8');
    await runGit(f.dir, ['add', '--', CHECKLIST]);
  }
  await runGit(f.dir, ['commit', '--quiet', '-m', 'fixture: seed']);

  // The fixture's environment is a link to this checkout's real one; the planted one replaces it.
  const scripts = join(f.dir, INIT_SCRIPTS_DIR);
  const venv = join(scripts, 'python', '.venv');
  await unlink(venv);
  await mkdir(join(venv, 'bin'), { recursive: true });
  await writeFile(join(venv, 'pyvenv.cfg'), 'home = /nonexistent\n', 'utf8');
  if (driverScript) {
    await writeFile(join(venv, 'bin', DRIVER), '#!/usr/bin/env bash\nexit 99\n', { mode: 0o755 });
  }

  const claudeHome = join(root, 'claude-home');
  const records = join(claudeHome, 'plugins');
  await mkdir(records, { recursive: true });
  const marketplace = join(root, 'harness-marketplace');
  const plugin = layout === 'directory' ? join(marketplace, 'plugin') : join(root, 'plugin');
  const installRow = (installPath) =>
    JSON.stringify({ version: 2, plugins: { [`${PLUGIN_NAME}@${PLUGIN_NAME}`]: [{ scope: 'user', installPath }] } });
  if (layout === 'installed') {
    await writeFile(join(records, 'installed_plugins.json'), installRow(plugin), 'utf8');
  } else if (layout === 'directory') {
    await writeFile(join(records, 'installed_plugins.json'), installRow(join(root, 'cache', 'devscene')), 'utf8');
    await writeFile(
      join(records, 'known_marketplaces.json'),
      JSON.stringify({ [PLUGIN_NAME]: { source: { source: 'directory', path: marketplace }, installLocation: marketplace } }),
      'utf8',
    );
    await mkdir(join(marketplace, '.claude-plugin'), { recursive: true });
    await writeFile(
      join(marketplace, '.claude-plugin', 'marketplace.json'),
      JSON.stringify({ name: PLUGIN_NAME, plugins: [{ name: PLUGIN_NAME, source: './plugin' }] }),
      'utf8',
    );
  }

  const source = join(WORKSPACE_ROOT, 'plugin');
  await mkdir(join(plugin, '.claude-plugin'), { recursive: true });
  await mkdir(join(plugin, 'instructions'));
  await copyFile(join(source, '.claude-plugin', 'plugin.json'), join(plugin, '.claude-plugin', 'plugin.json'));
  if (engine !== 'task') {
    await mkdir(join(plugin, 'commands'));
    for (const file of engine === 'docs' ? DOCS_FILES : ROUND_FILES) await copyFile(join(source, file), join(plugin, file));
  } else {
    await copyFile(join(source, 'instructions', CORE), join(plugin, 'instructions', CORE));
    await copyFile(join(source, 'instructions', ORCHESTRATION_CORE), join(plugin, 'instructions', ORCHESTRATION_CORE));
  }

  await writeFile(join(stubDir, 'agent-stub.mjs'), AGENT_STUB_SOURCE, 'utf8');
  await writeFile(join(stubDir, 'uv-stub.mjs'), UV_STUB_SOURCE, 'utf8');
  await writeFile(join(stubDir, 'mode.json'), JSON.stringify({ driver: HANDOFF }), 'utf8');
  const cli = join(stubDir, 'agent-cli');
  await writeFile(cli, `#!/usr/bin/env bash\nexec '${process.execPath}' '${join(stubDir, 'agent-stub.mjs')}' '${stubDir}' "$@"\n`, {
    mode: 0o755,
  });
  await writeFile(
    join(uvBin, 'uv'),
    `#!/usr/bin/env bash\nexec '${process.execPath}' '${join(stubDir, 'uv-stub.mjs')}' '${stubDir}' "$@"\n`,
    { mode: 0o755 },
  );

  const callsPath = join(stubDir, 'calls.log');
  const runnerTemp = join(root, 'runner-temp');
  await mkdir(runnerTemp);
  const gh = join(stubDir, 'gh');
  await writeFile(
    gh,
    `#!/usr/bin/env bash\nif [ "$1 $2" = 'run list' ]; then printf '%s\\n' "\${STUB_RUN_LIST:-[]}"; else printf '[]\\n'; fi\n`,
    { mode: 0o755 },
  );
  const sessionEnv = (env) => ({
    DEVSCENE_AGENT_CLI: cli,
    CLAUDE_CONFIG_DIR: claudeHome,
    PUSH_RETRY_DELAY_SECS: '0',
    GH_TOKEN: '',
    GITHUB_TOKEN: '',
    HARNESS_PR_TOKEN: '',
    DEVSCENE_GIT_TOKEN: '',
    GITHUB_ACTIONS: '',
    ...env,
  });
  return {
    ...f,
    cli,
    plugin,
    scripts,
    venv,
    /**
     * A machine state directory outside `f.dir`: the run works in place, so the default one under
     * `f.dir` lies under the session-writable worktree and the watcher writes no manifest there.
     */
    stateHome: join(root, 'state'),
    /** The `uv` stub's answer to a `run` call: `{ status, stdout, files? }`. */
    setDriver: (driver) => writeFile(join(stubDir, 'mode.json'), JSON.stringify({ driver }), 'utf8'),
    /** Each call the stubs saw, in order: `{ kind: 'engine' | 'uv', argv, prompt?, env?, topLevel?, answered? }`. */
    calls: () =>
      existsSync(callsPath)
        ? readFileSync(callsPath, 'utf8')
            .split('\n')
            .filter(Boolean)
            .map((line) => JSON.parse(line))
        : [],
    /** The work-intervals file as the last `uv run` call found it. */
    intervalsAtCall: () => readFileSync(join(stubDir, 'intervals-at-call.jsonl'), 'utf8'),
    passStderr: '',
    /** One pass with the stub as the agent CLI and the fixture's own `CLAUDE_CONFIG_DIR`. */
    async pass({ env = {}, placeholderHost = false } = {}) {
      const result = await f.tick(sessionEnv(env), { timeoutMs: PASS_TIMEOUT_MS, placeholderHost });
      this.passStderr = result.stderr;
      return result;
    },
    /**
     * One `job <branch> <engine> <resume>` run in job mode, `resume` `none` by default and `pause` for a continuation, every job input a runner would set pinned empty
     * (as `watcher-remote-job.test.mjs` pins them), `RUNNER_TEMP` a fixture directory and `gh` a stub
     * answering `[]`, or `STUB_RUN_LIST` to a `run list`; `env` overrides any of them.
     */
    async job(env = {}, resume = 'none') {
      const result = await runBash(
        f.dir,
        [f.watcherPath, 'job', BRANCH, engine, resume],
        f.watcherEnv(
          sessionEnv({
            HARNESS_JOB_MODE: '1',
            HARNESS_INPUT_CHAIN: '',
            HARNESS_REMOTE_SLUG: '',
            HARNESS_JOB_STARTED_EPOCH: '',
            HARNESS_JOB_DEADLINE_EPOCH: '',
            RUNNER_ENVIRONMENT: '',
            REMOTE_SELF_PAUSE_AFTER_SECS: '',
            GITHUB_RUN_ID: '',
            GITHUB_REPOSITORY: '',
            GITHUB_SERVER_URL: '',
            RUNNER_TEMP: runnerTemp,
            REMOTE_CONTROL_POLL_SECS: '1',
            REMOTE_AUTO_RESUME_DELAY_SECS: '0',
            DEVSCENE_GH_CLI: gh,
            POLL_INTERVAL_SECS: '1',
            ...env,
          }),
        ),
        { timeoutMs: PASS_TIMEOUT_MS, signal: t.signal },
      );
      this.passStderr = result.stderr;
      return result;
    },
    /**
     * Runs `lines` in a shell that has sourced the watcher, with `branch`, `dir` (the run copy: the
     * fixture itself), `log`, `state` and `engine` set, then waits for whatever they launched.
     */
    async sourced(lines) {
      const script = [
        '. "$1" status >/dev/null',
        `hr_keep_awake_probe_var() { ${DEFAULT_KEEP_AWAKE_PROBE}; }`,
        `hr_placeholder_host_probe_var() { ${DEFAULT_PLACEHOLDER_HOST_PROBE}; }`,
        'branch="$2" dir="$3" log="$4" state="$5" engine="$6"',
        ...lines,
        'wait',
      ].join('\n');
      const result = await runBash(
        f.dir,
        ['-c', script, '_', f.watcherPath, BRANCH, f.dir, join(f.dir, RUN_LOG), STATE_DIR, engine],
        f.watcherEnv(sessionEnv({})),
        { timeoutMs: PASS_TIMEOUT_MS, signal: t.signal },
      );
      this.passStderr = result.stderr;
      return result;
    },
    /** A `paused` record and a RESUME, so the next pass launches through the pause-resume pass. */
    async armPauseResume() {
      await f.seedRecord({ status: 'paused', engine });
      await writeFile(join(f.dir, STATE_DIR, 'RESUME'), '', 'utf8');
    },
    /** The `.absent` placeholder manifest the watcher wrote for `BRANCH`'s launch under `env`. */
    async manifestFile(env = {}) {
      const printed = await runBash(
        f.dir,
        ['-c', '. "$1"; hr_run_profile_absent_file "$(hr_repo_slug "$2")" "$3"', '_', join(scripts, 'lib', 'harness-run-lib.sh'), f.dir, BRANCH],
        f.watcherEnv(env),
        { timeoutMs: TICK_TIMEOUT_MS, signal: t.signal },
      );
      assert.equal(printed.status, 0, printed.stderr);
      return printed.stdout.trim();
    },
  };
}

/** `argv` without `-p <prompt>`, `--output-format <format>` and `--verbose`. */
function sharedFlags(argv) {
  const out = [];
  for (let at = 0; at < argv.length; at += 1) {
    if (argv[at] === '-p' || argv[at] === '--output-format') {
      at += 1;
    } else if (argv[at] !== '--verbose') {
      out.push(argv[at]);
    }
  }
  return out;
}

/**
 * The `uv` argv the watcher owes the driver, by the story index's contract, for the engine session
 * `engine` launched after it; `pluginDirAdded` when the shared flags already carry the plugin root,
 * `remoteSkipped` when the launch, local or job, has `phases.qa` on; `engineKind` the run's engine.
 */
function expectedUvArgv(f, engine, { pluginDirAdded = false, remoteSkipped = false, engineKind = 'task' } = {}) {
  const py = join(f.scripts, FLOW_HOST_DIRNAME);
  return [
    'run', '--frozen', '--no-sync', '--no-cache', '--project', py,
    DRIVER,
    '--engine', engineKind,
    '--branch', BRANCH,
    '--worktree', f.dir,
    '--main-repo', f.dir,
    '--plugin-dir', f.plugin,
    '--flows', join(f.scripts, 'flows'),
    '--log', join(f.dir, RUN_LOG),
    '--formatter', join(f.scripts, FORMATTER),
    ...(pluginDirAdded ? ['--plugin-dir-added'] : []),
    ...(remoteSkipped ? ['--remote-skipped', 'qa'] : []),
    '--',
    f.cli,
    ...sharedFlags(engine.argv),
  ];
}

/** The environment the `uv` stub must have seen. */
function expectedUvEnv(f) {
  const py = join(f.scripts, FLOW_HOST_DIRNAME);
  return {
    DEVSCENE_MAIN_REPO: f.dir,
    CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS: '0',
    UV_PROJECT_ENVIRONMENT: join(py, '.venv'),
    PYTHONPATH: FLOW_HOST_PACKAGES.map((pkg) => join(py, pkg, FLOW_HOST_SOURCE_DIRNAME)).join(':'),
  };
}

/** Every value of `name` in `argv`, in order. */
function values(argv, name) {
  const out = [];
  argv.forEach((word, at) => {
    if (word === name) out.push(argv[at + 1]);
  });
  return out;
}

/** The lines of the watcher log carrying `text`. */
function watcherLines(f, text) {
  return f.watcherLog().split('\n').filter((l) => l.includes(text));
}

function show(f) {
  const runLog = join(f.dir, RUN_LOG);
  return [
    `--- calls\n${f.calls().map((c) => `${c.kind} ${c.kind === 'uv' ? c.argv.join(' ') : ''}`).join('\n')}`,
    `--- watcher log\n${f.watcherLog().split('\n').filter((l) => !l.includes('session environment for')).join('\n')}`,
    `--- run log tail\n${(existsSync(runLog) ? readFileSync(runLog, 'utf8') : '').split('\n').slice(-12).join('\n')}`,
    `--- pass stderr\n${f.passStderr}`,
  ].join('\n');
}

/** The refusal a `driverScript: false` fixture owes. */
function driverScriptMissing(f) {
  return `the flow host cannot run ${DRIVER} (${f.venv} has no ${DRIVER}): run bash ${f.scripts}/flow-host-provision.sh outside the sandbox`;
}

/** The refusal owed when the plugin holds no readable `file`. */
function pluginFileMissing(f, file) {
  return `'${f.plugin}/${file}' is not readable: run claude plugin update ${PLUGIN_KEY}`;
}

/** How a local refusal's notification ends; a job's has no such hint. */
const RESUME_HINT = `; once that is done, run /devscene:branch-resume ${BRANCH}`;

/**
 * Asserts one launch refused for `reason`, the whole cause and remedy: neither driver nor session ran.
 * `hint` is what the notification adds to it.
 */
function assertRefused(f, reason, detail = show(f), hint = RESUME_HINT) {
  assert.deepEqual(f.calls(), [], detail);
  const record = f.record();
  assert.equal(record.status, 'failed', detail);
  assert.equal(record.pid, '', detail);
  assert.equal(record.launch_refused, reason, detail);
  const failed = f.notifications().filter((n) => n.event === 'failed' && n.branch === BRANCH);
  assert.deepEqual(failed.map((n) => n.detail), [`not launched: ${reason}${hint}`], detail);
  const lines = watcherLines(f, `not launching '${BRANCH}': `);
  assert.equal(lines.length, 1, detail);
  assert.ok(lines[0].endsWith(`not launching '${BRANCH}': ${reason}`), lines[0]);
}

for (const [name, key] of [
  ['absent', null],
  ['true', true],
  ['false', false],
  ["the string 'true'", 'true'],
  ['the number 1', 1],
]) {
  for (const engine of ['task', 'user_review', 'docs']) {
    test(`execution.scriptDrivenPlanning ${name}, ${engine} engine: the driver is called and no off line is logged`, async (t) => {
      const f = await pilotFixture(t, { engine, key });
      if (f === null) return;
      await f.setDriver({ task: HANDOFF, user_review: ROUND_HANDOFF, docs: DOCS_HANDOFF }[engine]);
      await f.armPauseResume();
      await f.pass();
      const calls = f.calls();
      assert.deepEqual(calls.map((c) => c.kind), engine === 'docs' ? ['uv'] : ['uv', 'engine'], show(f));
      assert.deepEqual(values(calls[0].argv, '--engine'), [engine], show(f));
      assert.equal(f.watcherLog().includes('not launching'), false, show(f));
      assert.equal(f.record().status, 'completed', show(f));
    });
  }
}

/** One launch as every caller of `spawn_engine` makes it. */
const SPAWN = 'spawn_engine "$branch" "$dir" "$log" "" 1 || spawn_refused "$branch" "$log"';

for (const engine of ['task', 'user_review', 'docs']) {
  test(`${engine} engine, the main checkout's devscene.config.json unreadable: refused, naming the file to repair`, async (t) => {
    const f = await pilotFixture(t, { engine });
    if (f === null) return;
    await f.seedRecord({ status: 'running', engine });
    // The watcher refuses to start on a broken configuration, so it is broken after the sourcing; the
    // reset drops the copy the library loaded then.
    await f.sourced(['echo x > "$dir/devscene.config.json"', 'hr_config_reset', SPAWN]);
    assertRefused(f, `'${f.dir}/devscene.config.json' could not be read: repair that file`);
  });

  test(`${engine} engine, no devscene-run-driver, a fresh launch: refused`, async (t) => {
    const f = await pilotFixture(t, { engine, driverScript: false });
    if (f === null) return;
    await f.sourced(['launch_run "$branch" "$dir" "$log" "$engine"']);
    assertRefused(f, driverScriptMissing(f));
  });

  test(`${engine} engine, no devscene-run-driver, a pause resume: refused`, async (t) => {
    const f = await pilotFixture(t, { engine, driverScript: false });
    if (f === null) return;
    await f.armPauseResume();
    await f.pass();
    assertRefused(f, driverScriptMissing(f));
  });

  test(`${engine} engine, no devscene-run-driver, a park resume: refused, and the answered pair stays for a later resume`, async (t) => {
    const f = await pilotFixture(t, { engine, driverScript: false });
    if (f === null) return;
    await f.writeQuestion(1, WRITER_QUESTION);
    await f.writeAnswer(1, 'Use `fixture.storage`.\n');
    await f.seedRecord({ status: 'parked', engine });
    await f.pass();
    assertRefused(f, driverScriptMissing(f));
    assert.deepEqual(await f.topLevel(), ['answer_1.md', 'question_1.md'], show(f));
    assert.deepEqual(await f.archived(), [], show(f));
    assert.equal(f.record().resumed_for_index, '1', show(f));
    assert.equal(f.record().resume_kind, 'answer', show(f));
  });

  test(`${engine} engine, no devscene-run-driver, a job: refused, stopped as failed and never relaunched`, async (t) => {
    const f = await jobPilotFixture(t, { engine, driverScript: false });
    if (f === null) return;
    const result = await f.job();
    const detail = `${result.stdout}\n${show(f)}`;
    assert.equal(result.status, 0, detail);
    assert.equal(result.stdout.trimEnd().split('\n').at(-1), 'job: failed stop', detail);
    assertRefused(f, driverScriptMissing(f), detail, '');
    assert.equal(f.watcherLog().includes('auto-resume'), false, detail);
    assert.equal(remoteStatus(f).detail, `not launched: ${driverScriptMissing(f)}`, detail);
  });

  for (const file of PLUGIN_FILES[engine]) {
    test(`${engine} engine, the plugin has no ${file}: refused, naming it and the plugin update`, async (t) => {
      const f = await pilotFixture(t, { engine });
      if (f === null) return;
      await rm(join(f.plugin, file));
      await f.armPauseResume();
      await f.pass();
      assertRefused(f, pluginFileMissing(f, file));
    });
  }
}

test('uv is not on PATH: refused, telling the user to install uv before provisioning', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await f.seedRecord({ status: 'running' });
  // The host's own uv may share a directory with bash and jq, so the lookup is answered, not PATH cut.
  await f.sourced(['command() { [ "$*" != "-v uv" ] || return 1; builtin command "$@"; }', SPAWN]);
  assertRefused(
    f,
    `the flow host cannot run ${DRIVER} (uv is not on PATH): install uv first, then run bash ${f.scripts}/flow-host-provision.sh outside the sandbox`,
  );
});

test('an engine that is none of the three: refused, naming the registry file and the branch', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await f.armPauseResume();
  await f.seedRecord({ status: 'paused', engine: 'bogus' });
  await f.pass();
  assertRefused(
    f,
    `the engine is 'bogus', not 'task', 'user_review' or 'docs': correct the 'engine' of the branch '${BRANCH}' in '${f.dir}/${STATE_DIR}/autonomous_logs/registry.json'`,
  );
});

test("an unreadable task ledger: refused ahead of a missing environment, naming the ledger's absolute path", async (t) => {
  const f = await pilotFixture(t, { driverScript: false });
  if (f === null) return;
  await mkdir(join(f.dir, STATE_DIR, 'flow_progress'), { recursive: true });
  await writeFile(join(f.dir, LEDGER), 'not a ledger\n', 'utf8');
  await f.armPauseResume();
  await f.pass();
  assertRefused(
    f,
    `'${f.dir}/${LEDGER}' is not a readable task or user-review ledger: restore it from the last good commit of the branch '${BRANCH}'`,
  );
});

test('a refusal that is not the driver leaves launch_refused empty', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await f.seedRecord({ status: 'running', copy_kind: undefined, launch_refused: 'an earlier refusal' });
  await f.sourced([SPAWN]);
  assert.deepEqual(f.calls(), [], show(f));
  assert.equal(f.record().status, 'failed', show(f));
  assert.equal(watcherLines(f, "carries no 'clone' copy_kind").length, 1, show(f));
  assert.equal(f.record().launch_refused, '', show(f));
});

test('a fresh launch and a job each clear an earlier launch_refused', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await f.seedRecord({ status: 'failed', launch_refused: 'an earlier refusal' });
  await f.sourced(['launch_run "$branch" "$dir" "$log" "$engine"']);
  assert.equal(f.record().status, 'completed', show(f));
  assert.equal(f.record().launch_refused, '', show(f));

  const g = await jobPilotFixture(t);
  if (g === null) return;
  await g.seedRecord({ status: 'failed', launch_refused: 'an earlier refusal' });
  const result = await g.job();
  assert.equal(result.stdout.trimEnd().split('\n').at(-1), 'job: completed stop', `${result.stdout}\n${show(g)}`);
  assert.equal(g.record().launch_refused, '', show(g));
});

test('a ready launch: one uv call on the contract argv, then the engine session; the hand-off archives only the consumed pair', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await f.writeQuestion(
    1,
    '# Questions from task-plan-writer\n\nRaised by: task-plan-writer (script-driven planning)\n\n## Q1 — Which storage key?\n\nWhich storage key?\n',
  );
  await f.writeAnswer(1, 'Use `fixture.storage`.\n');
  await f.writeQuestion(2, '# Questions from Phase G\n\nRaised by: Phase G — Run gates (test-fix-plan-writer)\n\n## Questions\n1. Which gate?\n');
  await f.writeAnswer(2, 'The typecheck gate.\n');
  await f.seedRecord({ status: 'parked' });
  await f.setDriver({ status: 0, stdout: 'consumed: 1\nnext: A' });

  await f.pass();
  const calls = f.calls();
  assert.deepEqual(calls.map((c) => c.kind), ['uv', 'engine'], show(f));
  const [uv, engine] = calls;
  assert.equal(engine.prompt.includes(CLAUSE), false);
  assert.deepEqual(uv.argv, expectedUvArgv(f, engine), show(f));
  assert.equal(uv.argv.includes('--remote-skipped'), false, uv.argv.join(' '));
  assert.deepEqual(uv.env, expectedUvEnv(f));

  assert.deepEqual(engine.answered, ['answer_1.md', 'question_1.md'], show(f));
  assert.deepEqual(engine.topLevel, ['answer_2.md', 'question_2.md'], show(f));
  assert.equal(watcherLines(f, `planning driver handed off '${BRANCH}' at A (archived the answered pair(s) it consumed: 1)`).length, 1, show(f));
  assert.equal(f.record().status, 'completed', show(f));
});

test('the driver is launched as the run driver on the task engine: its argv carries --engine task right after its name', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await f.armPauseResume();
  await f.pass();
  const uv = f.calls().find((c) => c.kind === 'uv');
  assert.ok(uv, show(f));
  const at = uv.argv.indexOf(DRIVER);
  assert.notEqual(at, -1, uv.argv.join(' '));
  assert.deepEqual(uv.argv.slice(at, at + 3), [DRIVER, '--engine', 'task'], uv.argv.join(' '));
  assert.deepEqual(values(uv.argv, '--engine'), ['task'], uv.argv.join(' '));
});

test('a local launch with phases.qa true: the driver is passed --remote-skipped qa, and the ledger it wrote records the skip', async (t) => {
  const f = await pilotFixture(t, { qa: true });
  if (f === null) return;
  await f.armPauseResume();
  await f.pass();
  const calls = f.calls();
  assert.deepEqual(calls.map((c) => c.kind), ['uv', 'engine'], show(f));
  const [uv, engine] = calls;
  assert.deepEqual(uv.argv, expectedUvArgv(f, engine, { remoteSkipped: true }), show(f));
  assert.deepEqual(values(uv.argv, '--remote-skipped'), ['qa'], uv.argv.join(' '));
  assert.equal(engine.prompt.includes(CLAUSE), false);
  assert.match(engine.prompt, HEADLESS_QA_CLAUSE);
  const ledger = readFileSync(join(f.dir, LEDGER), 'utf8');
  assert.ok(ledger.includes('- remote-skipped: qa\n'), show(f));
  assert.ok(ledger.includes('- [-] E.'), show(f));
  assert.equal(f.record().status, 'completed', show(f));
});

test('a hand-off of consumed: 2 / next: A archives pair 2 and launches the engine session', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await writeWriterAndPhaseGPairs(f);
  await f.seedRecord({ status: 'parked' });
  await f.setDriver({ status: 0, stdout: 'consumed: 2\nnext: A' });

  await f.pass();
  const calls = f.calls();
  assert.deepEqual(calls.map((c) => c.kind), ['uv', 'engine'], show(f));
  const engine = calls.at(-1);
  assert.deepEqual(engine.answered, ['answer_2.md', 'question_2.md'], show(f));
  assert.deepEqual(engine.topLevel, ['answer_3.md', 'question_3.md'], show(f));
  assert.equal(recordIndices(f, 'launch_answered_set').includes('2'), false, JSON.stringify(f.record()));
  assert.equal(watcherLines(f, `planning driver handed off '${BRANCH}' at A (archived the answered pair(s) it consumed: 2)`).length, 1, show(f));
});

test('a hand-off of next: done archives the consumed pair and launches no engine session', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await writeWriterAndPhaseGPairs(f);
  await f.seedRecord({ status: 'parked' });
  // The driver closed every entry: classify_run_exit reads the finished ledger.
  await f.setDriver({
    status: 0,
    stdout: 'consumed: 2\nnext: done',
    files: { [LEDGER]: PLANNED_LEDGER.replaceAll('- [ ] ', '- [x] ') },
  });

  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.ok((await f.archived()).includes('question_2.md'), show(f));
  assert.equal(recordIndices(f, 'launch_answered_set').includes('2'), false, JSON.stringify(f.record()));
  assert.equal(f.record().status, 'completed', show(f));
  assert.equal(
    watcherLines(f, `planning driver handed off '${BRANCH}' at done (archived the answered pair(s) it consumed: 2); launching no engine session`).length,
    1,
    show(f),
  );
  assert.equal(watcherLines(f, `planning driver failed for '${BRANCH}'`).length, 0, show(f));
});

test('a driver that hands off next: done works inside one interval, though no engine session opens', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await f.setDriver({
    status: 0,
    stdout: 'consumed:\nnext: done',
    files: { [LEDGER]: PLANNED_LEDGER.replaceAll('- [ ] ', '- [x] ') },
  });
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));

  const atCall = f.intervalsAtCall();
  const after = readFileSync(join(f.dir, WORK_INTERVALS), 'utf8');
  const events = (text) => text.split('\n').filter(Boolean).map((line) => JSON.parse(line).event);
  assert.deepEqual(events(atCall), ['start'], show(f));
  assert.ok(after.startsWith(atCall), `the open start was rewritten:\n${after}`);
  assert.deepEqual(events(after), ['start', 'stop'], show(f));
});

test('the driver stops on a park: no engine session, and the run is parked from the question on disk', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await f.setDriver({
    status: 3,
    stdout: 'stopped: park',
    files: { [`${CLAR}/question_1.md`]: '# Questions from task-plan-writer\n\n## Q1 — Which storage key does the feature use?\n' },
  });
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'parked', show(f));
});

test('the driver stops undelivered: the run pauses and its one paused notification names the overload', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await f.setDriver({ status: 3, stdout: 'stopped: undelivered', files: { [`${STATE_DIR}/PAUSE_ACK`]: '' } });
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'paused', show(f));
  const paused = f.notifications().filter((n) => n.event === 'paused' && n.branch === BRANCH);
  assert.equal(paused.length, 1, `${JSON.stringify(f.notifications())}\n${show(f)}`);
  assert.ok(paused[0].detail.startsWith(UNDELIVERED_DETAIL), `${paused[0].detail}\n${show(f)}`);
});

test('the driver stops on the job budget: the run pauses and its one paused notification names the remaining time', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await f.setDriver(BUDGET_STOP);
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'paused', show(f));
  const paused = f.notifications().filter((n) => n.event === 'paused' && n.branch === BRANCH);
  assert.equal(paused.length, 1, `${JSON.stringify(f.notifications())}\n${show(f)}`);
  assert.ok(paused[0].detail.startsWith(BUDGET_DETAIL), `${paused[0].detail}\n${show(f)}`);
});

test('a local launch never hands the driver HARNESS_JOB_DEADLINE_EPOCH, though the watcher has it exported', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await f.armPauseResume();
  await f.pass({ env: { HARNESS_JOB_DEADLINE_EPOCH: '4102444800' } });
  const uv = f.calls().find((c) => c.kind === 'uv');
  assert.ok(uv, show(f));
  assert.ok(uv.envNames.includes('DEVSCENE_MAIN_REPO'), uv.envNames.join(' '));
  assert.equal(uv.envNames.includes('HARNESS_JOB_DEADLINE_EPOCH'), false, uv.envNames.join(' '));
});

const WRITER_QUESTION =
  '# Questions from task-plan-writer\n\nRaised by: task-plan-writer (script-driven planning)\n\n## Q1 — Which storage key?\n\nWhich storage key?\n';
const PHASE_G_QUESTION = '# Questions from Phase G\n\nRaised by: Phase G — Run gates (test-fix-plan-writer)\n\n## Questions\n1. Which gate?\n';
const PAUSED_CONSUMED = `planning driver stopped '${BRANCH}' after delivering answered pair(s) to a writer; archived: 2`;
const UNREADABLE_CONSUMED = `planning driver stopped '${BRANCH}' with an unreadable consumed line; archived no answered pair`;
/** A pause whose drive delivered pair 2 to a writer. */
const PAUSE_CONSUMED_2 = { status: 3, stdout: 'stopped: pause\nconsumed: 2', files: { [`${STATE_DIR}/PAUSE_ACK`]: '' } };

/** A writer's answered pair 2 and a Phase G answered pair 3 at the channel's top level. */
async function writeWriterAndPhaseGPairs(f) {
  await f.writeQuestion(2, WRITER_QUESTION);
  await f.writeAnswer(2, 'Use `fixture.storage`.\n');
  await f.writeQuestion(3, PHASE_G_QUESTION);
  await f.writeAnswer(3, 'The typecheck gate.\n');
}

/** `field`'s indices in the record, as an array of words. */
function recordIndices(f, field) {
  return String(f.record()[field] ?? '').split(' ').filter(Boolean);
}

test('a pause that delivered pair 2: it is archived and dropped, and the hand-off on resume never sees it at the top level', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await writeWriterAndPhaseGPairs(f);
  await f.seedRecord({ status: 'parked' });
  await f.setDriver(PAUSE_CONSUMED_2);

  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.deepEqual(await f.archived(), ['answer_2.md', 'question_2.md'], show(f));
  assert.deepEqual(await f.topLevel(), ['answer_3.md', 'question_3.md'], show(f));
  assert.equal(f.record().status, 'paused', show(f));
  assert.equal(recordIndices(f, 'launch_answered_set').includes('2'), false, JSON.stringify(f.record()));
  assert.equal(recordIndices(f, 'resumed_for_index').includes('2'), false, JSON.stringify(f.record()));
  assert.equal(watcherLines(f, PAUSED_CONSUMED).length, 1, show(f));

  await f.armPauseResume();
  await f.setDriver(HANDOFF);
  await f.pass();
  const calls = f.calls();
  assert.deepEqual(calls.slice(-2).map((c) => c.kind), ['uv', 'engine'], show(f));
  const engine = calls.at(-1);
  assert.equal(engine.topLevel.includes('question_2.md'), false, show(f));
  assert.equal(engine.topLevel.includes('answer_2.md'), false, show(f));
});

test('a park that delivered pair 1: it is archived and the run is parked on the new question', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await f.writeQuestion(1, WRITER_QUESTION);
  await f.writeAnswer(1, 'Use `fixture.storage`.\n');
  await f.seedRecord({ status: 'parked' });
  await f.setDriver({
    status: 3,
    stdout: 'stopped: park\nconsumed: 1',
    files: { [`${CLAR}/question_2.md`]: '# Questions from task-plan-writer\n\n## Q1 — Which storage key does the feature use?\n' },
  });
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.deepEqual(await f.archived(), ['answer_1.md', 'question_1.md'], show(f));
  assert.deepEqual(await f.topLevel(), ['question_2.md'], show(f));
  assert.equal(f.record().status, 'parked', show(f));
});

const HELD_1 = `planning driver parked '${BRANCH}' holding answered pair(s) for a later drive: 1`;
const IMPLEMENT_QUESTION =
  '# Questions from layer-implementer\n\nRaised by: implement (script-driven planning)\n\n## Q1 — Task 1\n\nWhich symbol does Task 1 use?\n';

test('a park that held escalation 1: it stays at the top level, the other answered pair is archived, and the resumed drive sees it', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await f.writeQuestion(1, IMPLEMENT_QUESTION);
  await f.writeAnswer(1, 'Use `fixture.symbol`.\n');
  await f.writeQuestion(3, WRITER_QUESTION);
  await f.writeAnswer(3, 'Use `fixture.storage`.\n');
  await f.seedRecord({ status: 'parked' });
  await f.setDriver({
    status: 3,
    stdout: 'stopped: park\nheld: 1',
    files: { [`${CLAR}/question_2.md`]: '# Questions from layer-implementer\n\nRaised by: implement (script-driven planning)\n\n## Q1 — Task 1\n\nStill blocked?\n' },
  });

  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.deepEqual(await f.archived(), ['answer_3.md', 'question_3.md'], show(f));
  assert.deepEqual(await f.topLevel(), ['answer_1.md', 'question_1.md', 'question_2.md'], show(f));
  assert.equal(f.record().status, 'parked', show(f));
  assert.equal(watcherLines(f, HELD_1).length, 1, show(f));

  await f.writeAnswer(2, 'Yes — use `fixture.symbol`.\n');
  await f.setDriver(HANDOFF);
  await f.pass();
  const uv = f.calls().filter((c) => c.kind === 'uv');
  assert.equal(uv.length, 2, show(f));
  assert.ok(uv[1].topLevel.includes('question_1.md'), show(f));
  assert.ok(uv[1].topLevel.includes('answer_1.md'), show(f));
});

test('a held line after a stop other than park is unreadable: nothing is held or archived by the driver, and the log says so once', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await f.writeQuestion(1, IMPLEMENT_QUESTION);
  await f.writeAnswer(1, 'Use `fixture.symbol`.\n');
  await f.seedRecord({ status: 'parked' });
  await f.setDriver({ status: 3, stdout: 'stopped: pause\nheld: 1', files: { [`${STATE_DIR}/PAUSE_ACK`]: '' } });
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'paused', show(f));
  assert.equal(watcherLines(f, UNREADABLE_CONSUMED).length, 1, show(f));
  assert.equal(watcherLines(f, HELD_1).length, 0, show(f));
});

test('a pause with an unreadable consumed line: nothing is archived, the run pauses, and the log says so once', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await f.writeQuestion(1, WRITER_QUESTION);
  await f.writeAnswer(1, 'Use `fixture.storage`.\n');
  await f.seedRecord({ status: 'parked' });
  await f.setDriver({ status: 3, stdout: 'stopped: pause\nconsumed: 1x', files: { [`${STATE_DIR}/PAUSE_ACK`]: '' } });
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.deepEqual(await f.archived(), [], show(f));
  assert.deepEqual(await f.topLevel(), ['answer_1.md', 'question_1.md'], show(f));
  assert.equal(f.record().status, 'paused', show(f));
  assert.equal(watcherLines(f, UNREADABLE_CONSUMED).length, 1, show(f));
});

for (const [name, driver, code] of [
  ['exits 2', { status: 2, stdout: '' }, 2],
  ['exits 0 with no consumed: line', { status: 0, stdout: '' }, 0],
  ['exits 0 with only the consumed: line', { status: 0, stdout: 'consumed: 1' }, 0],
  ['exits 0 with a next: entry outside the ledger-id set', { status: 0, stdout: 'consumed:\nnext: A/B' }, 0],
  ['exits 0 with a third stdout line', { status: 0, stdout: 'consumed:\nnext: A\nnext: done' }, 0],
]) {
  test(`the driver ${name}: no engine session, the run is failed, and the log names the exit`, async (t) => {
    const f = await pilotFixture(t);
    if (f === null) return;
    await f.setDriver(driver);
    await f.armPauseResume();
    await f.pass();
    assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
    assert.equal(f.record().status, 'failed', show(f));
    assert.equal(watcherLines(f, `planning driver failed for '${BRANCH}' (${DRIVER} exit ${code})`).length, 1, show(f));
  });
}

test('the launched console-script name is the flow host [project.scripts] key for the run driver entry', () => {
  const lib = readFileSync(join(WORKSPACE_ROOT, LIB), 'utf8');
  const declared = [...lib.matchAll(/^HR_FLOW_HOST_DRIVER='([^']*)'$/gm)].map((m) => m[1]);
  assert.equal(declared.length, 1, `${LIB} must declare HR_FLOW_HOST_DRIVER='<name>' exactly once`);

  const pyproject = readFileSync(join(WORKSPACE_ROOT, PYPROJECT), 'utf8');
  const section = pyproject.split(/^\[/m).find((s) => s.startsWith('project.scripts]'));
  assert.ok(section, `${PYPROJECT} has no [project.scripts] table`);
  const keys = [...section.matchAll(/^([A-Za-z0-9_.-]+)\s*=\s*"([^"]*)"\s*$/gm)].filter((m) => m[2] === DRIVER_ENTRY).map((m) => m[1]);
  assert.deepEqual(
    keys,
    [declared[0]],
    `${LIB} → HR_FLOW_HOST_DRIVER ('${declared[0]}') must be the ${PYPROJECT} → [project.scripts] key whose value is ` +
      `"${DRIVER_ENTRY}" (found: ${JSON.stringify(keys)}); edit both together`,
  );
});

test("the watcher's raised-by suffix is the flow host's RAISED_BY_SUFFIX, byte for byte", () => {
  const watcher = readFileSync(join(WORKSPACE_ROOT, WATCHER), 'utf8');
  const mirrored = [...watcher.matchAll(/^PLANNING_DRIVER_RAISED_BY_SUFFIX='([^']*)'$/gm)].map((m) => m[1]);
  assert.equal(mirrored.length, 1, `${WATCHER} must declare PLANNING_DRIVER_RAISED_BY_SUFFIX='<suffix>' exactly once`);

  const records = readFileSync(join(WORKSPACE_ROOT, RUN_RECORDS), 'utf8');
  const owned = [...records.matchAll(/^RAISED_BY_SUFFIX: Final = "([^"\\]*)"$/gm)].map((m) => m[1]);
  assert.equal(owned.length, 1, `${RUN_RECORDS} must declare RAISED_BY_SUFFIX: Final = "<suffix>" exactly once`);

  assert.equal(
    mirrored[0],
    owned[0],
    `${WATCHER} → PLANNING_DRIVER_RAISED_BY_SUFFIX mirrors ${RUN_RECORDS} → RAISED_BY_SUFFIX; edit both together`,
  );
});

test("the watcher's review entries are the flow host's PARITY_REVIEW_ENTRIES, ARCHITECTURE_REVIEW_ENTRIES, BRANCH_REVIEW_ENTRIES, CODE_REVIEW_ENTRY, SKEPTIC_REVIEW_ENTRIES, RUN_GATES_ENTRY, DOCS_ENTRY, STATISTICS_ENTRY, OBSERVATIONS_ENTRY, CLARIFICATION_DIGEST_ENTRY then RUN_COMPLETE_ENTRY", () => {
  const watcher = readFileSync(join(WORKSPACE_ROOT, WATCHER), 'utf8');
  const mirrored = [...watcher.matchAll(/^PLANNING_DRIVER_REVIEW_ENTRIES="([^"]*)"$/gm)].map((m) => m[1]);
  assert.equal(mirrored.length, 1, `${WATCHER} must declare PLANNING_DRIVER_REVIEW_ENTRIES="<ids>" exactly once`);
  const ledger = readFileSync(join(WORKSPACE_ROOT, LEDGER_RECORDS), 'utf8');
  const owned = (name) => {
    const found = [...ledger.matchAll(new RegExp(`^${name}: Final = \\(([^)]*)\\)$`, 'gm'))].map((m) => m[1]);
    assert.equal(found.length, 1, `${LEDGER_RECORDS} must declare ${name}: Final = (…) exactly once`);
    return [...found[0].matchAll(/"([^"]+)"/g)].map((m) => m[1]);
  };
  const single = (name) => {
    const found = [...ledger.matchAll(new RegExp(`^${name}: Final = "([^"]+)"$`, 'gm'))].map((m) => m[1]);
    assert.equal(found.length, 1, `${LEDGER_RECORDS} must declare ${name}: Final = "<id>" exactly once`);
    return found[0];
  };
  assert.equal(
    mirrored[0],
    [
      ...owned('PARITY_REVIEW_ENTRIES'),
      ...owned('ARCHITECTURE_REVIEW_ENTRIES'),
      ...owned('BRANCH_REVIEW_ENTRIES'),
      single('CODE_REVIEW_ENTRY'),
      ...owned('SKEPTIC_REVIEW_ENTRIES'),
      single('RUN_GATES_ENTRY'),
      single('DOCS_ENTRY'),
      single('STATISTICS_ENTRY'),
      single('OBSERVATIONS_ENTRY'),
      single('CLARIFICATION_DIGEST_ENTRY'),
      single('RUN_COMPLETE_ENTRY'),
    ].join(' '),
    `${WATCHER} → PLANNING_DRIVER_REVIEW_ENTRIES mirrors ${LEDGER_RECORDS} → PARITY_REVIEW_ENTRIES, ARCHITECTURE_REVIEW_ENTRIES, ` +
      'BRANCH_REVIEW_ENTRIES, CODE_REVIEW_ENTRY, SKEPTIC_REVIEW_ENTRIES, RUN_GATES_ENTRY, DOCS_ENTRY, STATISTICS_ENTRY, OBSERVATIONS_ENTRY, CLARIFICATION_DIGEST_ENTRY, RUN_COMPLETE_ENTRY; edit both together',
  );
});

/** A task ledger whose first phase is done (P0–P3 closed) and every later entry open. */
const PLANNED_LEDGER = [
  `# Flow progress — ${BRANCH}   (engine: task)`,
  '',
  '## Planning',
  '- [x] P0. Untrusted input screened',
  '- [x] P1. Task plan converged',
  '- [x] P2. UI-test plan converged — or no_ui',
  '- [x] P3. Plans committed & pushed',
  '',
  '## Implementation',
  ...['A', 'A1.5g', 'A1.5f', 'A2g', 'A2f', 'Bg', 'Bm', 'C', 'C2g', 'C2m', 'C2f', 'E', 'G', 'Dd', 'Ds', 'Do', 'Dc', 'D'].map(
    (id) => `- [ ] ${`${id}.`.padEnd(8)} label for ${id}`,
  ),
  '',
].join('\n');

/**
 * A task ledger whose planning (P0–P3) and Phase A (A) are done, whose implemented-branch review,
 * branch review, skeptic review, `E`, `G`, `Dd`, `Ds`, `Do`, `Dc` and `D` entries carry `reviews`'
 * marks (`x`, `-` or ` `, open by default).
 *
 * @param {{ 'A1.5g'?: string, 'A1.5f'?: string, A2g?: string, A2f?: string, Bg?: string, Bm?: string, C?: string, C2g?: string, C2m?: string, C2f?: string, E?: string, G?: string, Dd?: string, Ds?: string, Do?: string, Dc?: string, D?: string }} [reviews]
 */
function phaseADoneLedger(reviews = {}) {
  return [
    `# Flow progress — ${BRANCH}   (engine: task)`,
    '',
    '## Planning',
    '- [x] P0. Untrusted input screened',
    '- [x] P1. Task plan converged',
    '- [x] P2. UI-test plan converged — or no_ui',
    '- [x] P3. Plans committed & pushed',
    '',
    '## Implementation',
    `- [x] ${'A.'.padEnd(8)} label for A`,
    ...['A1.5g', 'A1.5f', 'A2g', 'A2f', 'Bg', 'Bm', 'C', 'C2g', 'C2m', 'C2f', 'E', 'G', 'Dd', 'Ds', 'Do', 'Dc', 'D'].map(
      (id) => `- [${reviews[id] ?? ' '}] ${`${id}.`.padEnd(8)} label for ${id}`,
    ),
    '',
  ].join('\n');
}

/** All four implemented-branch review entries resolved. */
const IMPLEMENTED_REVIEWS_RESOLVED = { 'A1.5g': '-', 'A1.5f': '-', A2g: 'x', A2f: 'x' };

/** Planning, Phase A, the implemented-branch reviews, `Bg`, `Bm`, `C`, `C2g`, `C2m`, `C2f` and `E` resolved. */
const BEFORE_GATES = {
  ...IMPLEMENTED_REVIEWS_RESOLVED,
  Bg: 'x',
  Bm: 'x',
  C: 'x',
  C2g: 'x',
  C2m: 'x',
  C2f: 'x',
  E: 'x',
};

/** Every entry before `D` resolved, `Ds`, `Do` and `Dc` included, and `Dd`; `D` is the one open entry. */
const REVIEWS_DONE_LEDGER = phaseADoneLedger({ ...BEFORE_GATES, G: 'x', Dd: 'x', Ds: 'x', Do: 'x', Dc: 'x' });

/** Every entry the driver takes resolved, `D` included. */
const ALL_DONE_LEDGER = phaseADoneLedger({ ...BEFORE_GATES, G: 'x', Dd: 'x', Ds: 'x', Do: 'x', Dc: 'x', D: 'x' });

/** The id of the first `function` node in the shipped planning graph. */
function functionNodeId() {
  const graph = JSON.parse(readFileSync(join(WORKSPACE_ROOT, GRAPH), 'utf8'));
  const id = Object.entries(graph.nodes).find(([, node]) => node.kind === 'function')?.[0];
  assert.ok(id, `${GRAPH} has no function node`);
  return id;
}

test('every entry resolved on the ledger, D included, and an answered pair the driver raised at a function node waits: the driver is launched', async (t) => {
  const f = await finishedLedgerFixture(t);
  if (f === null) return;
  await f.writeQuestion(
    1,
    `# Questions from the run driver\n\nRaised by: ${functionNodeId()} (script-driven planning)\n\n## Q1 — Retry the push?\n\nRetry the push?\n`,
  );
  await f.writeAnswer(1, 'Yes.\n');
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv', 'engine'], show(f));
});

/** Asserts a run completed with neither driver nor session, one notification and one log line. */
function assertNothingLeft(f) {
  assert.deepEqual(f.calls(), [], show(f));
  assert.equal(f.record().status, 'completed', show(f));
  assert.equal(completedNotices(f).length, 1, `${JSON.stringify(f.notifications())}\n${show(f)}`);
  assert.equal(f.notifications().some((n) => n.event === 'failed'), false, JSON.stringify(f.notifications()));
  assert.equal(watcherLines(f, `nothing is left to do for '${BRANCH}'`).length, 1, show(f));
  assert.equal(existsSync(join(f.dir, WORK_INTERVALS)), false, 'a launch with nothing to do recorded a work interval');
}

for (const [name, options] of [
  ['the driver ready', {}],
  ['no devscene-run-driver', { driverScript: false }],
  ['no plugin records', { layout: 'none' }],
  ['endOfRunChecks []', { endOfRunChecks: [] }],
]) {
  test(`every entry resolved and nothing else pending, ${name}: completed with neither driver nor session`, async (t) => {
    const f = await finishedLedgerFixture(t, options);
    if (f === null) return;
    await f.armPauseResume();
    await f.pass();
    assertNothingLeft(f);
  });
}

test('a finished ledger resumed on an answered park the driver did not raise: completed, and the pair is archived', async (t) => {
  const f = await finishedLedgerFixture(t);
  if (f === null) return;
  await f.writeQuestion(1, PHASE_G_QUESTION);
  await f.writeAnswer(1, 'The typecheck gate.\n');
  await f.seedRecord({ status: 'parked' });
  await f.pass();
  assertNothingLeft(f);
  assert.deepEqual(await f.archived(), ['answer_1.md', 'question_1.md'], show(f));
  assert.equal(f.record().resumed_for_index, '', show(f));
});

test('a finished ledger relaunched while the stall watchdog still holds stall_killing: completed, never left running', async (t) => {
  const f = await finishedLedgerFixture(t);
  if (f === null) return;
  await f.seedRecord({ status: 'running', stall_killing: '1' });
  await f.sourced([SPAWN]);
  assertNothingLeft(f);
});

test('a task ledger with E alone open: not finished, so the driver is launched', async (t) => {
  const f = await finishedLedgerFixture(t);
  if (f === null) return;
  const ledger = ALL_DONE_LEDGER.replace(/^- \[x\] E\./m, '- [ ] E.');
  assert.match(ledger, /^- \[ \] E\./m);
  await writeFile(join(f.dir, LEDGER), ledger, 'utf8');
  await f.armPauseResume();
  await f.pass();
  assert.equal(f.calls()[0]?.kind, 'uv', show(f));
  assert.equal(watcherLines(f, 'nothing is left to do').length, 0, show(f));
});

/** One configured end-of-run check; its scripts are the driver's to run, so none exists here. */
const ONE_CHECK = [{ name: 'format', check: 'tools/check.sh', fix: 'tools/fix.sh' }];
const CHECKS_QUESTION =
  '# Questions from the run driver\n\nRaised by: end-of-run-checks (script-driven planning)\n\n## Q1 — format still fails\n\nRun it again?\n';

/** A {@link pilotFixture} whose ledger has every entry resolved. */
async function finishedLedgerFixture(t, options = {}) {
  const f = await pilotFixture(t, options);
  if (f === null) return null;
  await mkdir(join(f.dir, STATE_DIR, 'flow_progress'), { recursive: true });
  await writeFile(join(f.dir, LEDGER), ALL_DONE_LEDGER, 'utf8');
  return f;
}

/** {@link finishedLedgerFixture} parked on the end-of-run checks' own question, now answered. */
async function answeredChecksParkFixture(t, options) {
  const f = await finishedLedgerFixture(t, options);
  if (f === null) return null;
  await f.writeQuestion(1, CHECKS_QUESTION);
  await f.writeAnswer(1, 'Yes.\n');
  await f.seedRecord({ status: 'parked' });
  return f;
}

const completedNotices = (f) => f.notifications().filter((n) => n.event === 'completed' && n.branch === BRANCH);

test('every entry resolved and a check configured, no answered pair: the driver is launched, and its next: done completes the run with no engine session', async (t) => {
  const f = await finishedLedgerFixture(t, { endOfRunChecks: ONE_CHECK });
  if (f === null) return;
  await f.setDriver({ status: 0, stdout: 'consumed:\nnext: done' });
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'completed', show(f));
});

test('every entry resolved and a check configured, no answered pair: a driver park leaves the run parked, not completed', async (t) => {
  const f = await finishedLedgerFixture(t, { endOfRunChecks: ONE_CHECK });
  if (f === null) return;
  await f.setDriver({ status: 3, stdout: 'stopped: park', files: { [`${CLAR}/question_1.md`]: CHECKS_QUESTION } });
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'parked', show(f));
  assert.deepEqual(completedNotices(f), [], show(f));
});

test('a check configured, its answered park relaunched and stopped: stop: paused / unfinished, never completed, and the next resume calls the driver again and completes', async (t) => {
  const f = await answeredChecksParkFixture(t, { endOfRunChecks: ONE_CHECK });
  if (f === null) return;
  await f.setDriver({ status: 3, stdout: 'stopped: stop' });
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.deepEqual(await f.archived(), ['answer_1.md', 'question_1.md'], show(f));
  assert.equal(f.record().status, 'paused', show(f));
  assert.equal(f.record().pause_reason, 'unfinished', show(f));
  assert.deepEqual(completedNotices(f), [], show(f));
  const paused = f.notifications().filter((n) => n.event === 'paused' && n.branch === BRANCH);
  assert.equal(paused.length, 1, JSON.stringify(f.notifications()));
  assert.ok(paused[0].detail.includes("the end-of-run checks are still owed: the run driver answered 'stopped: stop'"), paused[0].detail);

  await f.setDriver({ status: 0, stdout: 'consumed:\nnext: done' });
  await writeFile(join(f.dir, STATE_DIR, 'RESUME'), '', 'utf8');
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv', 'uv'], show(f));
  assert.equal(f.record().status, 'completed', show(f));
});

test('a check configured, its answered park relaunched and stopped: kill-switch: paused / unfinished, never completed', async (t) => {
  const f = await answeredChecksParkFixture(t, { endOfRunChecks: ONE_CHECK });
  if (f === null) return;
  await f.setDriver({ status: 3, stdout: 'stopped: kill-switch' });
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'paused', show(f));
  assert.equal(f.record().pause_reason, 'unfinished', show(f));
  assert.deepEqual(completedNotices(f), [], show(f));
});

test('no check configured, the same answered park relaunched and stopped: stop: completed from the finished ledger', async (t) => {
  const f = await answeredChecksParkFixture(t);
  if (f === null) return;
  await f.setDriver({ status: 3, stdout: 'stopped: stop' });
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'completed', show(f));
});

for (const [name, reviews] of [
  ['A2g open', {}],
  ['A1.5g and A1.5f skipped, A2g done and A2f open', { 'A1.5g': '-', 'A1.5f': '-', A2g: 'x' }],
]) {
  test(`planning and Phase A done on the ledger, ${name}, no answered pair waits: the driver is launched`, async (t) => {
    const f = await pilotFixture(t);
    if (f === null) return;
    await mkdir(join(f.dir, STATE_DIR, 'flow_progress'), { recursive: true });
    await writeFile(join(f.dir, LEDGER), phaseADoneLedger(reviews), 'utf8');
    await f.armPauseResume();
    await f.pass();
    assert.deepEqual(f.calls().map((c) => c.kind), ['uv', 'engine'], show(f));
    assert.equal(watcherLines(f, `not launching '${BRANCH}': `).length, 0, show(f));
  });
}

test('planning, Phase A and the implemented-branch reviews done on the ledger, no answered pair waits: Bg open launches the driver, and C open with Bg and Bm done launches it too', async (t) => {
  for (const marks of [{}, { Bg: 'x', Bm: 'x' }]) {
    const f = await pilotFixture(t);
    if (f === null) return;
    await mkdir(join(f.dir, STATE_DIR, 'flow_progress'), { recursive: true });
    await writeFile(join(f.dir, LEDGER), phaseADoneLedger({ ...IMPLEMENTED_REVIEWS_RESOLVED, ...marks }), 'utf8');
    await f.armPauseResume();
    await f.pass();
    assert.deepEqual(f.calls().map((c) => c.kind), ['uv', 'engine'], `${JSON.stringify(marks)}\n${show(f)}`);
    assert.equal(watcherLines(f, `not launching '${BRANCH}': `).length, 0, show(f));
  }
});

test('planning, Phase A, the implemented-branch reviews and the branch review done on the ledger, no answered pair waits: C2g open launches the driver, and C2f open with C2g and C2m done launches it too', async (t) => {
  for (const marks of [{}, { C2g: 'x', C2m: 'x' }]) {
    const f = await pilotFixture(t);
    if (f === null) return;
    await mkdir(join(f.dir, STATE_DIR, 'flow_progress'), { recursive: true });
    await writeFile(
      join(f.dir, LEDGER),
      phaseADoneLedger({ ...IMPLEMENTED_REVIEWS_RESOLVED, Bg: 'x', Bm: 'x', C: 'x', ...marks }),
      'utf8',
    );
    await f.armPauseResume();
    await f.pass();
    assert.deepEqual(f.calls().map((c) => c.kind), ['uv', 'engine'], `${JSON.stringify(marks)}\n${show(f)}`);
    assert.equal(watcherLines(f, `not launching '${BRANCH}': `).length, 0, show(f));
  }
});

test('every entry before the Run gates phase resolved, G and every Phase D entry open, no answered pair waits: the driver is launched', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await mkdir(join(f.dir, STATE_DIR, 'flow_progress'), { recursive: true });
  await writeFile(join(f.dir, LEDGER), phaseADoneLedger(BEFORE_GATES), 'utf8');
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv', 'engine'], show(f));
  assert.equal(watcherLines(f, `not launching '${BRANCH}': `).length, 0, show(f));
});

for (const [name, docs] of [
  ['Dd skipped', '-'],
  ['Dd done', 'x'],
]) {
  test(`G done, ${name} and Ds open, no answered pair waits: the driver is launched, then the engine session`, async (t) => {
    const f = await pilotFixture(t);
    if (f === null) return;
    await mkdir(join(f.dir, STATE_DIR, 'flow_progress'), { recursive: true });
    await writeFile(join(f.dir, LEDGER), phaseADoneLedger({ ...BEFORE_GATES, G: 'x', Dd: docs }), 'utf8');
    await f.armPauseResume();
    await f.pass();
    assert.deepEqual(f.calls().map((c) => c.kind), ['uv', 'engine'], show(f));
    assert.equal(watcherLines(f, `not launching '${BRANCH}': `).length, 0, show(f));
  });
}

test('Dd the one open entry, no answered pair waits: the driver is launched, then the engine session', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await mkdir(join(f.dir, STATE_DIR, 'flow_progress'), { recursive: true });
  await writeFile(join(f.dir, LEDGER), phaseADoneLedger({ ...BEFORE_GATES, G: 'x', Ds: 'x', Do: 'x', Dc: 'x', D: 'x' }), 'utf8');
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv', 'engine'], show(f));
  assert.equal(watcherLines(f, `not launching '${BRANCH}': `).length, 0, show(f));
});

test('Ds done and Do open, no answered pair waits: the driver is launched, then the engine session', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await mkdir(join(f.dir, STATE_DIR, 'flow_progress'), { recursive: true });
  await writeFile(join(f.dir, LEDGER), phaseADoneLedger({ ...BEFORE_GATES, G: 'x', Dd: 'x', Ds: 'x' }), 'utf8');
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv', 'engine'], show(f));
  assert.equal(watcherLines(f, `not launching '${BRANCH}': `).length, 0, show(f));
});

test('Do done and Dc open, no answered pair waits: the driver is launched, then the engine session', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await mkdir(join(f.dir, STATE_DIR, 'flow_progress'), { recursive: true });
  await writeFile(join(f.dir, LEDGER), phaseADoneLedger({ ...BEFORE_GATES, G: 'x', Dd: 'x', Ds: 'x', Do: 'x' }), 'utf8');
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv', 'engine'], show(f));
  assert.equal(watcherLines(f, `not launching '${BRANCH}': `).length, 0, show(f));
});

test('Dc done and D open, no answered pair waits: the driver is launched, then the engine session', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await mkdir(join(f.dir, STATE_DIR, 'flow_progress'), { recursive: true });
  await writeFile(join(f.dir, LEDGER), REVIEWS_DONE_LEDGER, 'utf8');
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv', 'engine'], show(f));
  assert.equal(watcherLines(f, `not launching '${BRANCH}': `).length, 0, show(f));
});

test('planning done and Phase A pending on the ledger, no answered pair waits: the driver is launched', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await mkdir(join(f.dir, STATE_DIR, 'flow_progress'), { recursive: true });
  await writeFile(join(f.dir, LEDGER), PLANNED_LEDGER, 'utf8');
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv', 'engine'], show(f));
  assert.equal(watcherLines(f, `not launching '${BRANCH}': `).length, 0, show(f));
});

test('the workspace has no pyproject.toml: refused, naming init --upgrade', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  const py = join(f.scripts, FLOW_HOST_DIRNAME);
  await rm(join(py, 'pyproject.toml'));
  await f.armPauseResume();
  await f.pass();
  assertRefused(
    f,
    `the flow host cannot run ${DRIVER} (no flow host workspace at ${py} (no pyproject.toml)): run npx devscene init --upgrade`,
  );
});

test('no runtime root resolves from the records: refused, naming the plugin install', async (t) => {
  const f = await pilotFixture(t, { layout: 'none' });
  if (f === null) return;
  await f.armPauseResume();
  await f.pass();
  assertRefused(
    f,
    `the plugin's runtime root could not be resolved from the agent runner's records: run claude plugin install ${PLUGIN_KEY}`,
  );
});

test('a job with phases.qa true: one uv call on the contract argv with --remote-skipped qa, then the engine session', async (t) => {
  const f = await pilotFixture(t, { layout: 'directory', qa: true });
  if (f === null) return;
  // The job's `init --plugin-root-entries` lists the runtime root in the base profile.
  const profilePath = join(f.dir, '.claude', 'settings.autonomous.json');
  const profile = JSON.parse(readFileSync(profilePath, 'utf8'));
  profile.permissions.additionalDirectories = [...(profile.permissions.additionalDirectories ?? []), f.plugin];
  await writeFile(profilePath, `${JSON.stringify(profile, null, 2)}\n`, 'utf8');

  const result = await f.job();
  const detail = `${result.stdout}\n${show(f)}`;
  assert.equal(result.status, 0, detail);
  assert.equal(result.stdout.trimEnd().split('\n').at(-1), 'job: completed stop', detail);

  const calls = f.calls();
  assert.deepEqual(calls.map((c) => c.kind), ['uv', 'engine'], detail);
  const [uv, engine] = calls;
  assert.equal(engine.prompt.includes(CLAUSE), false);
  assert.match(engine.prompt, HEADLESS_QA_CLAUSE);
  assert.equal(values(engine.argv, '--add-dir').filter((d) => d === f.plugin).length, 1, engine.argv.join(' '));
  assert.deepEqual(uv.argv, expectedUvArgv(f, engine, { pluginDirAdded: true, remoteSkipped: true }), detail);
  assert.deepEqual(values(uv.argv, '--remote-skipped'), ['qa'], detail);
  assert.deepEqual(uv.env, expectedUvEnv(f));
});

test('a job whose driver pauses after delivering pair 2: pair 2 is archived', async (t) => {
  const f = await pilotFixture(t, { layout: 'directory', qa: true });
  if (f === null) return;
  const profilePath = join(f.dir, '.claude', 'settings.autonomous.json');
  const profile = JSON.parse(readFileSync(profilePath, 'utf8'));
  profile.permissions.additionalDirectories = [...(profile.permissions.additionalDirectories ?? []), f.plugin];
  await writeFile(profilePath, `${JSON.stringify(profile, null, 2)}\n`, 'utf8');
  await writeWriterAndPhaseGPairs(f);
  await f.setDriver(PAUSE_CONSUMED_2);

  const result = await f.job();
  const detail = `${result.stdout}\n${show(f)}`;
  assert.deepEqual(f.calls().slice(0, 1).map((c) => c.kind), ['uv'], detail);
  assert.deepEqual(values(f.calls()[0].argv, '--remote-skipped'), ['qa'], detail);
  assert.deepEqual(await f.archived(), ['answer_2.md', 'question_2.md'], detail);
  assert.equal((await f.topLevel()).includes('question_3.md'), true, detail);
  // The job auto-resumes its self-pause, and the stub stops the same way each time.
  assert.ok(watcherLines(f, PAUSED_CONSUMED).length >= 1, detail);
});

/** A job fixture: the `directory` layout, its runtime root listed in the base profile as the job's `init` lists it. */
async function jobPilotFixture(t, options = {}) {
  const f = await pilotFixture(t, { ...options, layout: 'directory' });
  if (f === null) return null;
  const profilePath = join(f.dir, '.claude', 'settings.autonomous.json');
  const profile = JSON.parse(readFileSync(profilePath, 'utf8'));
  profile.permissions.additionalDirectories = [...(profile.permissions.additionalDirectories ?? []), f.plugin];
  await writeFile(profilePath, `${JSON.stringify(profile, null, 2)}\n`, 'utf8');
  return f;
}

/** The job's `remote_status.json`. */
function remoteStatus(f) {
  return JSON.parse(readFileSync(join(f.dir, STATE_DIR, 'autonomous_logs', 'remote_status.json'), 'utf8'));
}

test('a job with execution.scriptDrivenPlanning absent: the driver is called and no off line is logged', async (t) => {
  const f = await jobPilotFixture(t, { key: null });
  if (f === null) return;
  const config = JSON.parse(readFileSync(join(f.dir, 'devscene.config.json'), 'utf8'));
  assert.equal(config.execution?.scriptDrivenPlanning, undefined);
  const result = await f.job();
  const detail = `${result.stdout}\n${show(f)}`;
  assert.equal(result.status, 0, detail);
  assert.equal(result.stdout.trimEnd().split('\n').at(-1), 'job: completed stop', detail);
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv', 'engine'], detail);
  assert.equal(f.watcherLog().includes('not launching'), false, detail);
});

test('a job whose driver stops on the job budget: paused / deadline / continue, with no paused notification and no auto-resume', async (t) => {
  const f = await jobPilotFixture(t);
  if (f === null) return;
  await f.setDriver(BUDGET_STOP);

  const result = await f.job();
  const detail = `${result.stdout}\n${show(f)}`;
  assert.equal(result.status, 0, detail);
  assert.equal(result.stdout.trimEnd().split('\n').at(-1), 'job: paused continue', detail);
  assert.equal(existsSync(join(f.dir, STATE_DIR, 'PAUSE')), false, detail);
  assert.equal(remoteStatus(f).pause_reason, 'deadline', detail);
  assert.equal(remoteStatus(f).decision, 'continue', detail);
  assert.equal(f.notifications().some((n) => n.event === 'paused'), false, `${JSON.stringify(f.notifications())}\n${detail}`);
  assert.equal(watcherLines(f, 'job: auto-resume').length, 0, detail);
  assert.equal(watcherLines(f, `run '${BRANCH}' paused (PAUSE honored, reason deadline)`).length, 1, detail);
});

test('a job whose user pause lands before the driver stops on the job budget: paused / user / stop', async (t) => {
  const f = await jobPilotFixture(t);
  if (f === null) return;
  await f.setDriver({ ...BUDGET_STOP, waitFor: `${STATE_DIR}/PAUSE`, waitMs: scaleBound(30_000) });
  const start = Math.floor(Date.now() / 1000) - 10;
  const createdAt = new Date((start + 5) * 1000).toISOString().replace(/\.\d{3}Z$/, 'Z');

  const result = await f.job({
    HARNESS_JOB_STARTED_EPOCH: String(start),
    STUB_RUN_LIST: JSON.stringify([{ databaseId: 99, displayTitle: `devscene pause ${BRANCH}`, status: 'completed', createdAt }]),
  });
  const detail = `${result.stdout}\n${show(f)}`;
  assert.equal(result.status, 0, detail);
  assert.equal(result.stdout.trimEnd().split('\n').at(-1), 'job: paused stop', detail);
  assert.equal(watcherLines(f, `dropped PAUSE (reason user)`).length, 1, detail);
  assert.equal(remoteStatus(f).pause_reason, 'user', detail);
  assert.equal(remoteStatus(f).decision, 'stop', detail);
});

const ROUND = { engine: 'user_review' };
/** The hand-off of the test fixes to the session: `R0` to `RU` ticked, `R4` open, `RG` open and the first entry the session runs. */
const ROUND_HANDOFF = {
  status: 0,
  stdout: 'consumed:\nnext: RG',
  files: { [LEDGER]: roundLedger(['R4', 'RG', 'R5d', 'R5s', 'R5o', 'R5c', 'R5']) },
};
/** The hand-off after the driver's Run gates and branch statistics: `R0` to `R5s` ticked, `R5o` the first entry the session runs. */
const ROUND_GATES_PASSED_HANDOFF = {
  status: 0,
  stdout: 'consumed:\nnext: R5o',
  files: { [LEDGER]: roundLedger(['R5o', 'R5c', 'R5']) },
};
const ROUND_HANDOFF_CLAUSE =
  `${ROUND_STARTED}: its review file check, ledger, prompt-injection screen, working tree check, fix plan, fixes and UI-test plan update are done. ` +
  "Go to the command's step 7, start at the ledger's first open entry and repeat none of them; where RG is open, run Phase G from G.0. ";
/** {@link BUDGET_STOP} on a round, whose pause record names the round's entry. */
const ROUND_BUDGET_STOP = {
  ...BUDGET_STOP,
  files: {
    ...BUDGET_STOP.files,
    [`${STATE_DIR}/PAUSE_PROGRESS.md`]: `\n## ${PAUSE_TS} — ${BRANCH} paused (script-driven planning)\n- phase: R1\n- next step: R1\n`,
  },
};
const RESUME_CLAUSE = 'This is a RESUME: every question file of this park has been answered.';
const PAUSE_CLAUSE = 'This is a RESUME from a PAUSE: ';

/** A round-1 user-review ledger whose entries are `[x]`, but for those `open` names. */
function roundLedger(open = []) {
  return [
    `# Flow progress — ${BRANCH}   (engine: user_review, round 1)`,
    '',
    ...['R0', 'R1', 'R2', 'R3', 'RU', 'R4', 'RG', 'R5d', 'R5s', 'R5o', 'R5c', 'R5'].map((id) => `- [${open.includes(id) ? ' ' : 'x'}] ${id}. label for ${id}`),
    '',
  ].join('\n');
}

async function writeRoundLedger(f, open) {
  await mkdir(join(f.dir, STATE_DIR, 'flow_progress'), { recursive: true });
  await writeFile(join(f.dir, LEDGER), roundLedger(open), 'utf8');
}

test('a local round: one driver call with --engine user_review and --remote-skipped qa, then one session told the round has started', async (t) => {
  const f = await pilotFixture(t, { ...ROUND, qa: true });
  if (f === null) return;
  await f.setDriver(ROUND_HANDOFF);
  await f.armPauseResume();
  await f.pass();
  const calls = f.calls();
  assert.deepEqual(calls.map((c) => c.kind), ['uv', 'engine'], show(f));
  const [uv, engine] = calls;
  assert.deepEqual(uv.argv, expectedUvArgv(f, engine, { engineKind: 'user_review', remoteSkipped: true }), show(f));
  assert.deepEqual(uv.env, expectedUvEnv(f));
  assert.ok(engine.prompt.includes(ROUND_HANDOFF_CLAUSE), engine.prompt);
  assert.ok(engine.prompt.includes(PAUSE_CLAUSE), engine.prompt);
  assert.match(engine.prompt, HEADLESS_QA_CLAUSE);
  assert.equal(f.record().status, 'completed', show(f));
});

test('a round handed off at next: R5o over a ticked R5s: one session told the round and its Run gates have run', async (t) => {
  const f = await pilotFixture(t, ROUND);
  if (f === null) return;
  await f.setDriver(ROUND_GATES_PASSED_HANDOFF);
  await f.armPauseResume();
  await f.pass();
  const calls = f.calls();
  assert.deepEqual(calls.map((c) => c.kind), ['uv', 'engine'], show(f));
  assert.equal(calls.filter((c) => c.kind === 'engine').length, 1, show(f));
  assert.ok(calls[1].prompt.includes(ROUND_HANDOFF_CLAUSE), calls[1].prompt);
  assert.equal(f.record().status, 'completed', show(f));
});

test('a round with phases.qa on, handed off: the session is told to skip the QA run and is not asked for the UI-test plan update', async (t) => {
  const f = await pilotFixture(t, { ...ROUND, qa: true });
  if (f === null) return;
  await f.setDriver(ROUND_HANDOFF);
  await f.armPauseResume();
  await f.pass();
  const calls = f.calls();
  assert.deepEqual(calls.map((c) => c.kind), ['uv', 'engine'], show(f));
  assert.ok(calls[1].prompt.includes(ROUND_HANDOFF_QA_SCOPE), calls[1].prompt);
  assert.equal(calls[1].prompt.includes('still update the UI-test plan'), false, calls[1].prompt);
});

test('a job round: one driver call with --engine user_review and --remote-skipped qa, then one session told the round has started', async (t) => {
  const f = await jobPilotFixture(t, { ...ROUND, qa: true });
  if (f === null) return;
  await f.setDriver(ROUND_HANDOFF);
  const result = await f.job();
  const detail = `${result.stdout}\n${show(f)}`;
  assert.equal(result.status, 0, detail);
  assert.equal(result.stdout.trimEnd().split('\n').at(-1), 'job: completed stop', detail);
  const calls = f.calls();
  assert.deepEqual(calls.map((c) => c.kind), ['uv', 'engine'], detail);
  const [uv, engine] = calls;
  assert.deepEqual(
    uv.argv,
    expectedUvArgv(f, engine, { engineKind: 'user_review', pluginDirAdded: true, remoteSkipped: true }),
    detail,
  );
  assert.ok(engine.prompt.includes(ROUND_HANDOFF_CLAUSE), engine.prompt);
  assert.equal(engine.prompt.includes(PAUSE_CLAUSE), false, engine.prompt);
});

test('a round handed off at next: done launches no engine session', async (t) => {
  const f = await pilotFixture(t, ROUND);
  if (f === null) return;
  await f.setDriver({ status: 0, stdout: 'consumed:\nnext: done', files: { [LEDGER]: roundLedger() } });
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'completed', show(f));
});

test('a round whose driver stops undelivered: the run pauses and its one paused notification names the round start, fix planning, fixes, UI-test plan update and Run gates', async (t) => {
  const f = await pilotFixture(t, ROUND);
  if (f === null) return;
  await f.setDriver({ status: 3, stdout: 'stopped: undelivered', files: { [`${STATE_DIR}/PAUSE_ACK`]: '' } });
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'paused', show(f));
  const paused = f.notifications().filter((n) => n.event === 'paused' && n.branch === BRANCH);
  assert.equal(paused.length, 1, `${JSON.stringify(f.notifications())}\n${show(f)}`);
  assert.ok(paused[0].detail.startsWith(ROUND_UNDELIVERED_DETAIL), `${paused[0].detail}\n${show(f)}`);
});

test('a round whose driver stops on the job budget: the local run pauses and its one paused notification names the remaining time', async (t) => {
  const f = await pilotFixture(t, ROUND);
  if (f === null) return;
  await f.setDriver(ROUND_BUDGET_STOP);
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'paused', show(f));
  const paused = f.notifications().filter((n) => n.event === 'paused' && n.branch === BRANCH);
  assert.equal(paused.length, 1, `${JSON.stringify(f.notifications())}\n${show(f)}`);
  assert.ok(paused[0].detail.startsWith(BUDGET_DETAIL), `${paused[0].detail}\n${show(f)}`);
});

test('a job round whose driver stops on the job budget: paused / deadline / continue, and the next job calls the driver again and completes', async (t) => {
  const f = await jobPilotFixture(t, ROUND);
  if (f === null) return;
  await f.setDriver(ROUND_BUDGET_STOP);
  const stopped = await f.job();
  const detail = `${stopped.stdout}\n${show(f)}`;
  assert.equal(stopped.status, 0, detail);
  assert.equal(stopped.stdout.trimEnd().split('\n').at(-1), 'job: paused continue', detail);
  assert.equal(remoteStatus(f).pause_reason, 'deadline', detail);
  assert.equal(remoteStatus(f).decision, 'continue', detail);
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], detail);

  await f.setDriver(ROUND_HANDOFF);
  const continued = await f.job({}, 'pause');
  const after = `${continued.stdout}\n${show(f)}`;
  assert.equal(continued.status, 0, after);
  assert.equal(continued.stdout.trimEnd().split('\n').at(-1), 'job: completed stop', after);
  const calls = f.calls();
  assert.deepEqual(calls.map((c) => c.kind), ['uv', 'uv', 'engine'], after);
  assert.deepEqual(values(calls[1].argv, '--engine'), ['user_review'], after);
  assert.ok(calls[2].prompt.includes(ROUND_HANDOFF_CLAUSE), calls[2].prompt);
  assert.ok(calls[2].prompt.includes(PAUSE_CLAUSE), calls[2].prompt);
});

test('a round whose driver parks holding pair 1: no session, and pair 1 stays at the top level', async (t) => {
  const f = await pilotFixture(t, ROUND);
  if (f === null) return;
  await f.writeQuestion(1, WRITER_QUESTION);
  await f.writeAnswer(1, 'Use `fixture.storage`.\n');
  await f.seedRecord({ status: 'parked', ...ROUND });
  await f.setDriver({
    status: 3,
    stdout: 'stopped: park\nheld: 1',
    files: { [`${CLAR}/question_2.md`]: '# Questions from the run driver\n\n## Q1 — The working tree is modified\n\nCommit it?\n' },
  });
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.deepEqual(await f.archived(), [], show(f));
  assert.deepEqual(await f.topLevel(), ['answer_1.md', 'question_1.md', 'question_2.md'], show(f));
  assert.equal(f.record().status, 'parked', show(f));
});

test('a started round resumed on the engine session\'s own answered park: the driver is called again, and the session gets the pair and no resume clause', async (t) => {
  const f = await pilotFixture(t, ROUND);
  if (f === null) return;
  await writeRoundLedger(f, ['RG', 'R5d', 'R5s', 'R5o', 'R5c', 'R5']);
  await f.writeQuestion(1, PHASE_G_QUESTION);
  await f.writeAnswer(1, 'The typecheck gate.\n');
  await f.seedRecord({ status: 'parked', ...ROUND });
  await f.setDriver({ status: 0, stdout: 'consumed:\nnext: RG' });
  await f.pass();
  const calls = f.calls();
  assert.deepEqual(calls.map((c) => c.kind), ['uv', 'engine'], show(f));
  assert.ok(calls[1].prompt.includes(`${ROUND_STARTED}: `), calls[1].prompt);
  assert.equal(calls[1].prompt.includes(RESUME_CLAUSE), false, calls[1].prompt);
  assert.deepEqual(calls[1].topLevel, ['answer_1.md', 'question_1.md'], show(f));
  assert.equal(f.record().status, 'completed', show(f));
});

test('a finished round is still ready: its resume calls the driver', async (t) => {
  const f = await pilotFixture(t, ROUND);
  if (f === null) return;
  await writeRoundLedger(f);
  await f.setDriver({ status: 0, stdout: 'consumed:\nnext: done' });
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(watcherLines(f, `not launching '${BRANCH}': `).length, 0, show(f));
});

test('a finished round with a check configured, its driver stopped: stop: paused / unfinished, never completed, and the next resume calls the driver again and completes', async (t) => {
  const f = await pilotFixture(t, { ...ROUND, endOfRunChecks: ONE_CHECK });
  if (f === null) return;
  await writeRoundLedger(f);
  await f.setDriver({ status: 3, stdout: 'stopped: stop' });
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'paused', show(f));
  assert.equal(f.record().pause_reason, 'unfinished', show(f));
  assert.deepEqual(completedNotices(f), [], show(f));
  const paused = f.notifications().filter((n) => n.event === 'paused' && n.branch === BRANCH);
  assert.equal(paused.length, 1, JSON.stringify(f.notifications()));
  assert.ok(paused[0].detail.includes("the end-of-run checks are still owed: the run driver answered 'stopped: stop'"), paused[0].detail);

  await f.setDriver({ status: 0, stdout: 'consumed:\nnext: done' });
  await writeFile(join(f.dir, STATE_DIR, 'RESUME'), '', 'utf8');
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv', 'uv'], show(f));
  assert.equal(f.record().status, 'completed', show(f));
});

test('a finished round with a check configured, its driver stopped: kill-switch: paused / unfinished, never completed', async (t) => {
  const f = await pilotFixture(t, { ...ROUND, endOfRunChecks: ONE_CHECK });
  if (f === null) return;
  await writeRoundLedger(f);
  await f.setDriver({ status: 3, stdout: 'stopped: kill-switch' });
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'paused', show(f));
  assert.equal(f.record().pause_reason, 'unfinished', show(f));
  assert.deepEqual(completedNotices(f), [], show(f));
});

test('a finished round with no check configured, its driver stopped: stop: completed from the finished ledger', async (t) => {
  const f = await pilotFixture(t, ROUND);
  if (f === null) return;
  await writeRoundLedger(f);
  await f.setDriver({ status: 3, stdout: 'stopped: stop' });
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'completed', show(f));
});

test("a finished round with a check configured, its driver parked on the checks' own question: parked, never completed", async (t) => {
  const f = await pilotFixture(t, { ...ROUND, endOfRunChecks: ONE_CHECK });
  if (f === null) return;
  await writeRoundLedger(f);
  await f.setDriver({ status: 3, stdout: 'stopped: park', files: { [`${CLAR}/question_1.md`]: CHECKS_QUESTION } });
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'parked', show(f));
  assert.deepEqual(completedNotices(f), [], show(f));
});

test('a round with R5 open, whose driver closes it and hands off next: done: completed with no engine session', async (t) => {
  const f = await pilotFixture(t, ROUND);
  if (f === null) return;
  await writeRoundLedger(f, ['R5']);
  await f.setDriver({ status: 0, stdout: 'consumed:\nnext: done', files: { [LEDGER]: roundLedger() } });
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'completed', show(f));
});

test('a round with a check configured, handed off at next: R5d to a session that finishes the ledger: completed with one session', async (t) => {
  const f = await pilotFixture(t, { ...ROUND, endOfRunChecks: ONE_CHECK });
  if (f === null) return;
  await f.setDriver({
    status: 0,
    stdout: 'consumed:\nnext: R5d',
    files: { [LEDGER]: roundLedger(['R5d', 'R5s', 'R5o', 'R5c', 'R5']) },
  });
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv', 'engine'], show(f));
  assert.equal(f.record().status, 'completed', show(f));
});

const DOCS = { engine: 'docs' };
/** The driver's finished docs run: every entry ticked and every end-of-run check passed. */
const DOCS_HANDOFF = { status: 0, stdout: 'consumed:\nnext: done', files: { [CHECKLIST]: DOCS_CHECKLIST_DONE } };

/**
 * The driver call of a docs launch. No engine session follows it, so the session flags after the
 * agent CLI are checked against the directories they must add instead of a session's own argv.
 */
function assertDocsDriverCall(f, uv, { pluginDirAdded = false } = {}, detail = show(f)) {
  const owed = expectedUvArgv(f, { argv: [] }, { engineKind: 'docs', pluginDirAdded });
  assert.deepEqual(uv.argv.slice(0, owed.length), owed, detail);
  assert.equal(uv.argv.includes('--remote-skipped'), false, detail);
  const flags = uv.argv.slice(owed.length);
  assert.equal(values(flags, '--settings').length, 1, detail);
  assert.deepEqual(values(flags, '--add-dir').slice(0, 2), [f.dir, join(f.dir, STATE_DIR)], detail);
  assert.equal(values(flags, '--add-dir').includes(f.plugin), pluginDirAdded, detail);
  assert.equal(flags.includes('-p'), false, detail);
}

test('a docs run resumed from a pause, with phases.qa on: one driver call with --engine docs and no --remote-skipped, completed with no session', async (t) => {
  const f = await pilotFixture(t, { ...DOCS, qa: true });
  if (f === null) return;
  await f.setDriver(DOCS_HANDOFF);
  await f.armPauseResume();
  await f.pass();
  const calls = f.calls();
  assert.deepEqual(calls.map((c) => c.kind), ['uv'], show(f));
  assertDocsDriverCall(f, calls[0]);
  assert.deepEqual(calls[0].env, expectedUvEnv(f));
  assert.equal(watcherLines(f, `planning driver handed off '${BRANCH}' at done`).length, 1, show(f));
  assert.equal(f.record().status, 'completed', show(f));
});

test('a docs run answered from a park: the driver is called again, its consumed pair is archived, and the run completes with no session', async (t) => {
  const f = await pilotFixture(t, DOCS);
  if (f === null) return;
  await f.writeQuestion(1, '# Questions from the run driver\n\nRaised by: screen_review (script-driven planning)\n\n## Q1 — Is the checklist safe?\n\nGo on?\n');
  await f.writeAnswer(1, 'Yes.\n');
  await f.seedRecord({ status: 'parked', ...DOCS });
  await f.setDriver({ ...DOCS_HANDOFF, stdout: 'consumed: 1\nnext: done' });
  await f.pass();
  const calls = f.calls();
  assert.deepEqual(calls.map((c) => c.kind), ['uv'], show(f));
  assert.deepEqual(values(calls[0].argv, '--engine'), ['docs'], show(f));
  assert.deepEqual(await f.archived(), ['answer_1.md', 'question_1.md'], show(f));
  assert.equal(f.record().status, 'completed', show(f));
});

test('a docs run whose driver answers next: checklist: failed, with no session and nothing archived', async (t) => {
  const f = await pilotFixture(t, DOCS);
  if (f === null) return;
  // A lone answer written during the drive: a question beside it would classify the run parked, and
  // a pair on disk at launch is archived by classify_run_exit whatever the driver answered.
  await f.setDriver({
    status: 0,
    stdout: 'consumed: 1\nnext: checklist',
    files: { [CHECKLIST]: DOCS_CHECKLIST_DONE, [`${CLAR}/answer_1.md`]: 'Yes.\n' },
  });
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'failed', show(f));
  assert.deepEqual(await f.archived(), [], show(f));
  assert.deepEqual(await f.topLevel(), ['answer_1.md'], show(f));
  assert.equal(watcherLines(f, `planning driver failed for '${BRANCH}' (${DRIVER} exit 0)`).length, 1, show(f));
  assert.equal(watcherLines(f, `planning driver handed off '${BRANCH}'`).length, 0, show(f));
});

test('a docs run is ready whatever a ledger on its branch holds: a finished task ledger does not turn the driver off', async (t) => {
  const f = await finishedLedgerFixture(t, DOCS);
  if (f === null) return;
  await f.setDriver(DOCS_HANDOFF);
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(watcherLines(f, `not launching '${BRANCH}': `).length, 0, show(f));
  assert.equal(f.record().status, 'completed', show(f));
});

/**
 * A paused docs run whose run copy, `f.copy`, is a clone beside the main checkout, `phases.docs`
 * being `main` in the main checkout and `copy` in the clone, and a RESUME in the clone.
 */
async function docsCopyFixture(t, { main, copy }) {
  const f = await pilotFixture(t, { ...DOCS, docs: copy });
  if (f === null) return null;
  f.copy = `${f.stateHome}-run-copy`;
  await runGit(f.dir, ['clone', '--quiet', f.dir, f.copy]);
  const configPath = join(f.dir, 'devscene.config.json');
  const config = JSON.parse(readFileSync(configPath, 'utf8'));
  config.phases.docs = main;
  await writeFile(configPath, `${JSON.stringify(config, null, 2)}\n`, 'utf8');
  await f.seedRecord({ status: 'paused', ...DOCS, worktree: f.copy });
  await writeFile(join(f.copy, STATE_DIR, 'RESUME'), '', 'utf8');
  return f;
}

for (const [name, phases, reason] of [
  [
    'both files',
    { main: false, copy: false },
    (main, copy) =>
      `phases.docs is not true in '${main}' or in '${copy}': set it to true in both, and commit the second change on the run's branch '${BRANCH}'`,
  ],
  ['only the main checkout', { main: false, copy: true }, (main) => `phases.docs is not true in '${main}': set it to true there`],
  [
    'only the run copy',
    { main: true, copy: false },
    (main, copy) => `phases.docs is not true in '${copy}': set it to true there and commit the change on the run's branch '${BRANCH}'`,
  ],
]) {
  test(`a docs run with phases.docs off in ${name}: refused, naming exactly what is off`, async (t) => {
    const f = await docsCopyFixture(t, phases);
    if (f === null) return;
    await f.pass();
    assertRefused(f, reason(join(f.dir, 'devscene.config.json'), join(f.copy, 'devscene.config.json')));
  });
}

test("a docs run whose run copy's devscene.config.json is unreadable: refused, naming that file", async (t) => {
  const f = await docsCopyFixture(t, { main: true, copy: true });
  if (f === null) return;
  await writeFile(join(f.copy, 'devscene.config.json'), 'x\n', 'utf8');
  await f.pass();
  assertRefused(
    f,
    `'${f.copy}/devscene.config.json' could not be read: repair that file and commit the change on the run's branch '${BRANCH}'`,
  );
});

test("phases.docs true in both files: ready, and the main checkout's configuration is still the one loaded", async (t) => {
  const f = await docsCopyFixture(t, { main: true, copy: true });
  if (f === null) return;
  const result = await f.sourced([
    'rc=0',
    `planning_driver_ready "$branch" '${f.copy}' "$state" docs || rc=$?`,
    'echo "$rc|$PLANNING_DRIVER_REFUSAL|$HR_CFG_ROOT"',
  ]);
  assert.equal(result.stdout.trimEnd(), `0||${f.dir}`, result.stderr);
});

test('a docs job with phases.docs off: refused, naming its one file once and the default branch', async (t) => {
  const f = await jobPilotFixture(t, { ...DOCS, docs: false });
  if (f === null) return;
  const result = await f.job();
  const detail = `${result.stdout}\n${show(f)}`;
  assert.equal(result.stdout.trimEnd().split('\n').at(-1), 'job: failed stop', detail);
  const reason = `phases.docs is not true in '${f.dir}/devscene.config.json': set it to true on the default branch, which a new run's branch is cut from`;
  assertRefused(f, reason, detail, '');
  assert.equal(remoteStatus(f).detail, `not launched: ${reason}`, detail);
});

test('a docs run whose driver exits 2: no engine session, the run is failed, and the log names the exit', async (t) => {
  const f = await pilotFixture(t, DOCS);
  if (f === null) return;
  await f.setDriver({ status: 2, stdout: '' });
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'failed', show(f));
  assert.equal(watcherLines(f, `planning driver failed for '${BRANCH}' (${DRIVER} exit 2)`).length, 1, show(f));
});

test('a docs run whose driver stops undelivered: the run pauses and its one paused notification names the docs run', async (t) => {
  const f = await pilotFixture(t, DOCS);
  if (f === null) return;
  await f.setDriver({ status: 3, stdout: 'stopped: undelivered', files: { [`${STATE_DIR}/PAUSE_ACK`]: '' } });
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'paused', show(f));
  const paused = f.notifications().filter((n) => n.event === 'paused' && n.branch === BRANCH);
  assert.equal(paused.length, 1, `${JSON.stringify(f.notifications())}\n${show(f)}`);
  assert.ok(paused[0].detail.startsWith(DOCS_UNDELIVERED_DETAIL), `${paused[0].detail}\n${show(f)}`);
});

/** The driver's stop over {@link DOCS_CHECKLIST}, whose `second-panel` it could not write or commit. */
const DOCS_UNFINISHED_STOP = { status: 3, stdout: 'stopped: unfinished' };
const DOCS_LEFT_OPEN = 'the run driver left an entry open (checklist 1/3); the run log names the entry and the cause';
const DOCS_LEFT_OPEN_LOG = `run '${BRANCH}' paused (unfinished) — ${DOCS_LEFT_OPEN}; resume with /devscene:branch-resume ${BRANCH}`;
const SESSION_ENDED = /the session (?:exited 0|ended) before its ledger finished/;

test('a docs run whose driver stops unfinished over an open checklist: paused / unfinished with no session, one notification naming the driver, and its resume calls the driver first and completes', async (t) => {
  const f = await pilotFixture(t, DOCS);
  if (f === null) return;
  await f.setDriver(DOCS_UNFINISHED_STOP);
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'paused', show(f));
  assert.equal(f.record().pause_reason, 'unfinished', show(f));
  assert.equal(watcherLines(f, DOCS_LEFT_OPEN_LOG).length, 1, show(f));
  assert.doesNotMatch(f.watcherLog(), SESSION_ENDED);
  assert.deepEqual(completedNotices(f), [], show(f));
  const paused = f.notifications().filter((n) => n.event === 'paused' && n.branch === BRANCH);
  assert.equal(paused.length, 1, `${JSON.stringify(f.notifications())}\n${show(f)}`);
  assert.ok(
    paused[0].detail.includes(`${DOCS_LEFT_OPEN} — run /devscene:branch-resume ${BRANCH} to continue from the checklist`),
    paused[0].detail,
  );

  await f.setDriver(DOCS_HANDOFF);
  await writeFile(join(f.dir, STATE_DIR, 'RESUME'), '', 'utf8');
  await f.pass();
  const calls = f.calls();
  assert.deepEqual(calls.map((c) => c.kind), ['uv', 'uv'], show(f));
  assert.deepEqual(values(calls[1].argv, '--engine'), ['docs'], show(f));
  assert.equal(f.record().status, 'completed', show(f));
});

test('a docs run whose driver stops: stop over an open checklist keeps the session text', async (t) => {
  const f = await pilotFixture(t, DOCS);
  if (f === null) return;
  await f.setDriver({ status: 3, stdout: 'stopped: stop' });
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().pause_reason, 'unfinished', show(f));
  assert.match(f.watcherLog(), SESSION_ENDED);
  assert.equal(f.watcherLog().includes(DOCS_LEFT_OPEN), false, show(f));
});

test('a docs job whose driver stops unfinished over an open checklist: the bounded relaunch calls the driver again, then the job stops paused / unfinished with no session', async (t) => {
  const f = await jobPilotFixture(t, DOCS);
  if (f === null) return;
  await f.setDriver(DOCS_UNFINISHED_STOP);
  const result = await f.job({ REMOTE_AUTO_RESUME_MAX: '1' });
  const detail = `${result.stdout}\n${show(f)}`;
  assert.equal(result.status, 0, detail);
  assert.equal(result.stdout.trimEnd().split('\n').at(-1), 'job: paused stop', detail);
  const calls = f.calls();
  assert.deepEqual(calls.map((c) => c.kind), ['uv', 'uv'], detail);
  assert.deepEqual(values(calls[1].argv, '--engine'), ['docs'], detail);
  assert.equal(watcherLines(f, `job: auto-resume 1/1 of '${BRANCH}' after an unfinished session`).length, 1, detail);
  assert.equal(watcherLines(f, DOCS_LEFT_OPEN_LOG).length, 2, detail);
  assert.equal(remoteStatus(f).status, 'paused', detail);
  assert.equal(remoteStatus(f).pause_reason, 'unfinished', detail);
  const paused = f.notifications().filter((n) => n.event === 'paused' && n.branch === BRANCH);
  assert.equal(paused.length, 1, `${JSON.stringify(f.notifications())}\n${detail}`);
});

/** One pass resuming a docs run whose checklist on disk reads as finished; null when the fixture skipped. */
async function finishedChecklistPass(t, options, driver) {
  const f = await pilotFixture(t, { ...DOCS, ...options });
  if (f === null) return null;
  await writeFile(join(f.dir, CHECKLIST), DOCS_CHECKLIST_DONE, 'utf8');
  if (driver !== undefined) await f.setDriver(driver);
  await f.armPauseResume();
  await f.pass();
  return f;
}

const CHECKS_OWED = 'the end-of-run checks are still owed';
const CLOSING_STEPS_OWED = "the run's closing steps are still owed";

/** One pass over a finished checklist whose driver stopped on `kind` before its closing steps. */
async function assertClosingStepsOwed(t, options, kind) {
  const f = await finishedChecklistPass(t, options, { status: 3, stdout: `stopped: ${kind}` });
  if (f === null) return null;
  const owed = `${CLOSING_STEPS_OWED}: the run driver answered 'stopped: ${kind}'`;
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'paused', show(f));
  assert.equal(f.record().pause_reason, 'unfinished', show(f));
  assert.deepEqual(completedNotices(f), [], show(f));
  assert.equal(watcherLines(f, `run '${BRANCH}' paused (unfinished) — `).length, 1, show(f));
  assert.ok(watcherLines(f, `run '${BRANCH}' paused (unfinished) — `)[0].includes(owed), show(f));
  assert.equal(f.watcherLog().includes(CHECKS_OWED), false, show(f));
  const paused = f.notifications().filter((n) => n.event === 'paused' && n.branch === BRANCH);
  assert.equal(paused.length, 1, `${JSON.stringify(f.notifications())}\n${show(f)}`);
  assert.ok(paused[0].detail.includes(owed), paused[0].detail);
  return f;
}

for (const kind of ['stop', 'kill-switch']) {
  test(`a finished docs checklist with a check configured, its driver stopped: ${kind}: paused / unfinished on its closing steps, never completed`, async (t) => {
    await assertClosingStepsOwed(t, { endOfRunChecks: ONE_CHECK }, kind);
  });
}

test('a finished docs checklist with no check configured, its driver stopped: stop: paused / unfinished on its closing steps, and its resume calls the driver again and completes', async (t) => {
  const f = await assertClosingStepsOwed(t, {}, 'stop');
  if (f === null) return;
  await f.setDriver(DOCS_HANDOFF);
  await writeFile(join(f.dir, STATE_DIR, 'RESUME'), '', 'utf8');
  await f.pass();
  const calls = f.calls();
  assert.deepEqual(calls.map((c) => c.kind), ['uv', 'uv'], show(f));
  assert.deepEqual(values(calls[1].argv, '--engine'), ['docs'], show(f));
  assert.equal(f.record().status, 'completed', show(f));
});

test('a finished docs checklist with no check configured, its driver stopped: kill-switch: paused / unfinished on its closing steps, never completed', async (t) => {
  await assertClosingStepsOwed(t, {}, 'kill-switch');
});

test('a docs job whose driver stops: stop over a finished checklist with no check configured: the bounded relaunch calls the driver again, then the job stops paused / unfinished', async (t) => {
  const f = await jobPilotFixture(t, DOCS);
  if (f === null) return;
  await f.setDriver({ status: 3, stdout: 'stopped: stop', files: { [CHECKLIST]: DOCS_CHECKLIST_DONE } });
  const result = await f.job({ REMOTE_AUTO_RESUME_MAX: '1' });
  const detail = `${result.stdout}\n${show(f)}`;
  assert.equal(result.status, 0, detail);
  assert.equal(result.stdout.trimEnd().split('\n').at(-1), 'job: paused stop', detail);
  const calls = f.calls();
  assert.deepEqual(calls.map((c) => c.kind), ['uv', 'uv'], detail);
  assert.deepEqual(values(calls[1].argv, '--engine'), ['docs'], detail);
  assert.equal(watcherLines(f, `job: auto-resume 1/1 of '${BRANCH}' after an unfinished session`).length, 1, detail);
  assert.equal(watcherLines(f, `${CLOSING_STEPS_OWED}: the run driver answered 'stopped: stop'`).length, 2, detail);
  assert.equal(remoteStatus(f).status, 'paused', detail);
  assert.equal(remoteStatus(f).pause_reason, 'unfinished', detail);
});

const DOCS_TICK_UNPROVEN =
  "the run driver answered 'stopped: unfinished' although the checklist on disk reads as finished; the run log names the cause";

for (const [name, options] of [
  ['a check configured', { endOfRunChecks: ONE_CHECK }],
  ['no check configured', {}],
]) {
  test(`a finished docs checklist with ${name}, its driver stopped: unfinished: paused / unfinished with no session, the log and one notification naming the driver's answer`, async (t) => {
    const f = await finishedChecklistPass(t, options, DOCS_UNFINISHED_STOP);
    if (f === null) return;
    assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
    assert.equal(f.record().status, 'paused', show(f));
    assert.equal(f.record().pause_reason, 'unfinished', show(f));
    assert.deepEqual(completedNotices(f), [], show(f));
    assert.equal(watcherLines(f, `run '${BRANCH}' paused (unfinished) — ${DOCS_TICK_UNPROVEN}; `).length, 1, show(f));
    const paused = f.notifications().filter((n) => n.event === 'paused' && n.branch === BRANCH);
    assert.equal(paused.length, 1, `${JSON.stringify(f.notifications())}\n${show(f)}`);
    assert.ok(
      paused[0].detail.includes(`${DOCS_TICK_UNPROVEN} — run /devscene:branch-resume ${BRANCH} to continue`),
      paused[0].detail,
    );
    for (const text of [f.watcherLog(), paused[0].detail]) {
      assert.equal(text.includes(CHECKS_OWED), false, text);
      assert.equal(text.includes(CLOSING_STEPS_OWED), false, text);
      assert.equal(text.includes('left an entry open'), false, text);
      assert.doesNotMatch(text, SESSION_ENDED);
    }
  });
}

test('a finished docs checklist with a check configured and no devscene-run-driver: refused, never completed', async (t) => {
  const f = await finishedChecklistPass(t, { driverScript: false, endOfRunChecks: ONE_CHECK });
  if (f === null) return;
  assertRefused(f, driverScriptMissing(f));
});

test('a docs run whose driver parks with its question on disk: parked, with no session', async (t) => {
  const f = await pilotFixture(t, DOCS);
  if (f === null) return;
  await f.setDriver({
    status: 3,
    stdout: 'stopped: park',
    files: { [`${CLAR}/question_1.md`]: '# Questions from the run driver\n\n## Q1 — Is the checklist safe?\n\nGo on?\n' },
  });
  await f.armPauseResume();
  await f.pass();
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], show(f));
  assert.equal(f.record().status, 'parked', show(f));
  assert.deepEqual(completedNotices(f), [], show(f));
});

test('a docs job: one driver call with --engine docs, completed with no session', async (t) => {
  const f = await jobPilotFixture(t, DOCS);
  if (f === null) return;
  await f.setDriver(DOCS_HANDOFF);
  const result = await f.job();
  const detail = `${result.stdout}\n${show(f)}`;
  assert.equal(result.status, 0, detail);
  assert.equal(result.stdout.trimEnd().split('\n').at(-1), 'job: completed stop', detail);
  const calls = f.calls();
  assert.deepEqual(calls.map((c) => c.kind), ['uv'], detail);
  assertDocsDriverCall(f, calls[0], { pluginDirAdded: true }, detail);
});

test('a docs job whose driver pauses: paused with no session, and a job resumed with pause calls the driver again and completes', async (t) => {
  const f = await jobPilotFixture(t, DOCS);
  if (f === null) return;
  await f.setDriver({
    status: 3,
    stdout: 'stopped: pause',
    files: {
      [`${STATE_DIR}/PAUSE_ACK`]: `${PAUSE_TS}\n`,
      [`${STATE_DIR}/PAUSE_PROGRESS.md`]: `\n## ${PAUSE_TS} — ${BRANCH} paused (script-driven planning)\n- phase: setup\n- next step: call 1\n`,
    },
  });
  // No automatic resume, so the pause outlives the job.
  const paused = await f.job({ REMOTE_AUTO_RESUME_MAX: '0' });
  const detail = `${paused.stdout}\n${show(f)}`;
  assert.equal(paused.status, 0, detail);
  assert.equal(paused.stdout.trimEnd().split('\n').at(-1), 'job: paused stop', detail);
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], detail);

  await f.setDriver(DOCS_HANDOFF);
  const resumed = await f.job({}, 'pause');
  const after = `${resumed.stdout}\n${show(f)}`;
  assert.equal(resumed.status, 0, after);
  assert.equal(resumed.stdout.trimEnd().split('\n').at(-1), 'job: completed stop', after);
  const calls = f.calls();
  assert.deepEqual(calls.map((c) => c.kind), ['uv', 'uv'], after);
  assert.deepEqual(values(calls[1].argv, '--engine'), ['docs'], after);
});

test('a docs job whose driver exits 2: failed, with no session', async (t) => {
  const f = await jobPilotFixture(t, DOCS);
  if (f === null) return;
  await f.setDriver({ status: 2, stdout: '' });
  const result = await f.job({ REMOTE_AUTO_RESUME_MAX: '0' });
  const detail = `${result.stdout}\n${show(f)}`;
  assert.equal(result.status, 0, detail);
  assert.equal(result.stdout.trimEnd().split('\n').at(-1), 'job: failed stop', detail);
  assert.deepEqual(f.calls().map((c) => c.kind), ['uv'], detail);
});

test("the round-started literal is the one the user-review command reads", () => {
  const command = readFileSync(join(WORKSPACE_ROOT, 'plugin', ROUND_COMMAND), 'utf8');
  assert.ok(command.includes(`\`${ROUND_STARTED}\``), `plugin/${ROUND_COMMAND} does not name ${ROUND_STARTED}`);
});

test('on a placeholder host a launch records the plugin directory .mcp.json in the manifest', async (t) => {
  const f = await pilotFixture(t);
  if (f === null) return;
  await f.armPauseResume();
  const env = { XDG_STATE_HOME: f.stateHome };
  await f.pass({ env, placeholderHost: true });
  const manifest = await f.manifestFile(env);
  assert.ok(existsSync(manifest), `no manifest at ${manifest}:\n${show(f)}`);
  const lines = readFileSync(manifest, 'utf8').split('\n');
  assert.ok(lines.includes(`${f.plugin}/.mcp.json`), `${lines.join('\n')}\n${show(f)}`);
});

/** Asserts a task launch refused over a ledger it cannot use: nothing ran, and no resume is offered. */
function assertLedgerRefused(f, what, detail = show(f)) {
  const reason = `'${f.dir}/${LEDGER}' is ${what}: drop the task prompt again under a branch name no earlier run used`;
  assert.deepEqual(f.calls(), [], detail);
  assert.equal(f.record().status, 'failed', detail);
  assert.equal(f.record().launch_refused, '', detail);
  const failed = f.notifications().filter((n) => n.event === 'failed' && n.branch === BRANCH);
  assert.deepEqual(failed.map((n) => n.detail), [`not launched: ${reason}`], detail);
  assert.deepEqual(completedNotices(f), [], detail);
}

const EARLIER_LEDGER = "an earlier run's ledger with no open entry";
const ROUND_LEDGER = "a user-review round's ledger, which a task run cannot continue";

for (const [name, ledger, what] of [
  ['a finished task ledger', ALL_DONE_LEDGER, EARLIER_LEDGER],
  ['a finished task ledger from before Dd, Ds, Do and Dc', ALL_DONE_LEDGER.replace(/^- \[x\] D[dsoc]\..*\n/gm, ''), EARLIER_LEDGER],
  ['a finished user-review ledger', roundLedger(), ROUND_LEDGER],
]) {
  test(`a new task launch over ${name}: refused, never completed`, async (t) => {
    const f = await finishedLedgerFixture(t);
    if (f === null) return;
    await writeFile(join(f.dir, LEDGER), ledger, 'utf8');
    await f.sourced(['launch_run "$branch" "$dir" "$log" "$engine"']);
    assertLedgerRefused(f, what);
  });
}

test('a task run resumed over a user-review ledger: refused', async (t) => {
  const f = await finishedLedgerFixture(t);
  if (f === null) return;
  await writeRoundLedger(f);
  await f.armPauseResume();
  await f.pass();
  assertLedgerRefused(f, ROUND_LEDGER);
});

test('a new task job over a finished task ledger: refused, stopped as failed and never relaunched', async (t) => {
  const f = await jobPilotFixture(t);
  if (f === null) return;
  await mkdir(join(f.dir, STATE_DIR, 'flow_progress'), { recursive: true });
  await writeFile(join(f.dir, LEDGER), ALL_DONE_LEDGER, 'utf8');
  const result = await f.job();
  const detail = `${result.stdout}\n${show(f)}`;
  assert.equal(result.stdout.trimEnd().split('\n').at(-1), 'job: failed stop', detail);
  assertLedgerRefused(f, EARLIER_LEDGER, detail);
  assert.equal(f.watcherLog().includes('auto-resume'), false, detail);
});
