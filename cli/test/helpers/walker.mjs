/**
 * The driver the flow-walker suites share: the `flow-walker.sh` that `init` writes, called one
 * literal command at a time against a fixture repository, with its stdout parsed into the ordered
 * `key: value` pairs its OUTPUT contract fixes.
 *
 * **The rule this module exists to enforce: the walker under test is the copy `init` shipped into
 * the fixture, never the template in this checkout.** A case that ran the template would pass on a
 * walker `init` had failed to write, or had written somewhere else.
 *
 * That copy hands off to the Python command `devscene-flow-walker`, which runs the sources `init`
 * copied into the fixture's `<scriptsDir>/python/` from this build's `dist/python/` — staged from
 * this checkout's `devscene-flow-host/` and `graphscene/` — so a case tests this branch's Python,
 * not main's. The one thing a fixture borrows is the environment: {@link linkWalkerEnv} makes the
 * fixture's environment directory a symbolic link to this checkout's provisioned one, and
 * {@link walkerUnavailable} skips a case on a host where that environment was never built.
 *
 * `node --test test` loads this file as a test file of its own, so nothing here runs at import time.
 *
 * Every round gate's findings file — its `PASS` as well as its `FAIL` — is planted **before** the
 * verdict it stands for is fed, because the walker reads the round number, each reviewer's
 * `arg.iteration` and each gate's `FAIL` count from the folders' real contents.
 *
 * A step's `node` is passed as `--node`, which the walker requires while a round's set of gates is
 * pending. `runConcurrently` issues a step list's calls at once — still against the copy `init`
 * shipped into the fixture, as the rule above requires — and `blocksOf` splits one action into its
 * `action:`-headed blocks.
 */

import assert from 'node:assert/strict';
import { accessSync, constants as fsConstants, existsSync, lstatSync, mkdirSync, readFileSync, symlinkSync } from 'node:fs';
import { mkdir, writeFile } from 'node:fs/promises';
import { delimiter, dirname, join } from 'node:path';

import { flowHostEnvDir } from '../../dist/flowHost/layout.js';
import { ENV_MARKER_FILE, flowHostProvisionInvocation } from '../../dist/flowHost/provision.js';
import { createFixture, INIT_SCRIPTS_DIR, runBash, runCli, WORKSPACE_ROOT } from './fixture.mjs';

const WALKER_PATH = `${INIT_SCRIPTS_DIR}/flow-walker.sh`;
const FLOW = 'task_plan_writing';

/**
 * The fixture's own copy of the format-5 graph the walker loads — the one a mutation check edits,
 * never the template.
 */
export const WALKER_GRAPH_PATH = `${INIT_SCRIPTS_DIR}/flows/${FLOW}.graph.json`;

/** The command the hand-off runs, under the environment's `bin/`. */
const WALKER_COMMAND = 'devscene-flow-walker';

const CONFIG_PATH = 'devscene.config.json';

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

function onPath(name) {
  for (const entry of (process.env.PATH ?? '').split(delimiter)) {
    if (entry === '') continue;
    try {
      accessSync(join(entry, name), fsConstants.X_OK);
      return true;
    } catch {
      // Not here; keep looking.
    }
  }
  return false;
}

/**
 * The reason a walker case cannot run on this host, or `false`: the walker faults without `bash`
 * or `jq`, and the hand-off refuses without `uv` or this checkout's provisioned environment, which
 * {@link linkWalkerEnv} lends every fixture. Each is a statement about the host, not the walker.
 */
