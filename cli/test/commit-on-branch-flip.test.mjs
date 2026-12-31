/**
 * The shipped `commit-on-branch.sh`'s `--flip <id>`, driven as the permission profile runs it from a
 * linked worktree: the MAIN checkout's copy, with the worktree as its `--repo`.
 *
 * **The rule these tests exist to enforce: a phase's closing work and its flow-progress ledger tick
 * land in one commit or not at all** — a flipped call commits both, and every refusal, before or
 * after the tick, and a `SIGTERM` between the tick and the commit, leaves the readiness index, the
 * ledger and `refs/heads/<branch>` byte-identical.
 *
 * Not covered here: `--require-work`, the ref-lock exit and the `pushed:` values, which
 * `cli/test/commit-on-branch-exits.test.mjs` pins; every other front-end behaviour, which
 * `cli/test/commit-on-branch-unit.test.mjs` pins. The fixture is built by hand, as that suite builds
 * its own.
 */

import assert from 'node:assert/strict';
import { cp, mkdir, mkdtemp, readFile, realpath, rm, symlink, writeFile } from 'node:fs/promises';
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
const LESSONS = 'devscene/lessons.md';
const LEDGER_TEXT = '# Flow progress\n\n- [ ] P1. Plan the story\n- [x] P2. Review it\n- [-] P3. Skipped step\n- [ ] P4. Last\n';

const output = (result) => `${result.stdout}\n${result.stderr}`;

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
 * `lib/`, and a linked worktree `wt` on `feat_w` whose branch already holds the ledger.
 *
 * @param {import('node:test').TestContext} t
 */
async function fixture(t) {
  const root = await realpath(await mkdtemp(join(tmpdir(), 'commit-flip-')));
  t.after(() => rm(root, { recursive: true, force: true }));
  const main = join(root, 'main');
  const wt = join(root, 'wt');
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
  await runGit(main, ['worktree', 'add', '--quiet', '-b', BRANCH, wt, 'trunk']);
  await runGit(wt, ['config', 'extensions.worktreeConfig', 'true']);
  await runGit(wt, ['config', '--worktree', 'core.hooksPath', join(wt, 'githooks')]);

  const mainGit = async (...args) => (await runGit(main, args)).stdout;
  const f = {
    root,
    main,
    wt,
    mainGit,
    call: (args) => runBash(root, [join(main, 'scripts', 'commit-on-branch.sh'), '--repo', wt, ...args]),
    tip: async () => (await mainGit('rev-parse', `refs/heads/${BRANCH}`)).trim(),
    /** The paths the branch's tip commit changed, one per line, sorted. */
    names: async () => (await mainGit('show', '--name-only', '--pretty=format:', `refs/heads/${BRANCH}`)).trim(),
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
  };
  await f.seed({ [LEDGER]: LEDGER_TEXT });
  return f;
}

/** Assert a refusal left the readiness index, the ledger and the branch untouched. */
async function assertRefused(f, args, error, { code = 1, ledger = LEDGER } = {}) {
  const storyBefore = await f.read(STORY);
  const ledgerBefore = await f.read(ledger);
  const tipBefore = await f.tip();
  const result = await f.call(args);
  assert.equal(result.status, code, output(result));
  assert.match(result.stdout.trimEnd(), error, output(result));
  assert.equal(await f.read(STORY), storyBefore, `the index changed\n${output(result)}`);
  assert.equal(await f.read(ledger), ledgerBefore, `the ledger changed\n${output(result)}`);
  assert.equal(await f.tip(), tipBefore, `a commit landed\n${output(result)}`);
  return result;
}

test('an artifact commit with --flip lands the artifact and the ledger tick in one commit; a re-run is exit 3', async (t) => {
  const f = await fixture(t);
  await f.seed({ [STORY]: readiness(['[x] **Task 1** — Done']) });
  await f.write(LESSONS, 'a lesson\n');
  const before = await f.tip();

  const result = await f.call(['--artifact', 'lessons', '--flip', 'P1']);
  assert.equal(result.status, 0, output(result));
  const after = await f.tip();
  assert.equal((await f.mainGit('rev-parse', `${after}^`)).trim(), before);
  const ret = parseReturn(result.stdout);
  assert.equal(ret.subject, 'chore: Record lessons for feat_w');
  assert.equal(ret.plan_flipped, 'none');
  assert.equal(ret.ledger_flipped, '- [x] P1. Plan the story');
  assert.equal(ret.files_committed, '2');
  assert.equal(await f.names(), `${LEDGER}\n${LESSONS}`);
  assert.equal(await f.read(LEDGER), LEDGER_TEXT.replace('- [ ] P1.', '- [x] P1.'));
  assert.equal(await f.mainGit('show', `${after}:${LEDGER}`), LEDGER_TEXT.replace('- [ ] P1.', '- [x] P1.'));
  assert.doesNotMatch(await f.mainGit('log', '-1', '--pretty=%B', after), /flow progress/i);

  const ledgerBefore = await f.read(LEDGER);
  const again = await f.call(['--artifact', 'lessons', '--flip', 'P1']);
  assert.equal(again.status, 3, output(again));
  assert.equal(again.stdout, 'error: nothing to commit\n');
  assert.equal(await f.read(LEDGER), ledgerBefore);
  assert.equal(await f.tip(), after);
});

