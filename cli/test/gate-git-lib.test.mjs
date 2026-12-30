/**
 * `scripts/lib/gate-git-lib.sh` → `gg_git_is_shim`, `gg_link_real_git` and `gg_use_real_git`, and
 * `scripts/run-gates.sh`'s call of the last.
 *
 * **The rule this suite enforces: only `git` changes, and a failed lookup never stops the caller.**
 * Where `git` is `/usr/bin/git` on Darwin, the real binary is linked as the only entry of one
 * directory put first on `PATH`; on any failure `PATH` is byte-identical, that directory is absent
 * and the reason is given; everywhere else nothing changes. Both linking functions always return 0:
 * `gg_use_real_git` prints the outcome, and `gg_link_real_git` prints nothing and leaves it in
 * `GG_REAL_GIT` or `GG_GIT_REASON`, the other one empty. `gg_git_is_shim` answers by its status alone
 * and never calls `xcrun`.
 *
 * Each case sources a copy of the library in one `bash` process under its own `os.tmpdir()`
 * directory, removed in process, with `PATH` a stub directory (`uname`, `xcrun`), then
 * `/usr/bin:/bin`. The cases that need `git` to be the shim need only a file at `/usr/bin/git`, so
 * they run on Linux too, and are skipped on a host without one. The suite reads two fixed files and
 * is therefore not a tree guard.
 *
 * Deliberately not covered: Apple's real shim, the real `xcrun`, a whole Run gates round, and
 * `scripts/python-service.sh`'s use of the library (`cli/test/python-service.test.mjs`).
 */

