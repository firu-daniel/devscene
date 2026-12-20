/**
 * The machine-paths fix: `scripts/fix-machine-paths.sh`, over `scripts/lib/machine-paths.mjs`.
 *
 * **The rule this suite enforces: the fix rewrites exactly the hits `scripts/check-machine-paths.sh`
 * reports and changes no other byte, mode or file.** A binary file is the one hit it leaves, named on
 * stderr with exit 1.
 *
 * Every case runs the script with its working directory in a throwaway repository under
 * `os.tmpdir()`, whose parent directory is `HOME`; `WORKSPACE_ROOT` is only where the scripts are
 * read from.
 *
 * Deliberately not covered: a signal arriving mid-run, whose timing no case can fix, and a file that
 * cannot be read or written, which a suite run as root cannot make.
 */

import assert from 'node:assert/strict';
import { chmod, lstat, mkdir, mkdtemp, readdir, readFile, realpath, rm, symlink, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import test from 'node:test';

import { runBash, runGit, WORKSPACE_ROOT } from './helpers/fixture.mjs';

const CHECK = join(WORKSPACE_ROOT, 'scripts', 'check-machine-paths.sh');
const FIX = join(WORKSPACE_ROOT, 'scripts', 'fix-machine-paths.sh');
const PROFILE = '.claude/settings.autonomous.json';

/** A throwaway home directory and an empty repository `repo` inside it, removed when the case ends. */
async function scratchRepo(t) {
  const home = await realpath(await mkdtemp(join(tmpdir(), 'fix-machine-paths-')));
  t.after(() => rm(home, { recursive: true, force: true }));
  const root = join(home, 'repo');
  await mkdir(root);
  await runGit(root, ['init', '--quiet']);
  return { home, root };
}

/** Writes each `path → content` entry under `base`, creating parent directories. */
async function writeTree(base, files) {
  for (const [path, content] of Object.entries(files)) {
    await mkdir(dirname(join(base, path)), { recursive: true });
    await writeFile(join(base, path), content);
  }
}

/**
 * Every path under `root` outside `.git`, with its mode, modification time and bytes. Directories
 * are included: a temporary file made and removed again still moves its directory's time.
 */
async function snapshot(root) {
  const entries = {};
  const paths = (await readdir(root, { recursive: true })).filter((p) => p !== '.git' && !p.startsWith('.git/'));
  for (const path of ['.', ...paths.sort()]) {
    const stat = await lstat(join(root, path), { bigint: true });
    entries[path] = {
      mode: stat.mode,
      modified: stat.mtimeNs,
      bytes: stat.isFile() ? await readFile(join(root, path), 'latin1') : null,
    };
  }
  return entries;
}

function runFix(root, home, args = []) {
  return runBash(root, [FIX, ...args], { HOME: home });
}

async function assertCheckPasses(root, home) {
  const run = await runBash(root, [CHECK], { HOME: home });
  assert.deepEqual(run, { status: 0, stdout: '', stderr: '' });
}

test('every form is rewritten, the check passes afterwards, and a second run changes nothing', async (t) => {
  const { home, root } = await scratchRepo(t);
  const forms = [
    [`${root}/a/b`, 'a/b'],
    [`${root}`, '.'],
    [`cd ${root} && ls`, 'cd . && ls'],
    [`${root}/`, './'],
    [`"${root}"`, '"."'],
    [`'${root}/'`, "'./'"],
    [`cp ${root}/a ${home}/b`, 'cp a ~/b'],
    [`${home}/other/x`, '~/other/x'],
    [`${home}`, '~'],
    [`${root}-feat_x/a`, '~/repo-feat_x/a'],
    [`${root}+x/a`, '~/repo+x/a'],
    [`${root}@2/a`, '~/repo@2/a'],
    [`${root}~/a`, '~/repo~/a'],
    [`${root}é/a`, '~/repoé/a'],
    [`${home}2/x`, `${home}2/x`],
    [`Edit(/${root}/a/**)`, 'Edit(a/**)'],
    [`Edit(/${home}/x/**)`, 'Edit(~/x/**)'],
    [`file://${root}/a`, 'file://a'],
    [`$DIR/${home}/x`, '$DIR/~/x'],
    [`/mnt/backup${home}/x`, `/mnt/backup${home}/x`],
    [`/mnt/backup${root}/a`, `/mnt/backup${root}/a`],
    [`/mnt/@${home}/x`, `/mnt/@${home}/x`],
    [`../../..${home}/x`, `../../..${home}/x`],
    [`https://example.com${home}/x`, `https://example.com${home}/x`],
    [`\${DIR}${home}/x`, `\${DIR}${home}/x`],
    [`${home}/backup${home}/x`, `~/backup${home}/x`],
    [`${root}/backup${home}/x`, `backup${home}/x`],
    [`${home}${home}/x`, `~${home}/x`],
    [`-I${home}/include`, '-I~/include'],
    [`curl -d @${home}/x`, 'curl -d @~/x'],
    [`_${home}/x_`, '_~/x_'],
    [`+${home}/x`, '+~/x'],
    [`+-I${home}/include`, '+-I~/include'],
    [`one\\n${home}/x`, 'one\\n~/x'],
    [`\x1b[1;32m${home}/x`, '\x1b[1;32m~/x'],
    [`cc\\n-I${home}/x`, 'cc\\n-I~/x'],
    [`a\\n+${home}/x`, 'a\\n+~/x'],
    [`~~${home}/x~~`, '~~~/x~~'],
    [`cc\\n-I/mnt/backup${home}/x`, `cc\\n-I/mnt/backup${home}/x`],
    [`a\\n- mnt${home}/x`, `a\\n- mnt${home}/x`],
  ];
  await writeTree(root, {
    'tracked.txt': forms.map(([before]) => `${before}\n`).join(''),
    'sub/new.txt': `${root}/sub/new.txt\n`,
    'clean.txt': 'none\n',
  });
  await runGit(root, ['add', 'tracked.txt', 'clean.txt']);

  const run = await runFix(root, home);
  assert.equal(run.status, 0, run.stderr);
  assert.equal(run.stderr, '');
  assert.deepEqual(run.stdout.split('\n').filter(Boolean).sort(), ['fixed: ./sub/new.txt', 'fixed: ./tracked.txt']);
  assert.equal(await readFile(join(root, 'tracked.txt'), 'utf8'), forms.map(([, after]) => `${after}\n`).join(''));
  assert.equal(await readFile(join(root, 'sub/new.txt'), 'utf8'), 'sub/new.txt\n');
  await assertCheckPasses(root, home);

  const fixed = await snapshot(root);
  assert.deepEqual(Object.keys(fixed), ['.', 'clean.txt', 'sub', 'sub/new.txt', 'tracked.txt']);
  assert.deepEqual(await runFix(root, home), { status: 0, stdout: '', stderr: '' });
  assert.deepEqual(await snapshot(root), fixed);
});

test('mixed line ends, bytes that are not UTF-8, a missing final newline and the executable mode survive', async (t) => {
  const { home, root } = await scratchRepo(t);
  const around = (path) => Buffer.from(`one\r\n\xff\xfe ${path}\r\ntwo\n\xa0\xc3 end`, 'latin1');
  await writeTree(root, { 'mixed.txt': around(`${root}/a`), 'run.sh': `#!/bin/sh\nls ${home}/a\n` });
  await chmod(join(root, 'run.sh'), 0o755);

  const run = await runFix(root, home);
  assert.equal(run.status, 0, run.stderr);
  assert.deepEqual(await readFile(join(root, 'mixed.txt')), around('a'));
  assert.equal(await readFile(join(root, 'run.sh'), 'utf8'), '#!/bin/sh\nls ~/a\n');
  assert.equal((await lstat(join(root, 'run.sh'))).mode & 0o777, 0o755);
});

test('a tree where the check passes is identical afterwards, modification times included', async (t) => {
  const { home, root } = await scratchRepo(t);
  await writeTree(root, {
    '.gitignore': '*.log\n',
    'run.log': `${root}/a\n`,
    [PROFILE]: `${root}/a\n`,
    'names.txt': `${home}2/x\n`,
    'sub/clean.txt': 'none\n',
  });
  await runGit(root, ['add', '--force', PROFILE, 'names.txt']);
  await assertCheckPasses(root, home);

  const before = await snapshot(root);
  assert.deepEqual(await runFix(root, home), { status: 0, stdout: '', stderr: '' });
  assert.deepEqual(await snapshot(root), before);
});

test('an ignored file, the permission profile and a file reached through a linked directory keep their bytes', async (t) => {
  const { home, root } = await scratchRepo(t);
  const outside = join(home, 'outside');
  const hit = `${root}/a\n`;
  await writeTree(outside, { f: hit });
  await writeTree(root, {
    '.gitignore': '*.log\n',
    'run.log': hit,
    [PROFILE]: hit,
    'd/f': 'none\n',
    'loud.txt': hit,
  });
  await runGit(root, ['add', 'd/f']);
  await rm(join(root, 'd'), { recursive: true });
  await symlink(outside, join(root, 'd'));

  assert.deepEqual(await runFix(root, home), { status: 0, stdout: 'fixed: ./loud.txt\n', stderr: '' });
  assert.equal(await readFile(join(root, 'run.log'), 'utf8'), hit);
  assert.equal(await readFile(join(root, PROFILE), 'utf8'), hit);
  assert.equal(await readFile(join(outside, 'f'), 'utf8'), hit);
  assert.deepEqual(await readdir(outside), ['f']);
  assert.equal((await lstat(join(root, 'd'))).isSymbolicLink(), true);
});

test('a binary file keeps its bytes, is named on stderr and gives exit 1, while a text file is still fixed', async (t) => {
  const { home, root } = await scratchRepo(t);
  const binary = `\0\n${root}/a\0`;
  await writeTree(root, { 'image.bin': binary, 'notes.txt': `${root}/a\n` });

  const run = await runFix(root, home);
  assert.equal(run.status, 1, run.stderr);
  assert.equal(run.stdout, 'fixed: ./notes.txt\n');
  assert.match(run.stderr, /^fix-machine-paths: \.\/image\.bin: .+\n$/);
  assert.equal(await readFile(join(root, 'image.bin'), 'latin1'), binary);
  assert.equal(await readFile(join(root, 'notes.txt'), 'utf8'), 'a\n');
  assert.deepEqual((await readdir(root)).sort(), ['.git', 'image.bin', 'notes.txt']);
});

test('an argument exits 2 with a line on stderr and changes nothing', async (t) => {
  const { home, root } = await scratchRepo(t);
  await writeTree(root, { 'notes.txt': `${root}/a\n` });

  const before = await snapshot(root);
  const run = await runFix(root, home, ['notes.txt']);
  assert.equal(run.status, 2, run.stderr);
  assert.equal(run.stdout, '');
  assert.match(run.stderr, /^fix-machine-paths: \S.*\n/);
  assert.deepEqual(await snapshot(root), before);
});
