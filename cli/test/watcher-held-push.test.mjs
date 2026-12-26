/**
 * The written watcher over a run whose unpushed commits change a workflow file: its own analytics
 * push, the exit classification and the next launch, with the real `push-branch.sh` and a throwaway
 * bare origin.
 *
 * **The rule this suite enforces: after the run driver stops cleanly, a held push neither fails the
 * run nor leaves a push-refusal record, and no stop lets a run whose commits are held end as
 * `completed`.** Such a stop over a finished ledger is `paused` / `unfinished`, and its resume calls
 * the driver again, even when the held commits were pushed by hand first. What the hold does not cover stays as it was: a credential, and a plain hand-off,
 * are still refused and end the run `failed`. Every case is graded on the registry status, the record
 * directory (pending and `handled/`) and the bare remote's ref.
 *
 * Not covered here: job mode, where the watcher pushes nothing (`watcher-remote-job.test.mjs`), and
 * the hold itself (`push-branch-hold.test.mjs`).
 *
 * `run-analytics.sh` is a stub writing a new record on every call, so every pass commits and pushes.
 * The driver is a `uv` stub playing one answer, as in `watcher-planning-driver.test.mjs`; no case
 * runs Python. The run works in the main checkout itself (`helpers/watcher.mjs` → `seedRecord`).
 */

