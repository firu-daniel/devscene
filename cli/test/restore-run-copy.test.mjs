/**
 * The shipped `restore-run-copy.sh`, run as the main checkout's copy against a throwaway main checkout
 * and the clone `hr_clone_create_var` makes of it under the system temp directory.
 *
 * **The rule these tests exist to enforce: the restore acts only on a clone of the main checkout its
 * own copy sits in, or, asked with `--job`, on that main checkout when the run registry records a
 * `running` run of its checked-out branch there — every tracked path outside `<stateDir>/` back at
 * the branch tip and every untracked, non-ignored file there removed, while `<stateDir>/` stays
 * byte-identical.** `--job` on a main checkout without that record is refused, whatever
 * `HARNESS_JOB_MODE` says. On any other target (the main checkout without `--job`, a linked
 * worktree, a copy of the script inside the clone) it prints `restored: not a run copy` and changes
 * nothing. A path selecting a filter driver is refused before anything is written, and an embedded
 * repository is left in place.
 */

import assert from 'node:assert/strict';
import { access, cp, lstat, mkdir, mkdtemp, readFile, realpath, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';

import { createFixture, INIT_SCRIPTS_DIR, PACKAGE_ROOT, runBash, runCli, runGit, snapshotTree } from './helpers/fixture.mjs';

const SCRIPT = 'restore-run-copy.sh';
const TEMPLATE_SCRIPTS = join(PACKAGE_ROOT, 'templates', 'scripts');
const CONFIG = {
  version: 1,
  defaultBranch: 'trunk',
  protectedBranches: ['trunk'],
  stateDir: 'devscene/',
  layers: [],
  commands: {},
};
const BRANCH = 'feat_c';
const NOT_A_RUN_COPY = 'restored: not a run copy\n';

const output = (result) => `${result.stdout}\n${result.stderr}`;
const exists = (path) =>
  access(path).then(
    () => true,
    () => false,
  );

/**
 * A bare origin; a main checkout on `trunk` carrying `devscene.config.json`, `notes.txt`,
 * `other.txt`, `devscene/plan.md` and this script with its `lib/` under `scripts/`; and the clone
 * of {@link BRANCH} at `<root>/main-feat_c`.
 *
 * @param {import('node:test').TestContext} t
 */
async function fixture(t) {
  const root = await realpath(await mkdtemp(join(tmpdir(), 'restore-run-copy-')));
  t.after(() => rm(root, { recursive: true, force: true }));
  const origin = join(root, 'origin.git');
  const main = join(root, 'main');
  await mkdir(origin);
  await mkdir(join(main, 'devscene'), { recursive: true });
  await mkdir(join(main, 'scripts'));
  await runGit(origin, ['init', '--bare', '--quiet', '-b', 'trunk']);
  await runGit(main, ['init', '--quiet', '-b', 'trunk']);
  await runGit(main, ['config', 'user.email', 'fixture@example.invalid']);
  await runGit(main, ['config', 'user.name', 'Harness Fixture']);
  await writeFile(join(main, 'devscene.config.json'), `${JSON.stringify(CONFIG)}\n`);
  await writeFile(join(main, 'notes.txt'), 'seeded notes\n');
  await writeFile(join(main, 'other.txt'), 'seeded other\n');
  await writeFile(join(main, 'devscene', 'plan.md'), 'seeded plan\n');
  await cp(join(TEMPLATE_SCRIPTS, SCRIPT), join(main, 'scripts', SCRIPT));
  await cp(join(TEMPLATE_SCRIPTS, 'lib'), join(main, 'scripts', 'lib'), { recursive: true });
  await runGit(main, ['add', '-A']);
  await runGit(main, ['commit', '--quiet', '-m', 'fixture: seed']);
  await runGit(main, ['remote', 'add', 'origin', origin]);
  await runGit(main, ['push', '--quiet', 'origin', 'trunk']);
  await mkdir(join(main, 'devscene', 'autonomous_logs'), { recursive: true });

  const created = await runBash(root, [
    '-c',
    '. "$1" || exit 99; hr_clone_create_var "$2" "$3" trunk || { printf "%s\\n" "$HR_CLONE_REFUSAL" >&2; exit 1; }',
    'hr',
    join(main, 'scripts', 'lib', 'harness-run-lib.sh'),
    main,
    BRANCH,
  ]);
  assert.equal(created.status, 0, output(created));
  const clone = join(root, `main-${BRANCH}`);

  return {
    root,
    main,
    clone,
    registry: join(main, 'devscene', 'autonomous_logs', 'registry.json'),
    restore: (target, copy = main) => runBash(root, [join(copy, 'scripts', SCRIPT), target]),
    run: (args, env) => runBash(root, [join(main, 'scripts', SCRIPT), ...args], env),
    read: (dir, rel) => readFile(join(dir, rel), 'utf8'),
    status: async (dir) => (await runGit(dir, ['status', '--porcelain', '--untracked-files=all'])).stdout,
  };
}

/** Edit `notes.txt`, delete `other.txt`, add `stray.txt`, and change `<stateDir>/` in `dir`. */
async function dirty(dir) {
  await writeFile(join(dir, 'notes.txt'), 'edited notes\n');
  await rm(join(dir, 'other.txt'));
  await writeFile(join(dir, 'stray.txt'), 'stray\n');
  await writeFile(join(dir, 'devscene', 'plan.md'), 'revised plan\n');
  await writeFile(join(dir, 'devscene', 'draft.md'), 'next round\n');
}

/** What {@link dirty} left in `dir`, read back. */
async function dirtyState(f, dir) {
  return {
    notes: await f.read(dir, 'notes.txt'),
    other: await exists(join(dir, 'other.txt')),
    stray: await exists(join(dir, 'stray.txt')),
    plan: await f.read(dir, 'devscene/plan.md'),
    draft: await f.read(dir, 'devscene/draft.md'),
  };
}

const DIRTY = { notes: 'edited notes\n', other: false, stray: true, plan: 'revised plan\n', draft: 'next round\n' };

test('(a) a dirty clone is restored outside the state dir, and the state dir is left byte-identical', async (t) => {
  const f = await fixture(t);
  await dirty(f.clone);
  const result = await f.restore(f.clone);
  assert.equal(result.status, 0, output(result));
  assert.equal(result.stdout, 'restored: 2 tracked, 1 untracked\n', output(result));
  assert.equal(await f.read(f.clone, 'notes.txt'), 'seeded notes\n');
  assert.equal(await f.read(f.clone, 'other.txt'), 'seeded other\n');
  assert.equal(await exists(join(f.clone, 'stray.txt')), false);
  assert.equal(await f.read(f.clone, 'devscene/plan.md'), 'revised plan\n');
  assert.equal(await f.read(f.clone, 'devscene/draft.md'), 'next round\n');
  assert.equal(await f.status(f.clone), ' M devscene/plan.md\n?? devscene/draft.md\n');
});

test('(b) a clean clone prints restored: none', async (t) => {
  const f = await fixture(t);
  const result = await f.restore(f.clone);
  assert.equal(result.status, 0, output(result));
  assert.equal(result.stdout, 'restored: none\n', output(result));
  assert.equal(await f.status(f.clone), '');
});

test('(c) the main checkout as the target is not a run copy, and nothing in it changes', async (t) => {
  const f = await fixture(t);
  await dirty(f.main);
  const before = await f.status(f.main);
  const result = await f.restore(f.main);
  assert.equal(result.status, 0, output(result));
  assert.equal(result.stdout, NOT_A_RUN_COPY, output(result));
  assert.deepEqual(await dirtyState(f, f.main), DIRTY);
  assert.equal(await f.status(f.main), before);
});

test('(d) a linked worktree as the target is not a run copy, and nothing in it changes', async (t) => {
  const f = await fixture(t);
  const wt = join(f.root, 'wt');
  await runGit(f.main, ['worktree', 'add', '--quiet', '-b', 'feat_w', wt]);
  await dirty(wt);
  const before = await f.status(wt);
  const result = await f.restore(wt);
  assert.equal(result.status, 0, output(result));
  assert.equal(result.stdout, NOT_A_RUN_COPY, output(result));
  assert.deepEqual(await dirtyState(f, wt), DIRTY);
  assert.equal(await f.status(wt), before);
});

test("(e) the clone's own copy of the script, aimed at the clone, is not a run copy", async (t) => {
  const f = await fixture(t);
  await dirty(f.clone);
  const before = await f.status(f.clone);
  const result = await f.restore(f.clone, f.clone);
  assert.equal(result.status, 0, output(result));
  assert.equal(result.stdout, NOT_A_RUN_COPY, output(result));
  assert.deepEqual(await dirtyState(f, f.clone), DIRTY);
  assert.equal(await f.status(f.clone), before);
});

test('(f) a path selecting a filter driver is refused before anything is written', async (t) => {
  const f = await fixture(t);
  const smudged = join(f.root, 'smudged');
  await runGit(f.main, ['config', 'filter.marker.clean', 'cat']);
  await runGit(f.main, ['config', 'filter.marker.smudge', `touch '${smudged}'; cat`]);
  await writeFile(join(f.clone, '.gitattributes'), 'notes.txt filter=marker\n');
  await writeFile(join(f.clone, 'notes.txt'), 'edited notes\n');
  await writeFile(join(f.clone, 'stray.txt'), 'stray\n');
  const result = await f.restore(f.clone);
  assert.equal(result.status, 1, output(result));
  assert.equal(result.stdout, '', output(result));
  assert.match(
    result.stderr,
    /^restore-run-copy\.sh: refusing to restore: 'notes\.txt' selects a filter driver, which this script never runs$/m,
    output(result),
  );
  assert.equal(await exists(smudged), false);
  assert.equal(await f.read(f.clone, 'notes.txt'), 'edited notes\n');
  assert.equal(await exists(join(f.clone, 'stray.txt')), true);
});

test('(g) an untracked embedded repository is left in place with one line', async (t) => {
  const f = await fixture(t);
  await mkdir(join(f.clone, 'sub'));
  await runGit(join(f.clone, 'sub'), ['init', '--quiet']);
  await writeFile(join(f.clone, 'sub', 'kept.txt'), 'kept\n');
  const result = await f.restore(f.clone);
  assert.equal(result.status, 0, output(result));
  assert.equal(result.stdout, 'restored: none\n', output(result));
  assert.match(result.stderr, /^restore-run-copy\.sh: left the embedded repository 'sub\/'$/m, output(result));
  assert.equal(await f.read(f.clone, 'sub/kept.txt'), 'kept\n');
});

const JOB_MODE = { HARNESS_JOB_MODE: '1' };

/** Make `record` the registry's only run, under the branch the main checkout has out. */
const recordRun = (f, record) => writeFile(f.registry, `${JSON.stringify({ runs: { trunk: record } })}\n`);

/** Run the script in job mode with `args`: a refusal for `cause` that leaves the main checkout as it was. */
async function assertRefused(f, args, cause) {
  const before = await snapshotTree(f.main);
  const result = await f.run(args, JOB_MODE);
  assert.equal(result.status, 1, output(result));
  assert.equal(result.stdout, '', output(result));
  assert.match(result.stderr, /^restore-run-copy\.sh: refusing to restore: /, output(result));
  assert.match(result.stderr, cause, output(result));
  assert.deepEqual(await snapshotTree(f.main), before);
}

test('(i) --job restores the main checkout a running record names, with HARNESS_JOB_MODE unset', async (t) => {
  const f = await fixture(t);
  await dirty(f.main);
  await recordRun(f, { status: 'running', worktree: f.main });
  const stateBefore = await snapshotTree(join(f.main, 'devscene'));
  const result = await f.run(['--job', f.main], { HARNESS_JOB_MODE: undefined });
  assert.equal(result.status, 0, output(result));
  assert.equal(result.stdout, 'restored: 2 tracked, 1 untracked\n', output(result));
  assert.equal(await f.read(f.main, 'notes.txt'), 'seeded notes\n');
  assert.equal(await f.read(f.main, 'other.txt'), 'seeded other\n');
  assert.equal(await exists(join(f.main, 'stray.txt')), false);
  assert.deepEqual(await snapshotTree(join(f.main, 'devscene')), stateBefore);
});

test('(j) --job on a main checkout is refused without a running record that names it', async (t) => {
  const f = await fixture(t);
  await dirty(f.main);
  const noRecord = /holds no readable record of 'trunk'$/m;
  const notHere = /does not record 'trunk' as running in /;

  await t.test('no record for the branch', async () => {
    await writeFile(f.registry, `${JSON.stringify({ runs: { [BRANCH]: { status: 'running', worktree: f.main } } })}\n`);
    await assertRefused(f, ['--job', f.main], noRecord);
  });
  await t.test('no registry file, and none is created', async () => {
    await rm(f.registry);
    await assertRefused(f, ['--job', f.main], noRecord);
    assert.equal(await exists(f.registry), false);
  });
  await t.test('an unparseable registry', async () => {
    await writeFile(f.registry, '{ not json\n');
    await assertRefused(f, ['--job', f.main], noRecord);
  });
  await t.test('a running record whose worktree is another directory', async () => {
    await recordRun(f, { status: 'running', worktree: f.clone });
    await assertRefused(f, ['--job', f.main], notHere);
  });
  await t.test('a running record with no worktree', async () => {
    await recordRun(f, { status: 'running' });
    await assertRefused(f, ['--job', f.main], notHere);
  });
  await t.test('a completed record naming the main checkout', async () => {
    await recordRun(f, { status: 'completed', worktree: f.main });
    await assertRefused(f, ['--job', f.main], /does not record 'trunk' as running$/m);
  });
});

test('(k) without --job, a main checkout a running record names is not a run copy', async (t) => {
  const f = await fixture(t);
  await dirty(f.main);
  await recordRun(f, { status: 'running', worktree: f.main });
  const before = await snapshotTree(f.main);
  const result = await f.run([f.main], JOB_MODE);
  assert.equal(result.status, 0, output(result));
  assert.equal(result.stdout, NOT_A_RUN_COPY, output(result));
  assert.deepEqual(await snapshotTree(f.main), before);
});

test('(l) --job restores a clone and leaves a linked worktree alone, as without it', async (t) => {
  const f = await fixture(t);
  await dirty(f.clone);
  const clone = await f.run(['--job', f.clone]);
  assert.equal(clone.status, 0, output(clone));
  assert.equal(clone.stdout, 'restored: 2 tracked, 1 untracked\n', output(clone));

  const wt = join(f.root, 'wt');
  await runGit(f.main, ['worktree', 'add', '--quiet', '-b', 'feat_w', wt]);
  await dirty(wt);
  const worktree = await f.run(['--job', wt]);
  assert.equal(worktree.status, 0, output(worktree));
  assert.equal(worktree.stdout, NOT_A_RUN_COPY, output(worktree));
  assert.deepEqual(await dirtyState(f, wt), DIRTY);
});

test('(m) any other argument count or form is a usage refusal', async (t) => {
  const f = await fixture(t);
  await dirty(f.main);
  await recordRun(f, { status: 'running', worktree: f.main });
  for (const args of [[], [''], ['--job'], ['--job', ''], ['--other', f.main], [f.main, '--job'], ['--job', '--job']]) {
    await assertRefused(f, args, /usage: restore-run-copy\.sh \[--job\] <run-copy-dir>$/m);
  }
});

test('(h) init writes the script with mode 0755, and a second init leaves it unchanged', async (t) => {
  const fixtureRepo = await createFixture({
    files: {
      'package.json': { name: 'fixture-project', private: true, version: '0.0.0', scripts: { test: 'echo test' } },
      'README.md': '# fixture project\n',
    },
  });
  t.after(fixtureRepo.cleanup);
  const { dir } = fixtureRepo;
  const path = `${INIT_SCRIPTS_DIR}/${SCRIPT}`;

  const first = await runCli(dir, ['init']);
  assert.equal(first.status, 0, output(first));
  assert.equal(await readFile(join(dir, path), 'utf8'), await readFile(join(TEMPLATE_SCRIPTS, SCRIPT), 'utf8'));
  const mode = (await lstat(join(dir, path))).mode & 0o777;
  assert.equal(mode, 0o755, `${path} is mode ${mode.toString(8)}, not 755`);
  const before = await snapshotTree(dir);

  const second = await runCli(dir, ['init']);
  assert.equal(second.status, 0, output(second));
  assert.equal((await snapshotTree(dir))[path], before[path], `a second init rewrote ${path}`);
});