import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';
import { copyFile, mkdir, mkdtemp, readFile, realpath, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';

import { runBash, WORKSPACE_ROOT } from './helpers/fixture.mjs';

const GIT_LIB = join(WORKSPACE_ROOT, 'scripts', 'lib', 'gate-git-lib.sh');
const RUN_GATES = join(WORKSPACE_ROOT, 'scripts', 'run-gates.sh');

const NEEDS_SHIM_PATH = { skip: existsSync('/usr/bin/git') ? false : 'this host has no /usr/bin/git' };

const NOT_FOUND = "run-gates: git: could not find the real git behind Apple's /usr/bin/git shim (";

const DRIVER = `
. "$1/gate-git-lib.sh" || exit 99
answers() { for c in bash sed awk python3; do printf '%s=%s;' "$c" "$(command -v "$c")"; done; }
path_before="$PATH"
answers_before="$(answers)"
GG_REAL_GIT=stale GG_GIT_REASON=stale
"$2" "$1/git-bin" >"$1/said" 2>&1
rc=$?
echo "real=$GG_REAL_GIT reason=$GG_GIT_REASON" >"$1/vars"
echo "rc=$rc"
[ "$PATH" = "$path_before" ] && echo "path=same" || echo "path=$PATH"
[ "$(answers)" = "$answers_before" ] && echo "answers=same" || echo "answers=$(answers)"
echo "git=$(command -v git)"
# Only through the link: any other answer here is the host's own git, Apple's shim on a Mac.
[ "$(command -v git)" = "$1/git-bin/git" ] && echo "child=$(bash -c 'git --version')"
echo "link_dir=$([ -e "$1/git-bin" ] && ls -A "$1/git-bin" || echo absent)"
`;

const script = (body) => `#!/bin/sh\n${body}\n`;

/**
 * Drive one function of the library once.
 *
 * @param {string} [options.call] the function's name
 * @param {string} options.uname what the `uname` stub prints
 * @param {(real: string) => string} [options.xcrun] the stub's body, given the stub git's path
 * @param {string} [options.gitBody] the body of the git `xcrun` names
 * @param {boolean} [options.otherGit] put another `git` ahead of `/usr/bin`
 */
async function drive(
  t,
  { call = 'gg_use_real_git', uname, xcrun = (real) => `echo '${real}'`, gitBody = 'echo real-git', otherGit = false },
) {
  const root = await realpath(await mkdtemp(join(tmpdir(), 'gate-git-lib-')));
  t.after(() => rm(root, { recursive: true, force: true }));
  const stubs = join(root, 'stubs');
  const realDir = join(root, 'Real Xcode', 'bin');
  const real = join(realDir, 'git');
  await mkdir(stubs);
  await mkdir(realDir, { recursive: true });
  const exec = { mode: 0o755 };
  await writeFile(real, script(gitBody), exec);
  await writeFile(join(realDir, 'python3'), script('echo real-python3'), exec);
  await writeFile(join(stubs, 'uname'), script(`echo ${uname}`), exec);
  await writeFile(join(stubs, 'xcrun'), script(`echo "$*" >>'${root}/xcrun.log'\n${xcrun(real)}`), exec);
  if (otherGit) await writeFile(join(stubs, 'git'), script('echo other-git'), exec);
  await copyFile(GIT_LIB, join(root, 'gate-git-lib.sh'));
  await writeFile(join(root, 'driver.sh'), DRIVER);

  const path = `${stubs}:/usr/bin:/bin`;
  const r = await runBash(root, [join(root, 'driver.sh'), root, call], { PATH: path });
  assert.equal(r.status, 0, r.stderr);
  const state = Object.fromEntries(
    r.stdout
      .trimEnd()
      .split('\n')
      .map((l) => [l.slice(0, l.indexOf('=')), l.slice(l.indexOf('=') + 1)]),
  );
  const xcrunLog = join(root, 'xcrun.log');
  return {
    state,
    path,
    real,
    linkDir: join(root, 'git-bin'),
    said: await readFile(join(root, 'said'), 'utf8'),
    vars: await readFile(join(root, 'vars'), 'utf8'),
    xcrunCalls: existsSync(xcrunLog) ? await readFile(xcrunLog, 'utf8') : '',
  };
}

test('the shim is replaced by a link to the git xcrun names, and nothing else changes', NEEDS_SHIM_PATH, async (t) => {
  const r = await drive(t, { uname: 'Darwin' });
  assert.deepEqual(r.state, {
    rc: '0',
    path: `${r.linkDir}:${r.path}`,
    answers: 'same',
    git: `${r.linkDir}/git`,
    child: 'real-git',
    link_dir: 'git',
  });
  assert.equal(r.said, `run-gates: git: using ${r.real} instead of Apple's /usr/bin/git shim\n`);
  assert.equal(r.xcrunCalls, '--find git\n');
});

for (const [name, options] of [
  ['a host that is not Darwin', { uname: 'Linux' }],
  ['another git ahead of /usr/bin on PATH', { uname: 'Darwin', otherGit: true }],
]) {
  test(`nothing changes and xcrun is not called: ${name}`, async (t) => {
    const r = await drive(t, options);
    assert.equal(r.state.rc, '0');
    assert.equal(r.state.path, 'same');
    assert.equal(r.state.link_dir, 'absent');
    assert.equal(r.said, '');
    assert.equal(r.xcrunCalls, '');
  });
}

// The reason in each line shows that the case failed at its own step, not at an earlier one.
for (const [name, reason, options] of [
  ['xcrun exits 1', 'xcrun --find git failed', { xcrun: () => 'exit 1' }],
  ['xcrun names the shim', 'xcrun named the shim itself', { xcrun: () => 'echo /usr/bin/git' }],
  [
    'xcrun names a missing path',
    'xcrun named a path that is not an executable file',
    { xcrun: (real) => `echo '${real}-missing'` },
  ],
  ['the git xcrun names exits 1', 'the git xcrun named does not run', { gitBody: 'exit 1' }],
]) {
  test(`a failed lookup leaves PATH alone and says why: ${name}`, NEEDS_SHIM_PATH, async (t) => {
    const r = await drive(t, { uname: 'Darwin', ...options });
    assert.equal(r.state.rc, '0');
    assert.equal(r.state.path, 'same');
    assert.equal(r.state.link_dir, 'absent');
    assert.ok(r.said.startsWith(`${NOT_FOUND}${reason})`), r.said);
    assert.equal(r.said.split('\n').length, 2, 'one line is printed');
  });
}

for (const [name, rc, options, need] of [
  ['0 for the shim', '0', { uname: 'Darwin' }, NEEDS_SHIM_PATH],
  ['1 on a host that is not Darwin', '1', { uname: 'Linux' }, {}],
  ['1 with another git ahead of /usr/bin on PATH', '1', { uname: 'Darwin', otherGit: true }, {}],
]) {
  test(`gg_git_is_shim returns ${name}, prints nothing and calls no xcrun`, need, async (t) => {
    const r = await drive(t, { call: 'gg_git_is_shim', ...options });
    assert.equal(r.state.rc, rc);
    assert.equal(r.state.path, 'same');
    assert.equal(r.state.link_dir, 'absent');
    assert.equal(r.said, '');
    assert.equal(r.xcrunCalls, '');
  });
}

test('gg_link_real_git links the real git, names it in GG_REAL_GIT and prints nothing', NEEDS_SHIM_PATH, async (t) => {
  const r = await drive(t, { call: 'gg_link_real_git', uname: 'Darwin' });
  assert.deepEqual(r.state, {
    rc: '0',
    path: `${r.linkDir}:${r.path}`,
    answers: 'same',
    git: `${r.linkDir}/git`,
    child: 'real-git',
    link_dir: 'git',
  });
  assert.equal(r.vars, `real=${r.real} reason=\n`);
  assert.equal(r.said, '');
});

for (const [name, reason, options, need] of [
  ['a failed lookup', 'xcrun --find git failed', { uname: 'Darwin', xcrun: () => 'exit 1' }, NEEDS_SHIM_PATH],
  ['a host without the shim', '', { uname: 'Linux' }, {}],
]) {
  test(`gg_link_real_git changes nothing and prints nothing: ${name}`, need, async (t) => {
    const r = await drive(t, { call: 'gg_link_real_git', ...options });
    assert.equal(r.state.rc, '0');
    assert.equal(r.state.path, 'same');
    assert.equal(r.state.link_dir, 'absent');
    assert.equal(r.vars, `real= reason=${reason}\n`);
    assert.equal(r.said, '');
  });
}

test('run-gates.sh calls gg_use_real_git before its first git command', async () => {
  // A source assertion, the last resort: only a whole round reaches the call, and this suite runs none.
  const lines = (await readFile(RUN_GATES, 'utf8')).split('\n').map((l) => l.trim());
  const call = lines.findIndex((l) => l.startsWith('gg_use_real_git '));
  const firstGit = lines.findIndex((l) => !l.startsWith('#') && /(?:^|[\s;&|(!])git\s+[-a-z]/.test(l));
  assert.notEqual(call, -1, 'scripts/run-gates.sh does not call gg_use_real_git');
  assert.notEqual(firstGit, -1, 'found no line of scripts/run-gates.sh that runs git');
  assert.ok(call < firstGit, `git runs before gg_use_real_git: ${lines[firstGit]}`);
});