import assert from 'node:assert/strict';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { chmod, copyFile, mkdir, mkdtemp, realpath, rm, unlink, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import test from 'node:test';

import { INIT_SCRIPTS_DIR, WORKSPACE_ROOT, runBash, runGit } from './helpers/fixture.mjs';
import { scaleBound } from './helpers/timing.mjs';
import { createWatcherFixture, finishedLedgerBody } from './helpers/watcher.mjs';

const BRANCH = 'feat_x';
const STATE_DIR = 'devscene';
const WORKFLOW = '.github/workflows/x.yml';
const NO_HOOKS = ['-c', 'core.hooksPath=/dev/null'];
const PASS_TIMEOUT_MS = scaleBound(180_000);
const PLUGIN_FILES = [
  '.claude-plugin/plugin.json',
  'instructions/task_plan_writing_instructions_core.md',
  'instructions/plan_orchestration_instructions_core.md',
];
const DRIVER_QUESTION =
  '# Questions from the run driver\n\nRaised by: end-of-run-checks (script-driven planning)\n\n## Q1 — Go on?\n\nGo on?\n';
const HELD_DETAIL = "commits that change a workflow file are not pushed: the run driver answered 'stopped: stop'";
const PUSH_WARNING = `WARNING: push-branch.sh did not bring origin/${BRANCH} to '${BRANCH}' after the run-analytics commit`;
const TOKEN = 'github_pat_heldpush0001';

const PARK = {
  status: 3,
  stdout: 'stopped: park',
  files: { [`${STATE_DIR}/clarifications/${BRANCH}/question_1.md`]: DRIVER_QUESTION },
};
const PAUSE = { status: 3, stdout: 'stopped: pause', files: { [`${STATE_DIR}/PAUSE_ACK`]: '2026-12-05T00:00:00Z\n' } };
const STOP = { status: 3, stdout: 'stopped: stop' };
const DONE = { status: 0, stdout: 'consumed:\nnext: done' };

/** A `uv` recording each `run` call and playing `mode.json`; argv[2] is its own directory. */
const UV_STUB_SOURCE = String.raw`
import { appendFileSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';

const dir = process.argv[2];
if (process.argv[3] !== 'run') process.exit(0);
appendFileSync(join(dir, 'calls.log'), 'driver\n');
const driver = JSON.parse(readFileSync(join(dir, 'mode.json'), 'utf8'));
for (const [rel, text] of Object.entries(driver.files ?? {})) {
  mkdirSync(dirname(join(process.cwd(), rel)), { recursive: true });
  writeFileSync(join(process.cwd(), rel), text);
}
process.stdout.write(driver.stdout + '\n');
process.exit(driver.status);
`;

/** `run-analytics.sh <stream> <branch> --repo <copy> …`: a record no earlier call wrote. */
const ANALYTICS_STUB = [
  '#!/usr/bin/env bash',
  `out="$4/${STATE_DIR}/run_analytics/$2"`,
  'mkdir -p "$out"',
  'printf \'{"calls":"%s x"}\\n\' "$(cat "$out/run-analytics.json" 2>/dev/null | tr -dc x)" > "$out/run-analytics.json"',
  '',
].join('\n');

/**
 * A watcher fixture on `feat_x`, already pushed once, with a resolvable plugin, the driver stubbed
 * and one unpushed commit adding `path` with `content`.
 *
 * @param {import('node:test').TestContext} t
 * @param {{ path?: string, content?: string }} [options]
 */
async function heldFixture(t, { path = WORKFLOW, content = 'name: x\n' } = {}) {
  const root = await realpath(await mkdtemp(join(tmpdir(), 'watcher-held-push-')));
  t.after(() => rm(root, { recursive: true, force: true }));
  const stubDir = join(root, 'stub');
  const uvBin = join(root, 'uv-bin');
  await mkdir(stubDir);
  await mkdir(uvBin);

  const f = await createWatcherFixture(t, { branch: BRANCH, pathPrefix: uvBin });
  if (f === null) return null;
  const { dir } = f;
  const scripts = join(dir, INIT_SCRIPTS_DIR);

  await writeFile(join(scripts, 'run-analytics.sh'), ANALYTICS_STUB, 'utf8');
  await chmod(join(scripts, 'run-analytics.sh'), 0o755);
  await writeFile(join(stubDir, 'uv-stub.mjs'), UV_STUB_SOURCE, 'utf8');
  await writeFile(
    join(uvBin, 'uv'),
    `#!/usr/bin/env bash\nexec '${process.execPath}' '${join(stubDir, 'uv-stub.mjs')}' '${stubDir}' "$@"\n`,
    { mode: 0o755 },
  );

  // The fixture's environment is a link to this checkout's real one; the planted one replaces it.
  const venv = join(scripts, 'python', '.venv');
  await unlink(venv);
  await mkdir(join(venv, 'bin'), { recursive: true });
  await writeFile(join(venv, 'pyvenv.cfg'), 'home = /nonexistent\n', 'utf8');
  await writeFile(join(venv, 'bin', 'devscene-run-driver'), '#!/usr/bin/env bash\nexit 99\n', { mode: 0o755 });

  const plugin = join(root, 'plugin');
  for (const file of PLUGIN_FILES) {
    await mkdir(dirname(join(plugin, file)), { recursive: true });
    await copyFile(join(WORKSPACE_ROOT, 'plugin', file), join(plugin, file));
  }
  const claudeHome = join(root, 'claude-home');
  await mkdir(join(claudeHome, 'plugins'), { recursive: true });
  await writeFile(
    join(claudeHome, 'plugins', 'installed_plugins.json'),
    JSON.stringify({ version: 2, plugins: { 'devscene@devscene': [{ scope: 'user', installPath: plugin }] } }),
    'utf8',
  );

  await runGit(dir, ['checkout', '--quiet', '-b', BRANCH]);
  await runGit(dir, ['add', '--', 'devscene.config.json']);
  await runGit(dir, [...NO_HOOKS, 'commit', '--quiet', '-m', 'fixture: seed']);
  await runGit(dir, [...NO_HOOKS, 'push', '--quiet', '--set-upstream', 'origin', BRANCH]);
  await mkdir(dirname(join(dir, path)), { recursive: true });
  await writeFile(join(dir, path), content, 'utf8');
  await runGit(dir, ['add', '--', path]);
  await runGit(dir, [...NO_HOOKS, 'commit', '--quiet', '-m', `add ${path}`]);

  const refusals = join(dir, '.git', 'harness-push-refusals');
  const refusalNames = (at) => (existsSync(at) ? readdirSync(at).filter((name) => name.endsWith('.refusal')) : []);
  const callsPath = join(stubDir, 'calls.log');
  return {
    ...f,
    setDriver: (driver) => writeFile(join(stubDir, 'mode.json'), JSON.stringify(driver), 'utf8'),
    driverCalls: () => (existsSync(callsPath) ? readFileSync(callsPath, 'utf8').split('\n').filter(Boolean).length : 0),
    pending: () => refusalNames(refusals),
    handled: () => refusalNames(join(refusals, 'handled')),
    head: async () => (await runGit(dir, ['rev-parse', `refs/heads/${BRANCH}`])).stdout.trim(),
    originTip: async () => (await runGit(`${dir}-origin.git`, ['rev-parse', `refs/heads/${BRANCH}`])).stdout.trim(),
    resume: () => writeFile(join(dir, STATE_DIR, 'RESUME'), '', 'utf8'),
    /** A finished task ledger and the driver's own park, answered: the next pass calls the driver. */
    async armAnsweredPark() {
      const wrote = await runBash(dir, ['-c', finishedLedgerBody(BRANCH)]);
      assert.equal(wrote.status, 0, wrote.stderr);
      await f.writeQuestion(1, DRIVER_QUESTION);
      await f.writeAnswer(1, 'Yes.\n');
      await f.seedRecord({ status: 'parked' });
    },
    pass: (env = {}) =>
      f.tick(
        {
          CLAUDE_CONFIG_DIR: claudeHome,
          PUSH_RETRY_DELAY_SECS: '0',
          GH_TOKEN: '',
          GITHUB_TOKEN: '',
          HARNESS_PR_TOKEN: '',
          DEVSCENE_GIT_TOKEN: '',
          GITHUB_ACTIONS: '',
          ...env,
        },
        { timeoutMs: PASS_TIMEOUT_MS },
      ),
  };
}

function show(f) {
  const runLog = join(f.dir, STATE_DIR, 'autonomous_logs', `${BRANCH}.log`);
  return [
    `--- record\n${JSON.stringify(f.record())}`,
    `--- notifications\n${JSON.stringify(f.notifications())}`,
    `--- watcher log\n${f.watcherLog()}`,
    `--- run log\n${existsSync(runLog) ? readFileSync(runLog, 'utf8') : ''}`,
  ].join('\n');
}

const events = (f, event) => f.notifications().filter((n) => n.event === event && n.branch === BRANCH);

/** The analytics push ran and was held: a new commit, the remote at `before`, no record, no failure. */
async function assertHeld(f, before, headBefore) {
  assert.notEqual(await f.head(), headBefore, `no analytics commit, so nothing was pushed\n${show(f)}`);
  assert.ok(f.watcherLog().includes(PUSH_WARNING), show(f));
  assert.equal(await f.originTip(), before, show(f));
  assert.deepEqual([f.pending(), f.handled()], [[], []], show(f));
  assert.deepEqual(events(f, 'failed'), [], show(f));
}

/** The push was refused: the remote at `before`, one handled record, and the run `failed` over `reason`. */
async function assertRefused(f, before, reason) {
  assert.equal(f.record().status, 'failed', show(f));
  assert.equal(await f.originTip(), before, show(f));
  assert.deepEqual([f.pending().length, f.handled().length], [0, 1], show(f));
  const failed = events(f, 'failed');
  assert.equal(failed.length, 1, show(f));
  assert.match(failed[0].detail, reason);
}

for (const [driver, status] of [
  [PARK, 'parked'],
  [PAUSE, 'paused'],
]) {
  test(`${driver.stdout} over an unpushed workflow commit: ${status}, the push held with no record`, async (t) => {
    const f = await heldFixture(t);
    if (f === null) return;
    const [before, headBefore] = [await f.originTip(), await f.head()];
    await f.setDriver(driver);
    await f.seedRecord({ status: 'paused' });
    await f.resume();
    await f.pass();
    assert.equal(f.driverCalls(), 1, show(f));
    assert.equal(f.record().status, status, show(f));
    await assertHeld(f, before, headBefore);
  });
}

test('stopped: stop over a finished ledger and an unpushed workflow commit: paused / unfinished, and the resume calls the driver again', async (t) => {
  const f = await heldFixture(t);
  if (f === null) return;
  const [before, headBefore] = [await f.originTip(), await f.head()];
  await f.setDriver(STOP);
  await f.armAnsweredPark();
  await f.pass();
  assert.equal(f.driverCalls(), 1, show(f));
  assert.equal(f.record().status, 'paused', show(f));
  assert.equal(f.record().pause_reason, 'unfinished', show(f));
  assert.ok(
    f.watcherLog().split('\n').some((l) => l.includes('paused (unfinished)') && l.includes(HELD_DETAIL)),
    show(f),
  );
  assert.deepEqual(events(f, 'completed'), [], show(f));
  await assertHeld(f, before, headBefore);

  // No answered park is left, so only the held push makes the driver ready.
  assert.deepEqual(await f.topLevel(), [], show(f));
  const headResumed = await f.head();
  await f.resume();
  await f.pass();
  assert.equal(f.driverCalls(), 2, show(f));
  assert.deepEqual(f.prompts(), [], `an agent session was started, and the stubbed run driver starts none\n${show(f)}`);
  assert.equal(f.record().status, 'paused', show(f));
  await assertHeld(f, before, headResumed);
});

for (const [kind, driver] of [
  ['stop', STOP],
  ['pause', { ...PAUSE, stdout: 'stopped: pause\nconsumed: 1' }],
]) {
  test(`stopped: ${kind} over a finished ledger, then the held commits pushed by hand: the resume calls the driver again, no other agent session, completed`, async (t) => {
    const f = await heldFixture(t);
    if (f === null) return;
    await f.setDriver(driver);
    await f.armAnsweredPark();
    await f.pass();
    assert.equal(f.driverCalls(), 1, show(f));
    assert.equal(f.record().status, 'paused', show(f));

    // The push moves the main checkout's remote-tracking ref, so hr_push_held no longer answers held.
    await runGit(f.dir, [...NO_HOOKS, 'push', '--quiet', 'origin', BRANCH]);
    assert.equal(await f.originTip(), await f.head(), show(f));
    await f.setDriver(DONE);
    await f.resume();
    await f.pass();
    assert.equal(f.driverCalls(), 2, show(f));
    assert.deepEqual(f.prompts(), [], `an agent session was started, and the stubbed run driver starts none\n${show(f)}`);
    assert.equal(f.record().status, 'completed', show(f));
    assert.deepEqual([f.pending(), f.handled()], [[], []], show(f));
  });
}

test('stopped: stop over a finished ledger with no workflow commit: completed, and the branch is pushed', async (t) => {
  const f = await heldFixture(t, { path: 'ordinary.txt', content: 'ordinary\n' });
  if (f === null) return;
  await f.setDriver(STOP);
  await f.armAnsweredPark();
  await f.pass();
  assert.equal(f.driverCalls(), 1, show(f));
  assert.equal(f.record().status, 'completed', show(f));
  assert.equal(await f.originTip(), await f.head(), show(f));
  assert.deepEqual([f.pending(), f.handled()], [[], []], show(f));
});

test('stopped: park over an unpushed commit carrying a token: still refused, and failed', async (t) => {
  const f = await heldFixture(t, { path: 'notes.txt', content: `token ${TOKEN}\n` });
  if (f === null) return;
  const before = await f.originTip();
  await f.setDriver(PARK);
  await f.seedRecord({ status: 'paused' });
  await f.resume();
  await f.pass({ DEVSCENE_GIT_TOKEN: TOKEN });
  assert.equal(f.driverCalls(), 1, show(f));
  await assertRefused(f, before, /^push refused: .*carry a credential/);
});

test('a hand-off of next: done over an unpushed workflow commit: still refused, and failed', async (t) => {
  const f = await heldFixture(t);
  if (f === null) return;
  const before = await f.originTip();
  await f.setDriver(DONE);
  await f.seedRecord({ status: 'paused' });
  await f.resume();
  await f.pass();
  assert.equal(f.driverCalls(), 1, show(f));
  await assertRefused(f, before, /^push refused: .*\.github\/workflows\/x\.yml/);
});

test('hr_push_held: held while the workflow commit is unpushed, and not once pushed, on an option-like remote or with no remote-tracking ref', async (t) => {
  const f = await heldFixture(t);
  if (f === null) return;
  const held = async () =>
    (await runBash(f.dir, ['-c', '. "$1"; hr_push_held "$2" "$3"', '_', join(f.dir, INIT_SCRIPTS_DIR, 'lib', 'harness-run-lib.sh'), f.dir, BRANCH]))
      .status;
  assert.equal(await held(), 0);

  await runGit(f.dir, ['config', `branch.${BRANCH}.remote`, '-x']);
  assert.equal(await held(), 1);
  await runGit(f.dir, ['config', `branch.${BRANCH}.remote`, 'origin']);

  const refs = (await runGit(f.dir, ['for-each-ref', '--format=%(refname)', 'refs/remotes/origin/'])).stdout.split('\n').filter(Boolean);
  assert.ok(refs.length > 0);
  for (const ref of refs) await runGit(f.dir, ['update-ref', '-d', ref]);
  assert.equal(await held(), 1);

  await runGit(f.dir, [...NO_HOOKS, 'push', '--quiet', 'origin', BRANCH]);
  assert.equal(await held(), 1);
});