test('task --flip on the last open entry commits the work, the index tick and the ledger tick together', async (t) => {
  const f = await fixture(t);
  await f.seed({ [STORY]: readiness(['[x] **Task 1** — Done', '[ ] **Task 2** — Last']) });
  await f.write('src.txt', 'work\n');

  const result = await f.call(['--unit', 'task', '--plan', STORY, '--id', '2', '--flip', 'P4']);
  assert.equal(result.status, 0, output(result));
  const ret = parseReturn(result.stdout);
  assert.equal(ret.plan_flipped, '2. [x] **Task 2** — Last');
  assert.equal(ret.ledger_flipped, '- [x] P4. Last');
  assert.equal(ret.files_committed, '3');
  assert.equal(ret.staged, undefined, output(result));
  assert.equal(await f.names(), `${LEDGER}\n${STORY}\nsrc.txt`);
  assert.equal(await f.read(LEDGER), LEDGER_TEXT.replace('- [ ] P4.', '- [x] P4.'));
  assert.equal((await f.mainGit('log', '-1', '--pretty=%B', await f.tip())).trimEnd(), 'feat: Task 2 — Last');
});

test('an already-[x] ledger line is reported and not edited', async (t) => {
  const f = await fixture(t);
  await f.seed({ [STORY]: readiness(['[x] **Task 1** — Done']) });
  await f.write(LESSONS, 'a lesson\n');

  const result = await f.call(['--artifact', 'lessons', '--flip', 'P2']);
  assert.equal(result.status, 0, output(result));
  assert.equal(parseReturn(result.stdout).ledger_flipped, 'already-[x]: - [x] P2. Review it — not flipped by this call');
  assert.equal(await f.names(), LESSONS);
  assert.equal(await f.read(LEDGER), LEDGER_TEXT);
});

test('an already-[x] ledger line the tip does not carry is staged with the work', async (t) => {
  const f = await fixture(t);
  await f.seed({ [STORY]: readiness(['[x] **Task 1** — Done']), [LEDGER]: '# Flow progress\n\n- [ ] P2. Plan\n' });
  await f.write(LEDGER, '# Flow progress\n\n- [x] P2. Plan\n');
  await f.write(LESSONS, 'a lesson\n');

  const result = await f.call(['--artifact', 'lessons', '--flip', 'P2']);
  assert.equal(result.status, 0, output(result));
  const ret = parseReturn(result.stdout);
  assert.equal(ret.ledger_flipped, 'already-[x]: - [x] P2. Plan — not flipped by this call');
  assert.equal(await f.mainGit('show', `${ret.commit_sha}:${LEDGER}`), '# Flow progress\n\n- [x] P2. Plan\n');
});

test('every --flip refusal is exit 1 with the index, the ledger and the branch byte-identical', async (t) => {
  const f = await fixture(t);
  await f.seed({ [STORY]: readiness(['[ ] **Task 1** — Add x', '[ ] **Task 2** — Add y']) });
  await f.write(LESSONS, 'a lesson\n');
  await f.write('src.txt', 'work\n');

  await assertRefused(
    f,
    ['--artifact', 'lessons', '--flip', 'P3'],
    /^error: refusing to commit: --flip P3: P3 is \[-\] in devscene\/flow_progress\/feat_w_progress\.md — a skipped entry is never flipped$/,
  );
  await assertRefused(
    f,
    ['--artifact', 'lessons', '--flip', 'P9'],
    /^error: refusing to commit: --flip P9: no line in devscene\/flow_progress\/feat_w_progress\.md names P9$/,
  );
  const usage = await assertRefused(
    f,
    ['--artifact', 'ledger-flip', '--entry', 'P1', '--flip', 'P1'],
    /^error: --flip is not taken by --artifact ledger-flip$/,
  );
  assert.match(usage.stderr, /usage: commit-on-branch\.sh/, output(usage));
  await assertRefused(f, ['--artifact', 'ledger', '--flip', 'P1'], /^error: --flip is not taken by --artifact ledger$/);
  await assertRefused(
    f,
    ['--artifact', 'graph-hash', '--flip', 'P1'],
    /^error: --flip is not taken by --artifact graph-hash$/,
  );
  await assertRefused(
    f,
    ['--unit', 'task', '--plan', STORY, '--id', '1', '--flip', 'P1'],
    /^error: refusing to commit: --flip P1: the readiness index keeps another \[ \] entry$/,
  );
  await assertRefused(f, ['--artifact', 'lessons', '--flip', 'P$'], /^error: --flip 'P\$' is not an entry id$/);
});