export function walkerUnavailable() {
  for (const tool of ['bash', 'jq', 'uv']) {
    if (!onPath(tool)) return `${tool} does not resolve on this process's PATH, so ${WALKER_PATH} cannot be driven here`;
  }
  const config = readConfig(WORKSPACE_ROOT);
  const env = join(WORKSPACE_ROOT, flowHostEnvDir(config));
  const remedy = `run \`${flowHostProvisionInvocation(config)}\` from ${WORKSPACE_ROOT}, outside the sandbox`;
  const marker = join(env, ENV_MARKER_FILE);
  if (!existsSync(marker)) return `${marker} is absent, so ${WALKER_PATH} has no environment to hand off to: ${remedy}`;
  const command = join(env, 'bin', WALKER_COMMAND);
  try {
    accessSync(command, fsConstants.X_OK);
  } catch {
    return `${command} is not executable, so ${WALKER_PATH} has no command to hand off to: ${remedy}`;
  }
  return false;
}

/**
 * Make `<dir>/<flowHostEnvDir>` a symbolic link to this checkout's provisioned environment, each
 * path built from its own repository's configuration. Creates the parent when `init` left none,
 * and replaces nothing already there.
 *
 * @param {string} dir
 */
export function linkWalkerEnv(dir) {
  const link = join(dir, flowHostEnvDir(readConfig(dir)));
  try {
    lstatSync(link);
    return;
  } catch {
    // Nothing there; link it.
  }
  mkdirSync(dirname(link), { recursive: true });
  symlinkSync(join(WORKSPACE_ROOT, flowHostEnvDir(readConfig(WORKSPACE_ROOT))), link);
}

function readConfig(dir) {
  return JSON.parse(readFileSync(join(dir, CONFIG_PATH), 'utf8'));
}

/** The configured `stateDir`, without its trailing slash. */
export function stateDirOf(dir) {
  return readConfig(dir).stateDir.replace(/\/+$/, '');
}

/**
 * A fixture `init` has wired, with `phases.parity` and `phases.qa` set as given.
 *
 * @param {{ parity: boolean, qa: boolean, branch?: string }} options
 * @returns {Promise<{ dir: string, branch: string, cleanup: () => Promise<void> }>}
 */
export async function walkerFixture({ parity, qa, branch = 'feat_x' }) {
  const { dir, cleanup } = await createFixture({ files: nodeProjectFiles() });
  const init = await runCli(dir, ['init']);
  if (init.status !== 0) {
    await cleanup();
    assert.fail(`init exited ${init.status}\n${init.stdout}\n${init.stderr}`);
  }
  const config = readConfig(dir);
  config.phases = { ...(config.phases ?? {}), parity, qa };
  await writeFile(join(dir, CONFIG_PATH), `${JSON.stringify(config, null, 2)}\n`, 'utf8');
  linkWalkerEnv(dir);
  return { dir, branch, cleanup };
}

/** Stdout's `key: value` lines as ordered pairs, split at the first `: `. */
function parseAction(stdout) {
  return stdout
    .split('\n')
    .filter((line) => line !== '')
    .map((line) => {
      const at = line.indexOf(': ');
      return at === -1 ? [line, ''] : [line.slice(0, at), line.slice(at + 2)];
    });
}

/**
 * One walker call from the fixture root, exactly as an orchestrator issues it.
 *
 * @param {string} dir
 * @param {readonly string[]} args the subcommand and its flags.
 */
export async function walk(dir, args) {
  const { status, stdout, stderr } = await runBash(dir, [WALKER_PATH, ...args]);
  return { status, stdout, stderr, action: parseAction(stdout) };
}

/**
 * A `## Must Fix` section holding one entry, with both required fields unless `lacking` names one.
 *
 * @param {'Class' | 'Failure'} [lacking]
 * @returns {string}
 */
export function mustFixSection(lacking) {
  const lines = ['## Must Fix', '1. **fixture finding**'];
  if (lacking !== 'Class') lines.push('   **Class:** Wrong build');
  if (lacking !== 'Failure') lines.push('   **Failure:** If the writer follows the plan, then the build fails.');
  return `${lines.join('\n')}\n`;
}

