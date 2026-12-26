/**
 * The shipped `commit-on-branch.sh`'s front-end exits a function node routes on, driven as the
 * permission profile runs it from a linked worktree: the MAIN checkout's copy, with the worktree as
 * its `--repo`.
 *
 * **The rule these tests exist to enforce: each outcome a caller must route differently has its own
 * exit or its own `pushed:` value, and a refusal leaves the readiness index, the ledger and
 * `refs/heads/<branch>` byte-identical** — `--require-work` with no work file is exit 5, a ref that
 * cannot be locked is exit 4 in a front-end form and exit 1 in the plain form, and a push is reported
 * as `yes`, `refused`, `held`, `gone` or `failed` by cause.
 *
 * The ref lock is held for real, as a `refs/heads/<branch>.lock` file git itself honours. The
 * `refused` cases and the argument and precedence cases of `--hold-workflows` plant a
 * `push-branch.sh` printing that script's own lines; the `failed` and `gone` cases and one `held`
 * case run the real script. Not covered here: `--flip`, which
 * `cli/test/commit-on-branch-flip.test.mjs` pins.
 */

import assert from 'node:assert/strict';
import { chmod, cp, mkdir, mkdtemp, readdir, readFile, realpath, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import test from 'node:test';

import { PACKAGE_ROOT, runBash, runGit } from './helpers/fixture.mjs';

const TEMPLATE_SCRIPTS = join(PACKAGE_ROOT, 'templates', 'scripts');
const CONFIG = {
  version: 1,
  defaultBranch: 'trunk',
  protectedBranches: ['trunk', 'release/*'],
  stateDir: 'devscene/',
  githooksDir: 'githooks',
  layers: [],
  commands: {},
};
const BRANCH = 'feat_w';
const HEADING = '## Phase 2 Readiness — Ordered Fix List';
const STORY = 'devscene/story_plans/feat_w_story_plan.md';
const LEDGER = 'devscene/flow_progress/feat_w_progress.md';
const LEDGER_TEXT = '# Flow progress\n\n- [ ] P1. Plan the story\n';
const NO_DELAY = { PUSH_RETRY_DELAY_SECS: '0' };
const CREDENTIAL_REFUSAL =
  'push-branch.sh: refusing to push: the commits to send carry a credential (token, raw); nothing was pushed — rewrite those commits without it, then push by hand';
const HOLD_LINES = [
  'push-branch.sh: holding the push: the commits to send change a file under .github/workflows/; nothing was pushed — push them by hand in a supervised session',
  'push-branch.sh: held workflow path: .github/workflows/x.yml',
];

const output = (result) => `${result.stdout}\n${result.stderr}`;
const quote = (value) => `'${value.replaceAll("'", "'\\''")}'`;

function readiness(entries) {
  return `# Plan\n\n${HEADING}\n\n${entries.map((e, i) => `${i + 1}. ${e}`).join('\n')}\n\n## Scope\n`;
}

function parseReturn(stdout) {
  const out = {};
  for (const line of stdout.split('\n')) {
    const at = line.indexOf(': ');
    if (at > 0) out[line.slice(0, at)] = line.slice(at + 2);
  }
  return out;
}

/**
 * A main checkout on `feat_main` carrying the configuration, `githooks/` and the wrappers with their
 * `lib/`; a bare `origin` it names; and a linked worktree `wt` on `feat_w` holding the ledger.
 *
 * @param {import('node:test').TestContext} t
 */
async function fixture(t) {
  const root = await realpath(await mkdtemp(join(tmpdir(), 'commit-exits-')));
  t.after(() => rm(root, { recursive: true, force: true }));
  const main = join(root, 'main');
  const wt = join(root, 'wt');
  const origin = join(root, 'origin.git');
  await mkdir(main);
  await runGit(main, ['init', '--quiet', '-b', 'trunk']);
  await runGit(main, ['config', 'user.email', 'fixture@example.invalid']);
  await runGit(main, ['config', 'user.name', 'Harness Fixture']);
  await writeFile(join(main, 'devscene.config.json'), `${JSON.stringify(CONFIG)}\n`);
  await mkdir(join(main, 'githooks'));
  await writeFile(join(main, 'githooks', 'README'), 'hooks\n');
  await mkdir(join(main, 'scripts'));
  for (const name of ['commit-on-branch.sh', 'push-branch.sh', 'refresh-branch.sh']) {
    await cp(join(TEMPLATE_SCRIPTS, name), join(main, 'scripts', name));
  }
  await cp(join(TEMPLATE_SCRIPTS, 'lib'), join(main, 'scripts', 'lib'), { recursive: true });
  await runGit(main, ['add', 'devscene.config.json', 'githooks', 'scripts']);
  await runGit(main, ['commit', '--quiet', '-m', 'fixture: seed']);
  await runGit(main, ['config', 'core.hooksPath', 'githooks']);
  await runGit(main, ['checkout', '--quiet', '-b', 'feat_main']);
  await runGit(root, ['init', '--quiet', '--bare', origin]);
  await runGit(main, ['remote', 'add', 'origin', origin]);
  await runGit(main, ['worktree', 'add', '--quiet', '-b', BRANCH, wt, 'trunk']);
  await runGit(wt, ['config', 'extensions.worktreeConfig', 'true']);
  await runGit(wt, ['config', '--worktree', 'core.hooksPath', join(wt, 'githooks')]);

  const mainGit = async (...args) => (await runGit(main, args)).stdout;
  const f = {
    root,
    main,
    wt,
    origin,
    call: (args) => runBash(root, [join(main, 'scripts', 'commit-on-branch.sh'), '--repo', wt, ...args], NO_DELAY),
    tip: async () => (await mainGit('rev-parse', `refs/heads/${BRANCH}`)).trim(),
    originTip: async () =>
      (await runBash(root, ['-c', `git --git-dir=${quote(origin)} rev-parse --verify --quiet refs/heads/${BRANCH}`])).stdout.trim(),
    write: async (rel, content) => {
      await mkdir(dirname(join(wt, rel)), { recursive: true });
      await writeFile(join(wt, rel), content);
    },
    read: (rel) => readFile(join(wt, rel), 'utf8'),
    seed: async (files) => {
      for (const [rel, content] of Object.entries(files)) await f.write(rel, content);
      await runGit(wt, ['add', '--', ...Object.keys(files)]);
      await runGit(wt, ['commit', '--quiet', '--no-verify', '-m', 'fixture: seed']);
    },
    /**
     * Replace the main checkout's `push-branch.sh` with one that records its arguments for
     * `pushArgs`, prints `lines` and exits 0.
     */
    plantPush: async (...lines) => {
      const path = join(main, 'scripts', 'push-branch.sh');
      await writeFile(
        path,
        `#!/usr/bin/env bash\nprintf '%s\\n' "$@" > ${quote(join(root, 'push-args'))}\nprintf '%s\\n' ${lines.map(quote).join(' ')}\nexit 0\n`,
      );
      await chmod(path, 0o755);
    },
    /** The arguments the planted script's last call received. */
    pushArgs: async () => (await readFile(join(root, 'push-args'), 'utf8')).trimEnd().split('\n'),
  };
  await f.seed({ [LEDGER]: LEDGER_TEXT });
  return f;
}

test('--require-work on an index-only diff is exit 5 with nothing ticked', async (t) => {
  const f = await fixture(t);
  await f.seed({ [STORY]: readiness(['[ ] **Task 1** — Add x']) });
  const story = await f.read(STORY);
  const tip = await f.tip();

  const result = await f.call(['--unit', 'task', '--plan', STORY, '--id', '1', '--flip', 'P1', '--require-work']);
  assert.equal(result.status, 5, output(result));
  assert.equal(
    result.stdout,
    `error: --require-work: no work file in the stage set — ${STORY}, ${LEDGER} was the whole diff\n`,
  );
  assert.equal(await f.read(STORY), story);
  assert.equal(await f.read(LEDGER), LEDGER_TEXT);
  assert.equal(await f.tip(), tip);

  await f.write('src.txt', 'work\n');
  const worked = await f.call(['--unit', 'task', '--plan', STORY, '--id', '1', '--require-work']);
  assert.equal(worked.status, 0, output(worked));
  assert.equal(parseReturn(worked.stdout).ledger_flipped, 'none');
});

test('--require-work is refused by a form that does not take it', async (t) => {
  const f = await fixture(t);
  const result = await f.call(['--artifact', 'lessons', '--require-work']);
  assert.equal(result.status, 1, output(result));
  assert.equal(result.stdout, 'error: --require-work is not taken by --artifact lessons\n');
});

test('a ref that cannot be locked is exit 4 in a front-end form, both ticks restored, and exit 1 in the plain form', async (t) => {
  const f = await fixture(t);
  await f.seed({ [STORY]: readiness(['[ ] **Task 1** — Add x']) });
  await f.write('src.txt', 'work\n');
  const story = await f.read(STORY);
  const tip = await f.tip();
  const lock = join(f.main, '.git', 'refs', 'heads', `${BRANCH}.lock`);
  await writeFile(lock, '');

  const result = await f.call(['--unit', 'task', '--plan', STORY, '--id', '1', '--flip', 'P1']);
  assert.equal(result.status, 4, output(result));
  assert.match(
    result.stdout,
    /^error: refusing to commit: 'feat_w' moved under this wrapper, or its ref could not be locked — no commit made, and the given paths are left staged\n$/,
  );
  assert.equal(await f.read(STORY), story);
  assert.equal(await f.read(LEDGER), LEDGER_TEXT);
  assert.equal(await f.tip(), tip);

  const plain = await f.call(['src.txt', '--', 'feat: plain']);
  assert.equal(plain.status, 1, output(plain));
  assert.equal(plain.stdout, '');
  assert.equal(await f.tip(), tip);

  await rm(lock);
  const retried = await f.call(['--unit', 'task', '--plan', STORY, '--id', '1', '--flip', 'P1']);
  assert.equal(retried.status, 0, output(retried));
  assert.equal(parseReturn(retried.stdout).ledger_flipped, '- [x] P1. Plan the story');
});

test('pushed: refused on a send-set refusal line naming commits to send', async (t) => {
  const f = await fixture(t);
  await f.seed({ [STORY]: readiness(['[ ] **Task 1** — Add x']) });
  await f.plantPush(CREDENTIAL_REFUSAL);
  const result = await f.call(['--unit', 'task', '--plan', STORY, '--id', '1', '--push']);
  assert.equal(result.status, 0, output(result));
  assert.equal(parseReturn(result.stdout).pushed, 'refused', output(result));
});

test('--push --hold-workflows passes the flag first and answers pushed: held, after a commit and with nothing to commit', async (t) => {
  const f = await fixture(t);
  await f.seed({ [STORY]: readiness(['[ ] **Task 1** — Add x']) });
  await f.plantPush(...HOLD_LINES);
  const args = ['--unit', 'task', '--plan', STORY, '--id', '1', '--push', '--hold-workflows'];

  const committed = await f.call(args);
  assert.equal(committed.status, 0, output(committed));
  assert.equal(parseReturn(committed.stdout).pushed, 'held', output(committed));
  assert.deepEqual(await f.pushArgs(), ['--hold-workflows', f.wt]);

  const again = await f.call(args);
  assert.equal(again.status, 3, output(again));
  assert.equal(again.stdout, 'error: nothing to commit\npushed: held\n');
});

test('--push alone passes no flag, and exit 3 prints no other pushed: value', async (t) => {
  const f = await fixture(t);
  await f.seed({ [STORY]: readiness(['[ ] **Task 1** — Add x']) });
  await f.plantPush(CREDENTIAL_REFUSAL);
  const args = ['--unit', 'task', '--plan', STORY, '--id', '1', '--push'];
  const committed = await f.call(args);
  assert.equal(committed.status, 0, output(committed));
  assert.deepEqual(await f.pushArgs(), [f.wt]);

  const again = await f.call([...args, '--hold-workflows']);
  assert.equal(again.status, 3, output(again));
  assert.equal(again.stdout, 'error: nothing to commit\n');
});

test('with --hold-workflows a refusal outranks a hold, and a hold outranks gone', async (t) => {
  const f = await fixture(t);
  await f.seed({ [STORY]: readiness(['[ ] **Task 1** — Add x', '[ ] **Task 2** — Add y', '[ ] **Task 3** — Add z']) });
  const gone = 'push-branch.sh: origin no longer has feat_w';
  const cases = [
    ['1', [CREDENTIAL_REFUSAL], 'refused'],
    ['2', [...HOLD_LINES, CREDENTIAL_REFUSAL], 'refused'],
    ['3', [gone, ...HOLD_LINES], 'held'],
  ];
  for (const [id, lines, expected] of cases) {
    await f.plantPush(...lines);
    const result = await f.call(['--unit', 'task', '--plan', STORY, '--id', id, '--push', '--hold-workflows']);
    assert.equal(result.status, 0, output(result));
    assert.equal(parseReturn(result.stdout).pushed, expected, output(result));
  }
});

test('--hold-workflows twice or without --push is a usage error that commits nothing', async (t) => {
  const f = await fixture(t);
  await f.seed({ [STORY]: readiness(['[ ] **Task 1** — Add x']) });
  const story = await f.read(STORY);
  const tip = await f.tip();
  const unit = ['--unit', 'task', '--plan', STORY, '--id', '1'];
  const cases = [
    [['--push', '--hold-workflows', '--hold-workflows'], '--hold-workflows is given twice'],
    [['--hold-workflows'], '--hold-workflows needs --push'],
  ];
  for (const [flags, message] of cases) {
    const result = await f.call([...unit, ...flags]);
    assert.equal(result.status, 1, output(result));
    assert.equal(result.stdout, `error: ${message}\n`);
    assert.equal(await f.read(STORY), story);
    assert.equal(await f.tip(), tip);
  }
});

test('the real push script holds a commit adding a workflow file: the remote is unmoved and no record is written', async (t) => {
  const f = await fixture(t);
  await f.seed({ [STORY]: readiness(['[ ] **Task 1** — Add x', '[ ] **Task 2** — Add y']) });
  await f.write('a.txt', 'a\n');
  const first = await f.call(['--unit', 'task', '--plan', STORY, '--id', '1', '--push', '--hold-workflows']);
  assert.equal(parseReturn(first.stdout).pushed, 'yes', output(first));
  const before = await f.originTip();
  assert.equal(before, await f.tip());

  await f.write('.github/workflows/x.yml', 'on: push\n');
  const held = await f.call(['--unit', 'task', '--plan', STORY, '--id', '2', '--push', '--hold-workflows']);
  assert.equal(held.status, 0, output(held));
  assert.equal(parseReturn(held.stdout).pushed, 'held', output(held));
  assert.match(held.stderr, /^push-branch\.sh: held workflow path: \.github\/workflows\/x\.yml$/m, output(held));
  assert.notEqual(await f.tip(), before);
  assert.equal(await f.originTip(), before);
  await assert.rejects(readdir(join(f.main, '.git', 'harness-push-refusals')), { code: 'ENOENT' });
});

test('pushed: failed on a refusal for any other cause', async (t) => {
  const f = await fixture(t);
  await runGit(f.main, ['remote', 'remove', 'origin']);
  await f.seed({ [STORY]: readiness(['[ ] **Task 1** — Add x']) });
  const result = await f.call(['--unit', 'task', '--plan', STORY, '--id', '1', '--push']);
  assert.equal(result.status, 0, output(result));
  assert.match(result.stderr, /^push-branch\.sh: refusing to push: .*\/\.git\/config names no URL for remote 'origin'/m, output(result));
  assert.equal(parseReturn(result.stdout).pushed, 'failed', output(result));
});

test('pushed: gone when the remote no longer has the tracked branch', async (t) => {
  const f = await fixture(t);
  await f.seed({ [STORY]: readiness(['[ ] **Task 1** — Add x', '[ ] **Task 2** — Add y']) });
  await f.write('a.txt', 'a\n');
  const first = await f.call(['--unit', 'task', '--plan', STORY, '--id', '1', '--push']);
  assert.equal(first.status, 0, output(first));
  assert.equal(parseReturn(first.stdout).pushed, 'yes', output(first));
  assert.equal(await f.originTip(), await f.tip());

  await runBash(f.root, ['-c', `git --git-dir=${quote(f.origin)} update-ref -d refs/heads/${BRANCH}`]);
  await f.write('b.txt', 'b\n');
  const second = await f.call(['--unit', 'task', '--plan', STORY, '--id', '2', '--push']);
  assert.equal(second.status, 0, output(second));
  assert.match(second.stderr, /^push-branch\.sh: origin no longer has feat_w/m, output(second));
  assert.equal(parseReturn(second.stdout).pushed, 'gone', output(second));
  assert.equal(await f.originTip(), '');
});
