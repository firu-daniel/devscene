/**
 * Gate 6a's check: `scripts/check-machine-paths.sh`, over `scripts/lib/machine-paths.mjs`.
 *
 * **The rule this suite enforces: the check prints every `$HOME` hit in a file a commit can carry and
 * exits 1, prints nothing and exits 0 when there is none, and never exits 2 without a line on
 * stderr.** A commit can carry a tracked file and an untracked one git does not ignore; the
 * permission profile and anything reached through a symbolic link are left out.
 *
 * Every case runs the script with its working directory in a throwaway repository under
 * `os.tmpdir()`, whose parent directory is `HOME`; `WORKSPACE_ROOT` is only where the script is read
 * from. A case about silence also plants one hit that must print, so a check that reads nothing fails.
 *
 * Deliberately not covered: a covered file that cannot be read, which a suite run as root cannot
 * make, and a missing `node` or module.
 */

import assert from 'node:assert/strict';
import { mkdir, mkdtemp, realpath, rm, symlink, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import test from 'node:test';

import { runBash, runGit, WORKSPACE_ROOT } from './helpers/fixture.mjs';

const SCRIPT = join(WORKSPACE_ROOT, 'scripts', 'check-machine-paths.sh');
const PROFILE = '.claude/settings.autonomous.json';

/** A throwaway home directory and an empty repository inside it, removed when the case ends. */
async function scratchRepo(t) {
  const home = await realpath(await mkdtemp(join(tmpdir(), 'check-machine-paths-')));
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

function runCheck(cwd, home, args = []) {
  return runBash(cwd, [SCRIPT, ...args], { HOME: home });
}

/** Asserts the run printed exactly `lines`, in any order, and exited with the status they imply. */
function assertHits(run, lines) {
  assert.equal(run.stderr, '');
  assert.deepEqual(run.stdout.split('\n').filter(Boolean).sort(), [...lines].sort());
  assert.equal(run.status, lines.length > 0 ? 1 : 0);
}

/** Asserts the run could not start: exit 2, nothing on stdout, the script's own line on stderr. */
function assertCouldNotRun(run) {
  assert.equal(run.status, 2, `${run.stdout}\n${run.stderr}`);
  assert.equal(run.stdout, '');
  assert.match(run.stderr, /^check-machine-paths: \S.*\n/);
}

test('a hit prints from a tracked file, a new file git does not ignore, and a tracked file an ignore rule matches', async (t) => {
  const { home, root } = await scratchRepo(t);
  const hit = `config lives at ${home}/.config`;
  await writeTree(root, {
    '.gitignore': '*.log\n',
    'tracked.txt': `first line\n${hit}\n`,
    'kept.log': `${hit}\n`,
  });
  await runGit(root, ['add', '--force', '.gitignore', 'tracked.txt', 'kept.log']);
  await writeTree(root, { 'sub/new.txt': `${hit}` });

  assertHits(await runCheck(root, home), [
    `./tracked.txt:2:${hit}`,
    `./kept.log:1:${hit}`,
    `./sub/new.txt:1:${hit}`,
  ]);
});

test('a line holding two hits prints once, and a hit at the end of a sentence is one', async (t) => {
  const { home, root } = await scratchRepo(t);
  await writeTree(root, { 'notes.txt': `${home}/a ${home}/b\nnone\nIt is ${home}.\n` });

  assertHits(await runCheck(root, home), [
    `./notes.txt:1:${home}/a ${home}/b`,
    `./notes.txt:3:It is ${home}.`,
  ]);
});

test('a binary file is named without its content, whatever stands before the home directory in it', async (t) => {
  const { home, root } = await scratchRepo(t);
  await writeTree(root, { 'image.bin': `\0\n${home}/a\0`, 'packed.bin': `\0main${home}/a\0` });

  assertHits(await runCheck(root, home), [
    './image.bin: binary file names the home directory',
    './packed.bin: binary file names the home directory',
  ]);
});

test('a clean tree prints nothing and exits 0', async (t) => {
  const { home, root } = await scratchRepo(t);
  await writeTree(root, { 'notes.txt': 'nothing machine-local here\n', 'sub/new.md': '~/notes\n' });
  await runGit(root, ['add', 'notes.txt']);

  assertHits(await runCheck(root, home), []);
});

test('a run from a subdirectory reports a hit elsewhere in the tree', async (t) => {
  const { home, root } = await scratchRepo(t);
  await writeTree(root, { 'other/notes.txt': `${home}/a\n`, 'sub/clean.txt': 'none\n' });

  assertHits(await runCheck(join(root, 'sub'), home), [`./other/notes.txt:1:${home}/a`]);
});

test('an ignored file is silent', async (t) => {
  const { home, root } = await scratchRepo(t);
  await writeTree(root, {
    '.gitignore': '*.log\ncache/\n',
    'run.log': `${home}/a\n`,
    'cache/entry.txt': `${home}/a\n`,
    'loud.txt': `${home}/a\n`,
  });

  assertHits(await runCheck(root, home), [`./loud.txt:1:${home}/a`]);
});

test('the permission profile at the root is silent, untracked and tracked, and one below the root is not', async (t) => {
  const { home, root } = await scratchRepo(t);
  const nested = `nested/${PROFILE}`;
  await writeTree(root, { [PROFILE]: `${home}/a\n`, [nested]: `${home}/a\n` });
  const expected = [`./${nested}:1:${home}/a`];

  assertHits(await runCheck(root, home), expected);
  await runGit(root, ['add', '--force', PROFILE]);
  assertHits(await runCheck(root, home), expected);
});

test('a symbolic link, a tracked path below a linked directory and a tracked file missing from disk are silent', async (t) => {
  const { home, root } = await scratchRepo(t);
  const outside = join(home, 'outside');
  await writeTree(outside, { f: `${home}/a\n` });
  await writeTree(root, {
    'd/f': 'none\n',
    'deleted.txt': `${home}/a\n`,
    'loud.txt': `${home}/a\n`,
  });
  await symlink(join(outside, 'f'), join(root, 'link.txt'));
  await runGit(root, ['add', 'd/f', 'deleted.txt', 'link.txt']);
  await rm(join(root, 'd'), { recursive: true });
  await symlink(outside, join(root, 'd'));
  await rm(join(root, 'deleted.txt'));

  assertHits(await runCheck(root, home), [`./loud.txt:1:${home}/a`]);
});

test('a longer directory name that starts with the home directory is silent', async (t) => {
  const { home, root } = await scratchRepo(t);
  await writeTree(root, {
    'names.txt': `${home}2/x\n${home}-b/x\n${home}.bak/x\n`,
    'loud.txt': `${home}/x\n`,
  });

  assertHits(await runCheck(root, home), [`./loud.txt:1:${home}/x`]);
});

test('a longer path that contains the home directory is silent, and a flag, an escape or a lone mark before it is not', async (t) => {
  const { home, root } = await scratchRepo(t);
  const loud = [
    `-I${home}/x`,
    `one\\n${home}/x`,
    `cc\\n-I${home}/x`,
    `curl -d @${home}/x`,
    `_${home}/x_`,
    `+${home}/x`,
  ];
  await writeTree(root, {
    'names.txt': `/mnt/backup${home}/x\n../..${home}/x\n`,
    'loud.txt': loud.map((line) => `${line}\n`).join(''),
  });

  assertHits(
    await runCheck(root, home),
    loud.map((line, index) => `./loud.txt:${index + 1}:${line}`),
  );
});

test('an argument, an empty HOME and a HOME of / each exit 2 with a line on stderr', async (t) => {
  const { home, root } = await scratchRepo(t);
  await writeTree(root, { 'notes.txt': `${home}/a\n` });

  assertCouldNotRun(await runCheck(root, home, ['notes.txt']));
  assertCouldNotRun(await runCheck(root, ''));
  assertCouldNotRun(await runCheck(root, '/'));
});

test('a directory outside any git checkout exits 2 with a line on stderr', async (t) => {
  const { home } = await scratchRepo(t);

  assertCouldNotRun(await runCheck(home, home));
});