async function writeReview(dir, folder, n, verdict, section) {
  const relative = `${stateDirOf(dir)}/${folder}/review_${n}.md`;
  await mkdir(join(dir, dirname(relative)), { recursive: true });
  await writeFile(join(dir, relative), `# review ${n}\nverdict: ${verdict}\nreview_mode: full\n${section}`, 'utf8');
  return relative;
}

/**
 * Write the round file `review_<n>.md` a reviewer leaves behind, in the shape
 * `plugin/instructions/plan_review_rounds.md` → `## The round file` fixes. A `FAIL` carries a valid
 * `## Must Fix` entry, because the walker's round-file check refuses a `FAIL` without one.
 *
 * @param {string} dir
 * @param {string} folder the findings folder under `stateDir`, branch segment included.
 * @param {number} n
 * @param {'PASS' | 'FAIL'} [verdict]
 * @returns {Promise<string>} the file's repo-relative path — the `findings_file` the reviewer returns.
 */
export async function plantReview(dir, folder, n, verdict = 'FAIL') {
  return writeReview(dir, folder, n, verdict, verdict === 'FAIL' ? mustFixSection() : '');
}

/**
 * Write a `verdict: FAIL` round file whose one `## Must Fix` entry omits a required field.
 *
 * @param {string} dir
 * @param {string} folder the findings folder under `stateDir`, branch segment included.
 * @param {number} n
 * @param {'Class' | 'Failure'} lacking
 * @returns {Promise<string>} the file's repo-relative path, as `plantReview` returns it.
 */
export async function plantMalformedReview(dir, folder, n, lacking) {
  return writeReview(dir, folder, n, 'FAIL', mustFixSection(lacking));
}

/**
 * Write a flow-progress ledger carrying the `## Run mode` block
 * `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates` fixes, its `phases:`
 * line read off the fixture's configuration as that template requires.
 *
 * `legacySkipped` models a ledger written before the run mode was removed: its `Source:` line and
 * `- skipped: <legacySkipped>` follow the heading. `seededP2` models that ledger's `P2`, seeded
 * `[-]` by a run-mode `qa` skip, in a `## Planning` section.
 *
 * @param {string} dir
 * @param {string} branch
 * @param {{ legacySkipped?: string, seededP2?: boolean }} [options]
 */
export async function plantLedger(dir, branch, { legacySkipped, seededP2 } = {}) {
  const stateDir = stateDirOf(dir);
  const phases = readConfig(dir).phases ?? {};
  const flag = (name) => (phases[name] === true ? 'true' : 'false');
  const relative = `${stateDir}/flow_progress/${branch}_progress.md`;
  const lines = [`# Flow progress — ${branch}   (engine: task)`, '', '## Run mode'];
  if (legacySkipped !== undefined) {
    lines.push(
      `Source: ${stateDir}/task_prompts/${branch}_task_prompt.md → \`### Run mode\``,
      `- skipped: ${legacySkipped}`,
    );
  }
  lines.push(`- phases: parity=${flag('parity')}, qa=${flag('qa')}, docs=${flag('docs')}`, '- remote-skipped: none');
  if (seededP2) {
    lines.push(
      '',
      '## Planning',
      '- [ ] P1. Task plan converged (business_parity + architecture + task-plan-reviewer all PASS)',
      '- [-] P2. UI-test plan converged (ui-tests-plan-reviewer PASS) — or no_ui',
      '- [ ] P3. Plans committed & pushed (story index + per-task dir + UI-test plan)',
    );
  }
  lines.push('');
  await mkdir(join(dir, dirname(relative)), { recursive: true });
  await writeFile(join(dir, relative), lines.join('\n'), 'utf8');
}

/**
 * A step is `{ start: true }` or `{ outcome }`; a step carrying `node` passes it as
 * `--node <node>` before `--outcome`. A `PASS` or `FAIL` step carries `review: [folder, n, verdict?]`,
 * planted first — with `verdict` defaulting to the step's own outcome — and passed as `--findings`.
 *
 * @typedef {{ start?: boolean, entry?: string, node?: string, outcome?: string, review?: [string, number, ('PASS' | 'FAIL')?] }} WalkerStep
 */