test('a ledger reached through a symbolic link is refused, and its target is untouched', async (t) => {
  const f = await fixture(t);
  await f.seed({ [STORY]: readiness(['[x] **Task 1** — Done']) });
  await f.write('elsewhere/progress.md', LEDGER_TEXT);
  await rm(join(f.wt, LEDGER));
  await symlink(join(f.wt, 'elsewhere', 'progress.md'), join(f.wt, LEDGER));
  await f.write(LESSONS, 'a lesson\n');

  await assertRefused(
    f,
    ['--artifact', 'lessons', '--flip', 'P1'],
    /^error: refusing to commit: --flip P1 'devscene\/flow_progress\/feat_w_progress\.md' is reached through the symbolic link 'devscene\/flow_progress\/feat_w_progress\.md'$/,
    { ledger: 'elsewhere/progress.md' },
  );
});

test('an absent ledger is refused', async (t) => {
  const f = await fixture(t);
  await f.seed({ [STORY]: readiness(['[x] **Task 1** — Done']) });
  await rm(join(f.wt, LEDGER));
  await f.write(LESSONS, 'a lesson\n');
  const tip = await f.tip();

  const result = await f.call(['--artifact', 'lessons', '--flip', 'P1']);
  assert.equal(result.status, 1, output(result));
  assert.match(result.stdout, /^error: refusing to commit: --flip P1: the ledger 'devscene\/flow_progress\/feat_w_progress\.md' is not a regular file\n$/);
  assert.equal(await f.tip(), tip);
});

test('a commit refused after both ticks restores the index and the ledger', async (t) => {
  const f = await fixture(t);
  await f.seed({ [STORY]: readiness(['[ ] **Task 1** — Add x']), '.gitattributes': 'src.txt filter=marker\n' });
  await f.write('src.txt', 'work\n');

  await assertRefused(
    f,
    ['--unit', 'task', '--plan', STORY, '--id', '1', '--flip', 'P1'],
    /^error: refusing to commit: 'src\.txt' selects a filter driver, which this wrapper never runs$/,
  );
  assert.equal(await f.read(LEDGER), LEDGER_TEXT);
});

test('a SIGTERM between the ticks and the commit is exit 143 with the index, the ledger and the branch byte-identical', async (t) => {
  const f = await fixture(t);
  await f.seed({ [STORY]: readiness(['[ ] **Task 1** — Add x']) });
  await f.write('src.txt', 'work\n');
  const realGit = (await runBash(f.root, ['-c', 'command -v git'])).stdout.trim();
  assert.ok(realGit.startsWith('/'), `no git on PATH: ${realGit}`);
  // `check-attr` is the wrapper's last git call after the ticks and before the commit; the shim
  // signals the wrapper there, whose trap runs once the shim returns.
  const shims = join(f.root, 'shims');
  await mkdir(shims);
  await writeFile(
    join(shims, 'git'),
    `#!/bin/sh\nfor a in "$@"; do\n  if [ "$a" = check-attr ]; then kill -TERM "$PPID"; exit 1; fi\ndone\nexec '${realGit}' "$@"\n`,
    { mode: 0o755 },
  );
  const storyBefore = await f.read(STORY);
  const tipBefore = await f.tip();

  const result = await runBash(
    f.root,
    [join(f.main, 'scripts', 'commit-on-branch.sh'), '--repo', f.wt, '--unit', 'task', '--plan', STORY, '--id', '1', '--flip', 'P1'],
    { PATH: `${shims}:${process.env.PATH}` },
  );
  assert.equal(result.status, 143, output(result));
  assert.equal(await f.read(STORY), storyBefore, `the index changed\n${output(result)}`);
  assert.equal(await f.read(LEDGER), LEDGER_TEXT, `the ledger changed\n${output(result)}`);
  assert.equal(await f.tip(), tipBefore, `a commit landed\n${output(result)}`);
});