/**
 * One step's argument vector, its findings file planted on the way.
 *
 * @param {string} dir
 * @param {WalkerStep} step
 * @param {{ branch: string }} options
 */
async function stepArgs(dir, step, { branch }) {
  const args = ['start'];
  if (!step.start) {
    args[0] = 'next';
    if (step.node !== undefined) args.push('--node', step.node);
    args.push('--outcome', step.outcome);
  }
  args.push('--flow', FLOW, '--branch', branch);
  if (step.entry !== undefined) args.push('--entry', step.entry);
  if (step.review !== undefined) {
    const [folder, n, verdict = step.outcome === 'PASS' ? 'PASS' : 'FAIL'] = step.review;
    args.push('--findings', await plantReview(dir, `${folder}/${branch}`, n, verdict));
  }
  return args;
}

/**
 * Drive a scripted sequence and return every action, refusing on the first non-zero exit.
 *
 * @param {string} dir
 * @param {ReadonlyArray<WalkerStep>} steps
 * @param {{ branch?: string }} [options]
 * @returns {Promise<Array<Array<[string, string]>>>}
 */
export async function run(dir, steps, { branch = 'feat_x' } = {}) {
  const actions = [];
  for (const step of steps) {
    const args = await stepArgs(dir, step, { branch });
    const result = await walk(dir, args);
    assert.equal(result.status, 0, `\`${args.join(' ')}\` exited ${result.status}\n${result.stdout}\n${result.stderr}`);
    actions.push(result.action);
  }
  return actions;
}

/**
 * Issue every step's call at once: each step's file is planted first, then every `next` starts
 * before any has finished. Asserts no status — which call won the lock is the caller's question.
 *
 * @param {string} dir
 * @param {ReadonlyArray<WalkerStep>} steps
 * @param {{ branch?: string }} [options]
 * @returns {Promise<Array<{ status: number, stdout: string, stderr: string, action: Array<[string, string]> }>>}
 *   one result per step, in step order.
 */
export async function runConcurrently(dir, steps, { branch = 'feat_x' } = {}) {
  const argv = [];
  for (const step of steps) argv.push(await stepArgs(dir, step, { branch }));
  return Promise.all(argv.map((args) => walk(dir, args)));
}

/**
 * One parsed action split at each `action` pair, every block opening with its own.
 *
 * @param {ReadonlyArray<[string, string]>} action
 * @returns {Array<Array<[string, string]>>}
 */
export function blocksOf(action) {
  const blocks = [];
  for (const pair of action) {
    if (pair[0] === 'action' || blocks.length === 0) blocks.push([]);
    blocks.at(-1).push(pair);
  }
  return blocks;
}

/**
 * The encoding `urllib.parse.quote(branch, safe="")` produces: `A-Za-z0-9_.-~` kept, every other
 * UTF-8 byte as uppercase `%XX`.
 */
function encodeBranch(branch) {
  let out = '';
  for (const byte of Buffer.from(branch, 'utf8')) {
    const ch = String.fromCharCode(byte);
    out += /[A-Za-z0-9_.~-]/.test(ch) ? ch : `%${byte.toString(16).toUpperCase().padStart(2, '0')}`;
  }
  return out;
}

/**
 * The planning flow's walk file for one branch, at
 * `<stateDir>/.flow_walker_state/<flow>/<percent-encoded branch>.json`, for a
 * refusal asserted on the bytes on disk
 * (`devscene-flow-host/src/devscene_flow_host/host/store.py` → `walk_state_path`).
 *
 * @param {string} dir
 * @param {string} [branch]
 */
export function walkerStatePath(dir, branch = 'feat_x') {
  return join(dir, stateDirOf(dir), '.flow_walker_state', FLOW, `${encodeBranch(branch)}.json`);
}

export { FLOW as WALKER_FLOW };
