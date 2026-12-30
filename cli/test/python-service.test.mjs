/**
 * `scripts/python-service.sh` — the one route to this repository's Python toolchain, driven from a
 * throwaway fixture with a recording `uv` stub first on `PATH`.
 *
 * **The rule this suite enforces: one wrapper reaches the Python packages, every write it causes
 * lands inside the selected package directory or in `uv`'s own temporary cache — never under `HOME`
 * or `XDG_CACHE_HOME` — the package is a row of a closed table, and `provision` lets a host with no
 * `uv` bootstrap (`SKIPPED`, exit 0) while the legs still exit 3 (`BLOCKED`); `probe` runs only a `.py`
 * file inside the state directory's `scratch/` and passes that file's status through, and `check`
 * grades an unprovisioned leg as exit 3, never as a failure; `test --workers <n>` runs pytest on
 * <n> workers for the `devscene-flow-host` row only, and exits 3 when the environment holds no
 * `pytest-xdist`.** The table has four rows,
 * and a row with no console script or no compose project refuses `run` / `container-test` with exit 2
 * before calling `uv`; `provision` syncs every row, in table order. That is what makes
 * gate 13 runnable in a run copy, whose sandboxes allow writes to the copy and a temporary
 * directory only. The read-only legs carry `--no-cache`; provisioning does not.
 *
 * **Where `git` is Apple's `/usr/bin/git` shim, the script and all it starts run on the real `git`,
 * and only `git` changes:** the link is alone in a directory under `TMPDIR` that is gone when the
 * script exits, a failed lookup costs one stderr line and leaves the exit status alone, and on any
 * other host nothing is created or printed.
 *
 * Every case runs the fixture's own copy of the script from outside the fixture repository, with
 * `HOME` and `XDG_CACHE_HOME` each a fresh empty directory and an inherited `UV_PROJECT_ENVIRONMENT`
 * pointing at a decoy under `HOME`, so a case proves the wrapper's own value wins. `WORKSPACE_ROOT`
 * is only where the script is read from. The shim cases stub `uname` and `xcrun`, so they need only a
 * file at `/usr/bin/git`: they run on Linux too, and are skipped on a host without one.
 *
 * Deliberately not covered:
 * - **The real `uv` under the two sandboxes.** That evidence is gate 13 itself, run in a run copy
 *   bootstrapped with `provision`.
 * - **`container-test` against a real Docker daemon.** No case here starts a service
 *   (`.claude/context/cli.md` → `## What "done" means here`); only its no-`docker` exit, and its exit
 *   and teardown when a stub `docker` fails `up`, are pinned.
 * - **Apple's real shim, the real `xcrun`, and a whole Run gates round.** The library's own cases are
 *   `cli/test/gate-git-lib.test.mjs`.
 * - **The real `uv` running a real probe.** That evidence is a `probe` call against the real
 *   toolchain, made by the change that added the verb and by a reviewer using it.
 * - **The F15 placeholder itself.** Only a bubblewrap host mounts `<scriptsDir>/.git`; here the
 *   probe fixture places the root through `hr_script_root` and the script-only one through the bare
 *   `git rev-parse` fallback, and neither meets the placeholder.
 */

import assert from 'node:assert/strict';
import { accessSync, constants, existsSync, readFileSync, statSync } from 'node:fs';
import { chmod, copyFile, mkdir, mkdtemp, readdir, readFile, readlink, realpath, rm, symlink, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { delimiter, join, resolve } from 'node:path';
import test from 'node:test';

import { runBash, runGit, WORKSPACE_ROOT } from './helpers/fixture.mjs';

const SCRIPT = join(WORKSPACE_ROOT, 'scripts', 'python-service.sh');
const PACKAGE = 'docs-retrieval-service';
const LIBRARY = 'graphscene';
const RUNTIME = 'devscene-flow-host';
const REPORT = 'devscene-run-report';
/** The table's rows, in table order. */
const ROWS = [PACKAGE, LIBRARY, RUNTIME, REPORT];
const CONSOLE_SCRIPT = 'devscene-docs-retrieval';
const OTHER_PACKAGE = 'other-package';
const LEG_PREFIX = ['run', '--frozen', '--no-sync', '--no-cache'];
const UNKNOWN_PACKAGE_LINE = (dir) =>
  `python-service: unknown package '${dir}'; the packages are: ${PACKAGE}, ${LIBRARY}, ${RUNTIME}, ${REPORT}`;
const USAGE_PREFIX = 'usage: bash scripts/python-service.sh [--package <dir>] ';

/**
 * The tools the wrapper, the stub and the library's scratch-path test reach on `PATH`; `bash`
 * because `runBash` resolves it there. `git` is not here: {@link buildFixture} links it.
 */
const BASE_TOOLS = ['bash', 'cksum', 'awk', 'dirname', 'mkdir', 'jq', 'basename'];

const GIT_LIBRARY_SOURCE = join(WORKSPACE_ROOT, 'scripts', 'lib', 'gate-git-lib.sh');
const LIBRARY_SOURCE = join(WORKSPACE_ROOT, 'scripts', 'lib', 'harness-run-lib.sh');
const STATE_DIR = 'state';
const SCRATCH = `${STATE_DIR}/scratch`;
const PROBE = `${SCRATCH}/probe.py`;

/**
 * The four values the stub records per call. `pwd -P` because the wrapper `cd`s to the physical
 * root `git` answers with. A second log takes the `git` the call resolves, what that directory holds,
 * and the wrapper's link directories that exist under `TMPDIR` while the call runs.
 */
const UV_STUB = [
  '#!/bin/bash',
  '{',
  "  printf 'cwd\\t%s\\n' \"$(pwd -P)\"",
  '  for name in UV_PROJECT_ENVIRONMENT RUFF_CACHE_DIR MYPY_CACHE_DIR PYTHONDONTWRITEBYTECODE; do',
  "    printf 'env\\t%s\\t%s\\n' \"$name\" \"${!name-<unset>}\"",
  '  done',
  '  for arg in "$@"; do',
  "    printf 'arg\\t%s\\n' \"$arg\"",
  '  done',
  "  printf 'end\\n'",
  '} >> "$FAKE_UV_LOG"',
  '(',
  '  shopt -s nullglob dotglob',
  '  git="$(command -v git)"',
  '  beside=("${git%/*}"/*)',
  '  made=("${TMPDIR:-/tmp}"/devscene-python-git.*)',
  "  printf '%s\\t%s\\t%s\\n' \"$git\" \"${beside[*]##*/}\" \"${made[*]}\"",
  ') >> "$FAKE_UV_GIT_LOG"',
  'if [ "${1-}" = sync ]; then',
  '  mkdir -p "$UV_PROJECT_ENVIRONMENT" && : > "$UV_PROJECT_ENVIRONMENT/pyvenv.cfg"',
  'fi',
  'exit "${FAKE_UV_STATUS:-0}"',
  '',
].join('\n');

/**
 * `/usr/bin` and `/bin`, plus the directory of any {@link BASE_TOOLS} entry neither holds, resolved
 * on the runner's own `PATH`. {@link buildFixture} puts its `git` link directory before these. A case
 * needing `uv` or `docker` absent checks the result with {@link resolveOnBase} and skips when it
 * resolves one.
 */
function basePath() {
  const dirs = ['/usr/bin', '/bin'];
  const hostDirs = (process.env.PATH ?? '').split(delimiter).filter(Boolean);
  for (const tool of BASE_TOOLS) {
    if (dirs.some((dir) => existsSync(join(dir, tool)))) continue;
    const found = hostDirs.find((dir) => existsSync(join(dir, tool)));
    assert.ok(found !== undefined, `fixture setup: ${tool} is on neither /usr/bin, /bin nor PATH`);
    dirs.push(found);
  }
  return dirs.join(delimiter);
}

/** The first executable `git` on the runner's own `PATH`, as an absolute path. */
function runnerGit() {
  const candidates = (process.env.PATH ?? '').split(delimiter).filter(Boolean).map((dir) => resolve(dir, 'git'));
  const found = candidates.find((path) => {
    try {
      accessSync(path, constants.X_OK);
      return statSync(path).isFile();
    } catch {
      return false;
    }
  });
  assert.ok(found !== undefined, 'fixture setup: no executable git on PATH');
  return found;
}

/** The path `tool` resolves to on `pathValue`, or `undefined`. */
function resolveOnBase(tool, pathValue) {
  const dir = pathValue.split(delimiter).find((entry) => existsSync(join(entry, tool)));
  return dir === undefined ? undefined : join(dir, tool);
}

/**
 * One case's fixture: a git repository holding the script, every table row's package and a Python
 * package that is not a row, beside a `bin/uv` stub, an empty `HOME`, an empty `XDG_CACHE_HOME` and
 * the stub's call log — all under one `realpath`-resolved directory under `os.tmpdir()`.
 *
 * `base` starts with a directory holding only a link to {@link runnerGit}: on macOS `/usr/bin/git` is
 * Apple's shim, and the real `git`'s own directory could also hold a `uv` or a `docker`.
 *
 * `withLibrary` adds what `probe` needs: the library beside the script, a `devscene.config.json`
 * it resolves, and `<stateDir>/scratch/` holding {@link PROBE} and a `.mjs` sibling. Without it the
 * script finds no library, so the root is placed by the bare `git rev-parse` fallback.
 *
 * `shim` makes `git` resolve to `/usr/bin/git`: `gate-git-lib.sh` beside the script, no `git` link on
 * `base`, `TMPDIR` a fixture directory, and `uname` and `xcrun` stubs beside `uv`. `xcrun` logs its
 * call and names a stub `git` that logs its arguments and runs {@link runnerGit}. `shim.uname` is what
 * `uname` prints, `shim.xcrunFails` makes `xcrun` exit 1, and `shim.otherGit` puts the stub `git`
 * ahead of `/usr/bin`, as a Run gates round does.
 */
async function buildFixture(t, { withLibrary = false, shim } = {}) {
  const root = await realpath(await mkdtemp(join(tmpdir(), 'python-service-')));
  t.after(() => rm(root, { recursive: true, force: true }));
  const repo = join(root, 'repo');
  const bin = join(root, 'bin');
  const home = join(root, 'home');
  const cache = join(root, 'xdg-cache');
  for (const dir of [repo, bin, home, cache, join(repo, 'scripts'), join(repo, PACKAGE), join(repo, LIBRARY), join(repo, RUNTIME), join(repo, REPORT), join(repo, OTHER_PACKAGE)]) {
    await mkdir(dir, { recursive: true });
  }
  await runGit(repo, ['init', '-q']);
  const script = join(repo, 'scripts', 'python-service.sh');
  await copyFile(SCRIPT, script);
  await writeFile(join(repo, PACKAGE, 'pyproject.toml'), `[project]\nname = "${PACKAGE}"\n`, 'utf8');
  await writeFile(join(repo, LIBRARY, 'pyproject.toml'), `[project]\nname = "${LIBRARY}"\n`, 'utf8');
  await writeFile(join(repo, RUNTIME, 'pyproject.toml'), `[project]\nname = "${RUNTIME}"\n`, 'utf8');
  await writeFile(join(repo, REPORT, 'pyproject.toml'), `[project]\nname = "${REPORT}"\n`, 'utf8');
  await writeFile(join(repo, OTHER_PACKAGE, 'pyproject.toml'), `[project]\nname = "${OTHER_PACKAGE}"\n`, 'utf8');
  await writeFile(join(repo, OTHER_PACKAGE, 'uv.lock'), 'version = 1\n', 'utf8');
  if (withLibrary) {
    await mkdir(join(repo, 'scripts', 'lib'), { recursive: true });
    await copyFile(LIBRARY_SOURCE, join(repo, 'scripts', 'lib', 'harness-run-lib.sh'));
    const config = { version: 1, defaultBranch: 'main', stateDir: STATE_DIR };
    await writeFile(join(repo, 'devscene.config.json'), `${JSON.stringify(config, null, 2)}\n`, 'utf8');
    await mkdir(join(repo, SCRATCH), { recursive: true });
    await writeFile(join(repo, PROBE), 'print("probe")\n', 'utf8');
    await writeFile(join(repo, SCRATCH, 'probe.mjs'), 'console.log("probe");\n', 'utf8');
    await writeFile(join(repo, 'outside.py'), 'print("outside")\n', 'utf8');
  }
  await writeFile(join(bin, 'uv'), UV_STUB, 'utf8');
  await chmod(join(bin, 'uv'), 0o755);
  const gitBin = join(root, 'git-bin');
  await mkdir(gitBin);
  await symlink(runnerGit(), join(gitBin, 'git'));
  const realGitDir = join(root, 'real-git');
  const realGit = join(realGitDir, 'git');
  const tmp = join(root, 'tmp');
  const gitLog = join(root, 'git-calls.log');
  const xcrunLog = join(root, 'xcrun-calls.log');
  let gitDirs = [gitBin];
  if (shim !== undefined) {
    gitDirs = shim.otherGit ? [realGitDir] : [];
    await mkdir(join(repo, 'scripts', 'lib'), { recursive: true });
    await copyFile(GIT_LIBRARY_SOURCE, join(repo, 'scripts', 'lib', 'gate-git-lib.sh'));
    await mkdir(realGitDir);
    await mkdir(tmp);
    const stubs = [
      [realGit, `echo "$*" >>'${gitLog}'\nexec '${runnerGit()}' "$@"`],
      [join(bin, 'uname'), `echo ${shim.uname ?? 'Darwin'}`],
      [join(bin, 'xcrun'), `echo "$*" >>'${xcrunLog}'\n${shim.xcrunFails ? 'exit 1' : `echo '${realGit}'`}`],
    ];
    for (const [path, body] of stubs) await writeFile(path, `#!/bin/sh\n${body}\n`, { mode: 0o755 });
  }
  const base = [...gitDirs, basePath()].join(delimiter);
  const log = join(root, 'uv-calls.log');
  const uvGitLog = join(root, 'uv-git.log');

  /** Runs the wrapper from `root`, outside the repository, with the stub first unless `noUv`. */
  const runScript = (args, { env = {}, noUv = false } = {}) =>
    runBash(root, [script, ...args], {
      HOME: home,
      XDG_CACHE_HOME: cache,
      UV_PROJECT_ENVIRONMENT: join(home, 'decoy-venv'),
      FAKE_UV_LOG: log,
      FAKE_UV_GIT_LOG: uvGitLog,
      ...(shim === undefined ? {} : { TMPDIR: tmp }),
      PATH: noUv ? base : `${bin}${delimiter}${base}`,
      ...env,
    });

  /** The stub's records since the last call, then an empty log. */
  const takeCalls = async () => {
    if (!existsSync(log)) return [];
    const text = await readFile(log, 'utf8');
    await rm(log, { force: true });
    return text
      .split('end\n')
      .filter((chunk) => chunk !== '')
      .map((chunk) => {
        const call = { cwd: undefined, env: {}, argv: [] };
        for (const line of chunk.split('\n').filter(Boolean)) {
          const [kind, ...rest] = line.split('\t');
          if (kind === 'cwd') call.cwd = rest.join('\t');
          else if (kind === 'env') call.env[rest[0]] = rest.slice(1).join('\t');
          else if (kind === 'arg') call.argv.push(rest.join('\t'));
        }
        return call;
      });
  };

  /** The lines of one log since the last call, then no log. */
  const takeLines = async (path) => {
    if (!existsSync(path)) return [];
    const text = await readFile(path, 'utf8');
    await rm(path, { force: true });
    return text.split('\n').slice(0, -1);
  };

  /** What each `uv` call since the last call saw of `git` and of the wrapper's link directories. */
  const takeGitSeen = async () =>
    (await takeLines(uvGitLog)).map((line) => {
      const [git, beside, made] = line.split('\t');
      return { git, beside, made };
    });
  const takeGitCalls = () => takeLines(gitLog);
  const takeXcrunCalls = () => takeLines(xcrunLog);

  /** The wrapper's link directories left under `TMPDIR`, where Apple's tools may write other entries. */
  const linkDirsLeft = async () => (await readdir(tmp)).filter((name) => name.startsWith('devscene-python-git.'));

  const plantVenv = async (pkg = PACKAGE) => {
    await mkdir(join(repo, pkg, '.venv'), { recursive: true });
    await writeFile(join(repo, pkg, '.venv', 'pyvenv.cfg'), 'home = /nowhere\n', 'utf8');
  };

  const plantXdist = (pkg) =>
    mkdir(join(repo, pkg, '.venv', 'lib', 'python3.11', 'site-packages', 'xdist'), { recursive: true });

  return {
    root,
    repo,
    bin,
    home,
    cache,
    base,
    gitBin,
    tmp,
    realGit,
    runScript,
    takeCalls,
    takeLines,
    takeGitSeen,
    takeGitCalls,
    takeXcrunCalls,
    linkDirsLeft,
    plantVenv,
    plantXdist,
  };
}

/** The working directory and four environment values every `uv` call for `pkg` must see. */
function expectedSite(repo, pkg = PACKAGE) {
  const dir = join(repo, pkg);
  return {
    cwd: dir,
    env: {
      UV_PROJECT_ENVIRONMENT: join(dir, '.venv'),
      RUFF_CACHE_DIR: join(dir, '.ruff_cache'),
      MYPY_CACHE_DIR: join(dir, '.mypy_cache'),
      PYTHONDONTWRITEBYTECODE: '1',
    },
  };
}

function assertCalls(calls, repo, argvs, context, pkg = PACKAGE) {
  const site = expectedSite(repo, pkg);
  assert.deepEqual(
    calls,
    argvs.map((argv) => ({ ...site, argv })),
    `${context}: recorded uv calls`,
  );
}

/** No recorded value starts with `HOME` or `XDG_CACHE_HOME`, and both are still empty. */
async function assertNothingUnderHome(fixture, calls) {
  for (const call of calls) {
    for (const value of [call.cwd, ...Object.values(call.env), ...call.argv]) {
      for (const forbidden of [fixture.home, fixture.cache]) {
        assert.ok(!value.startsWith(forbidden), `a uv call carries ${JSON.stringify(value)}, under ${forbidden}`);
      }
    }
  }
  assert.deepEqual(await readdir(fixture.home), [], 'HOME was written');
  assert.deepEqual(await readdir(fixture.cache), [], 'XDG_CACHE_HOME was written');
}

const LEGS = [
  { args: ['lint'], argvs: [[...LEG_PREFIX, 'ruff', 'check'], [...LEG_PREFIX, 'ruff', 'format', '--check']] },
  { args: ['typecheck'], argvs: [[...LEG_PREFIX, 'mypy']] },
  { args: ['test', 'tests/a.py', 'tests/b.py'], argvs: [[...LEG_PREFIX, 'pytest', 'tests/a.py', 'tests/b.py']] },
  { args: ['test'], argvs: [[...LEG_PREFIX, 'pytest']] },
  { args: ['run', 'serve', '--port', '1'], argvs: [[...LEG_PREFIX, CONSOLE_SCRIPT, 'serve', '--port', '1']] },
];

const LEG_NAMES = [['lint'], ['typecheck'], ['test'], ['run']];

test('the legs, provisioned: each records its argv, the package directory and the four values, by default and under --package', async (t) => {
  const fixture = await buildFixture(t);
  await fixture.plantVenv();
  const all = [];
  for (const prefix of [[], ['--package', PACKAGE]]) {
    for (const leg of LEGS) {
      const args = [...prefix, ...leg.args];
      const result = await fixture.runScript(args);
      assert.equal(result.status, 0, `${args.join(' ')}: ${result.stderr}`);
      const calls = await fixture.takeCalls();
      assertCalls(calls, fixture.repo, leg.argvs, args.join(' '));
      all.push(...calls);
    }
  }
  await assertNothingUnderHome(fixture, all);
});

for (const row of [LIBRARY, RUNTIME, REPORT]) {
  test(`the legs under --package ${row}: each records its argv, ${row}/ and its four values`, async (t) => {
    const fixture = await buildFixture(t);
    await fixture.plantVenv(row);
    const all = [];
    for (const leg of LEGS.filter((entry) => entry.args[0] !== 'run').concat([
      { args: ['test', 'tests/a.py'], argvs: [[...LEG_PREFIX, 'pytest', 'tests/a.py']] },
    ])) {
      const args = ['--package', row, ...leg.args];
      const result = await fixture.runScript(args);
      assert.equal(result.status, 0, `${args.join(' ')}: ${result.stderr}`);
      const calls = await fixture.takeCalls();
      assertCalls(calls, fixture.repo, leg.argvs, args.join(' '), row);
      all.push(...calls);
    }
    await assertNothingUnderHome(fixture, all);
  });

  test(`run, container-test and sync --with-models under --package ${row} exit 2 with the row's refusal line and call no uv`, async (t) => {
    const fixture = await buildFixture(t);
    await fixture.plantVenv(row);
    const refusals = [
      [['--package', row, 'run', 'serve'], `python-service: package '${row}' has no console script`],
      [['--package', row, 'container-test'], `python-service: package '${row}' has no container tests`],
      [['--package', row, 'sync', '--with-models'], `python-service: package '${row}' has no models extra`],
    ];
    for (const [args, line] of refusals) {
      const result = await fixture.runScript(args);
      assert.equal(result.status, 2, `${args.join(' ')}: ${result.stderr}`);
      const lines = result.stderr.split('\n').filter(Boolean);
      assert.equal(lines[0], line, result.stderr);
      assert.ok(lines[1]?.startsWith(USAGE_PREFIX), `no usage line: ${result.stderr}`);
      assert.equal(lines.length, 2, result.stderr);
      assert.deepEqual(await fixture.takeCalls(), [], `${args.join(' ')} called uv`);
    }
  });
}

test("git on the fixture's base PATH is the link to the runner's own git, alone in its directory", async (t) => {
  const { base, gitBin } = await buildFixture(t);
  const link = join(gitBin, 'git');
  assert.equal(resolveOnBase('git', base), link);
  assert.equal(await readlink(link), runnerGit());
  assert.deepEqual(await readdir(gitBin), ['git']);
});

test(`test --workers under --package ${RUNTIME}: one parallel pytest call, paths forwarded, and a failing one exits 1`, async (t) => {
  const fixture = await buildFixture(t);
  await fixture.plantVenv(RUNTIME);
  await fixture.plantXdist(RUNTIME);
  const parallel = [...LEG_PREFIX, 'pytest', '-n', '4', '-rsfE'];
  const all = [];
  for (const [paths, env, status] of [
    [[], {}, 0],
    [['tests/a.py'], {}, 0],
    [[], { FAKE_UV_STATUS: '5' }, 1],
  ]) {
    const args = ['--package', RUNTIME, 'test', '--workers', '4', ...paths];
    const result = await fixture.runScript(args, { env });
    assert.equal(result.status, status, `${args.join(' ')}: ${result.stderr}`);
    const calls = await fixture.takeCalls();
    assertCalls(calls, fixture.repo, [[...parallel, ...paths]], args.join(' '), RUNTIME);
    all.push(...calls);
  }
  await assertNothingUnderHome(fixture, all);
});

test('test --workers exits 3 and calls no uv with no environment, and with one that holds no pytest-xdist', async (t) => {
  const fixture = await buildFixture(t);
  const args = ['--package', RUNTIME, 'test', '--workers', '4'];

  const bare = await fixture.runScript(args);
  assert.equal(bare.status, 3, bare.stderr);
  assert.match(bare.stderr, /no synced environment/, bare.stderr);
  assert.deepEqual(await fixture.takeCalls(), []);

  await fixture.plantVenv(RUNTIME);
  const noXdist = await fixture.runScript(args);
  assert.equal(noXdist.status, 3, noXdist.stderr);
  const lines = noXdist.stderr.split('\n').filter(Boolean);
  assert.equal(lines.length, 1, noXdist.stderr);
  assert.ok(lines[0].includes('has no pytest-xdist'), noXdist.stderr);
  assert.ok(lines[0].includes('bash scripts/python-service.sh provision'), noXdist.stderr);
  assert.deepEqual(await fixture.takeCalls(), []);
});

test('test --workers without a positive whole number, or on a row with no parallel tests, exits 2 and calls no uv', async (t) => {
  const fixture = await buildFixture(t);
  for (const row of ROWS) {
    await fixture.plantVenv(row);
    await fixture.plantXdist(row);
  }
  const refusals = [
    ...[[], ['0'], ['-1'], ['x']].map((value) => [['--package', RUNTIME, 'test', '--workers', ...value], []]),
    ...ROWS.filter((row) => row !== RUNTIME).map((row) => [
      ['--package', row, 'test', '--workers', '4'],
      [`python-service: package '${row}' has no parallel tests`],
    ]),
  ];
  for (const [args, refusal] of refusals) {
    const result = await fixture.runScript(args);
    assert.equal(result.status, 2, `${args.join(' ')}: ${result.stderr}`);
    const lines = result.stderr.split('\n').filter(Boolean);
    assert.deepEqual(lines.slice(0, -1), refusal, result.stderr);
    assert.ok(lines.at(-1)?.startsWith(USAGE_PREFIX), `no usage line: ${result.stderr}`);
    assert.deepEqual(await fixture.takeCalls(), [], `${args.join(' ')} called uv`);
  }
});

test('a failing tool maps to exit 1, and lint runs both of its calls before failing', async (t) => {
  const fixture = await buildFixture(t);
  await fixture.plantVenv();
  const env = { FAKE_UV_STATUS: '5' };

  const testRun = await fixture.runScript(['test'], { env });
  assert.equal(testRun.status, 1, testRun.stderr);
  assertCalls(await fixture.takeCalls(), fixture.repo, [[...LEG_PREFIX, 'pytest']], 'test, failing');

  const lint = await fixture.runScript(['lint'], { env });
  assert.equal(lint.status, 1, lint.stderr);
  const calls = await fixture.takeCalls();
  assertCalls(calls, fixture.repo, LEGS[0].argvs, 'lint, failing');
  await assertNothingUnderHome(fixture, calls);
});

test('a directory that is not a table row, and a bare --package, exit 2 with the unknown-package line and call no uv', async (t) => {
  const fixture = await buildFixture(t);
  await fixture.plantVenv();
  await fixture.plantVenv(OTHER_PACKAGE);
  for (const [args, dir] of [[['--package', OTHER_PACKAGE, 'lint'], OTHER_PACKAGE], [['--package'], '']]) {
    const result = await fixture.runScript(args);
    assert.equal(result.status, 2, `${args.join(' ')}: ${result.stderr}`);
    const lines = result.stderr.split('\n').filter(Boolean);
    assert.equal(lines[0], UNKNOWN_PACKAGE_LINE(dir), result.stderr);
    assert.ok(lines[1]?.startsWith(USAGE_PREFIX), `no usage line: ${result.stderr}`);
    assert.equal(lines.length, 2, result.stderr);
    assert.deepEqual(await fixture.takeCalls(), [], `${args.join(' ')} called uv`);
  }
});

test('with uv present but no pyvenv.cfg, each leg exits 3 naming provision and calls no uv', async (t) => {
  const fixture = await buildFixture(t);
  for (const args of LEG_NAMES) {
    const result = await fixture.runScript(args);
    assert.equal(result.status, 3, `${args.join(' ')}: ${result.stderr}`);
    assert.match(result.stderr, /provision/, `${args.join(' ')}: ${result.stderr}`);
    assert.deepEqual(await fixture.takeCalls(), [], `${args.join(' ')} called uv`);
  }
});

test('with no uv on PATH, each leg exits 3', async (t) => {
  const fixture = await buildFixture(t);
  const realUv = resolveOnBase('uv', fixture.base);
  if (realUv !== undefined) {
    t.skip(`the base PATH resolves a real uv at ${realUv}`);
    return;
  }
  await fixture.plantVenv();
  for (const args of LEG_NAMES) {
    const result = await fixture.runScript(args, { noUv: true });
    assert.equal(result.status, 3, `${args.join(' ')}: ${result.stderr}`);
    assert.match(result.stderr, /provision/, `${args.join(' ')}: ${result.stderr}`);
  }
});

test('container-test with no docker on PATH exits 4', async (t) => {
  const fixture = await buildFixture(t);
  const realDocker = resolveOnBase('docker', fixture.base);
  if (realDocker !== undefined) {
    t.skip(`the base PATH resolves a real docker at ${realDocker}`);
    return;
  }
  await fixture.plantVenv();
  const result = await fixture.runScript(['container-test']);
  assert.equal(result.status, 4, result.stderr);
  assert.match(result.stderr, /SKIPPED/, result.stderr);
  assert.deepEqual(await fixture.takeCalls(), []);
});

test('provision syncs the rows in table order, each in its own directory, and reports a failure as exit 1', async (t) => {
  const fixture = await buildFixture(t);
  const sync = ['sync', '--frozen', '--group', 'dev'];
  const ok = await fixture.runScript(['provision']);
  assert.equal(ok.status, 0, ok.stderr);
  assert.equal(
    ok.stdout,
    'python-service: provisioned docs-retrieval-service\n' +
      'python-service: provisioned graphscene\n' +
      'python-service: provisioned devscene-flow-host\n' +
      'python-service: provisioned devscene-run-report\n',
  );
  const calls = await fixture.takeCalls();
  assert.equal(calls.length, ROWS.length, 'provision: one sync per row');
  ROWS.forEach((row, i) => assertCalls(calls.slice(i, i + 1), fixture.repo, [sync], `provision, ${row}`, row));
  await assertNothingUnderHome(fixture, calls);

  const failed = await fixture.runScript(['provision'], { env: { FAKE_UV_STATUS: '1' } });
  assert.equal(failed.status, 1, failed.stderr);
  const stderrLines = failed.stderr.split('\n');
  for (const row of ROWS) {
    assert.ok(stderrLines.includes(`python-service: provision: ${row} failed (exit 1)`), failed.stderr);
  }
});

test('provision with no uv on PATH prints one SKIPPED line, exits 0 and writes nothing in the fixture', async (t) => {
  const fixture = await buildFixture(t);
  const realUv = resolveOnBase('uv', fixture.base);
  if (realUv !== undefined) {
    t.skip(`the base PATH resolves a real uv at ${realUv}`);
    return;
  }
  // `--untracked-files=all` so a file created inside an untracked directory changes the listing.
  const status = ['status', '--porcelain', '--ignored', '--untracked-files=all'];
  const before = (await runGit(fixture.repo, status)).stdout;
  const result = await fixture.runScript(['provision'], { noUv: true });
  assert.equal(result.status, 0, result.stderr);
  const lines = result.stderr.split('\n').filter(Boolean);
  assert.equal(lines.length, 1, result.stderr);
  assert.ok(lines[0].includes('SKIPPED') && lines[0].includes('uv is not on PATH'), result.stderr);
  assert.equal((await runGit(fixture.repo, status)).stdout, before);
});

test('provision takes no argument and no --package', async (t) => {
  const fixture = await buildFixture(t);
  for (const args of [['provision', 'extra'], ['--package', PACKAGE, 'provision'], ['--package', LIBRARY, 'provision']]) {
    const result = await fixture.runScript(args);
    assert.equal(result.status, 2, `${args.join(' ')}: ${result.stderr}`);
    assert.deepEqual(await fixture.takeCalls(), [], `${args.join(' ')} called uv`);
  }
});

test('sync carries no --no-cache, and --with-models appends --extra models', async (t) => {
  const fixture = await buildFixture(t);
  const plain = await fixture.runScript(['sync']);
  assert.equal(plain.status, 0, plain.stderr);
  assertCalls(await fixture.takeCalls(), fixture.repo, [['sync', '--frozen', '--group', 'dev']], 'sync');

  const models = await fixture.runScript(['sync', '--with-models']);
  assert.equal(models.status, 0, models.stderr);
  assertCalls(
    await fixture.takeCalls(),
    fixture.repo,
    [['sync', '--frozen', '--group', 'dev', '--extra', 'models']],
    'sync --with-models',
  );
});

test(`probe, provisioned: one python call on the physical target, from the row's directory, by default and under --package ${LIBRARY}`, async (t) => {
  const fixture = await buildFixture(t, { withLibrary: true });
  await fixture.plantVenv();
  await fixture.plantVenv(LIBRARY);
  const target = join(fixture.repo, PROBE);
  const all = [];
  for (const [args, pkg] of [
    [['probe', PROBE, 'a', 'b'], PACKAGE],
    [['--package', LIBRARY, 'probe', target, 'a', 'b'], LIBRARY],
  ]) {
    const result = await fixture.runScript(args);
    assert.equal(result.status, 0, `${args.join(' ')}: ${result.stderr}`);
    const calls = await fixture.takeCalls();
    assertCalls(calls, fixture.repo, [[...LEG_PREFIX, 'python', target, 'a', 'b']], args.join(' '), pkg);
    all.push(...calls);
  }
  await assertNothingUnderHome(fixture, all);
});

test("probe passes the file's own exit status through", async (t) => {
  const fixture = await buildFixture(t, { withLibrary: true });
  await fixture.plantVenv();
  const result = await fixture.runScript(['probe', PROBE], { env: { FAKE_UV_STATUS: '7' } });
  assert.equal(result.status, 7, result.stderr);
  assert.equal((await fixture.takeCalls()).length, 1, 'probe: one uv call');
});

test('probe refuses a path outside scratch, a `..` path, an option, a non-.py file, an absent file and no argument with exit 2 and no uv call', async (t) => {
  const fixture = await buildFixture(t, { withLibrary: true });
  await fixture.plantVenv();
  const { repo } = fixture;
  const scratch = join(repo, SCRATCH);
  const dotdot = `${SCRATCH}/../scratch/probe.py`;
  const refusals = [
    [['probe', 'outside.py'], `python-service: probe: 'outside.py' resolves to '${repo}', outside '${scratch}' — refusing`],
    [['probe', dotdot], `python-service: probe: '${dotdot}' carries '..' — refusing, a scratch path names no parent`],
    [['probe', '-c'], "python-service: probe: '-c' is an option, not a file — refusing, a probe takes no inline program"],
    [['probe', `${SCRATCH}/probe.mjs`], "python-service: probe: 'probe.mjs' is not a .py file — refusing"],
    [['probe', `${SCRATCH}/absent.py`], `python-service: probe: '${join(scratch, 'absent.py')}' is not a readable regular file`],
    [['probe'], 'python-service: probe: no file argument'],
  ];
  for (const [args, line] of refusals) {
    const result = await fixture.runScript(args);
    assert.equal(result.status, 2, `${args.join(' ')}: ${result.stderr}`);
    assert.equal(result.stderr.split('\n')[0], line, result.stderr);
    assert.deepEqual(await fixture.takeCalls(), [], `${args.join(' ')} called uv`);
  }
});

test('probe with no pyvenv.cfg exits 3 and calls no uv', async (t) => {
  const fixture = await buildFixture(t, { withLibrary: true });
  const result = await fixture.runScript(['probe', PROBE]);
  assert.equal(result.status, 3, result.stderr);
  assert.match(result.stderr, /provision/, result.stderr);
  assert.deepEqual(await fixture.takeCalls(), []);
});

test('probe with no library beside the script exits 1 naming it, and calls no uv', async (t) => {
  const fixture = await buildFixture(t);
  await fixture.plantVenv();
  const result = await fixture.runScript(['probe', PROBE]);
  assert.equal(result.status, 1, result.stderr);
  const lib = join(fixture.repo, 'scripts', 'lib', 'harness-run-lib.sh');
  assert.equal(result.stderr, `python-service: probe: cannot read ${lib} — refusing to run anything\n`);
  assert.deepEqual(await fixture.takeCalls(), []);
});

/** The `check` stdout for `verdicts`, two per row in table order: each row's `lint`, then its `typecheck`. */
function checkLines(verdicts) {
  assert.equal(verdicts.length, ROWS.length * 2, 'checkLines: one verdict per row and leg');
  const legs = ROWS.flatMap((row) => ['lint', 'typecheck'].map((leg) => `${row} ${leg}`));
  return legs.map((leg, i) => `python-service: check: ${leg} ${verdicts[i]}\n`).join('');
}

const CHECK_ARGVS = [LEGS[0].argvs[0], LEGS[0].argvs[1], LEGS[1].argvs[0]];

test('check, every row provisioned: three calls per row in table order, each at its row, all PASS, exit 0', async (t) => {
  const fixture = await buildFixture(t);
  for (const row of ROWS) await fixture.plantVenv(row);
  const result = await fixture.runScript(['check']);
  assert.equal(result.status, 0, result.stderr);
  assert.equal(result.stdout, checkLines(['PASS', 'PASS', 'PASS', 'PASS', 'PASS', 'PASS', 'PASS', 'PASS']));
  const calls = await fixture.takeCalls();
  assert.equal(calls.length, CHECK_ARGVS.length * ROWS.length, 'check: three uv calls per row');
  ROWS.forEach((row, i) =>
    assertCalls(calls.slice(i * 3, i * 3 + 3), fixture.repo, CHECK_ARGVS, `check, ${row}`, row),
  );
  await assertNothingUnderHome(fixture, calls);
});

test(`check with only ${PACKAGE} provisioned grades ${LIBRARY}, ${RUNTIME} and ${REPORT} BLOCKED and exits 3`, async (t) => {
  const fixture = await buildFixture(t);
  await fixture.plantVenv();
  const result = await fixture.runScript(['check']);
  assert.equal(result.status, 3, result.stderr);
  assert.equal(result.stdout, checkLines(['PASS', 'PASS', 'BLOCKED', 'BLOCKED', 'BLOCKED', 'BLOCKED', 'BLOCKED', 'BLOCKED']));
  assertCalls(await fixture.takeCalls(), fixture.repo, CHECK_ARGVS, `check, ${PACKAGE}`);
});

test('check with a failing tool grades FAIL over BLOCKED, exits 1 and still runs every leg', async (t) => {
  const fixture = await buildFixture(t);
  await fixture.plantVenv();
  const result = await fixture.runScript(['check'], { env: { FAKE_UV_STATUS: '1' } });
  assert.equal(result.status, 1, result.stderr);
  assert.equal(result.stdout, checkLines(['FAIL', 'FAIL', 'BLOCKED', 'BLOCKED', 'BLOCKED', 'BLOCKED', 'BLOCKED', 'BLOCKED']));
  assertCalls(await fixture.takeCalls(), fixture.repo, CHECK_ARGVS, `check failing, ${PACKAGE}`);
});

test('check with no uv on PATH prints a BLOCKED line per row and leg and exits 3', async (t) => {
  const fixture = await buildFixture(t);
  const realUv = resolveOnBase('uv', fixture.base);
  if (realUv !== undefined) {
    t.skip(`the base PATH resolves a real uv at ${realUv}`);
    return;
  }
  for (const row of ROWS) await fixture.plantVenv(row);
  const result = await fixture.runScript(['check'], { noUv: true });
  assert.equal(result.status, 3, result.stderr);
  assert.equal(result.stdout, checkLines(ROWS.flatMap(() => ['BLOCKED', 'BLOCKED'])));
});

test('check takes no argument and no --package', async (t) => {
  const fixture = await buildFixture(t);
  await fixture.plantVenv();
  await fixture.plantVenv(LIBRARY);
  for (const args of [['check', 'x'], ['--package', LIBRARY, 'check']]) {
    const result = await fixture.runScript(args);
    assert.equal(result.status, 2, `${args.join(' ')}: ${result.stderr}`);
    assert.deepEqual(await fixture.takeCalls(), [], `${args.join(' ')} called uv`);
  }
});

const NEEDS_SHIM_PATH = { skip: existsSync('/usr/bin/git') ? false : 'this host has no /usr/bin/git' };
const REV_PARSE = /^-C .* rev-parse --show-toplevel$/;

/** Every `uv` call saw one and the same link, alone in its directory under the fixture's `TMPDIR`. */
function assertLinkSeen(fixture, seen, count, context) {
  assert.equal(seen.length, count, `${context}: uv calls`);
  const { made } = seen[0];
  assert.ok(made.startsWith(`${fixture.tmp}/`), `${context}: ${made}`);
  assert.match(made.slice(fixture.tmp.length), /^\/devscene-python-git\.\w{6}$/, context);
  for (const call of seen) assert.deepEqual(call, { git: `${made}/git-bin/git`, beside: 'git', made }, context);
}

test('with the shim, every uv call and the script itself run on the real git, and nothing else changes', NEEDS_SHIM_PATH, async (t) => {
  const fixture = await buildFixture(t, { withLibrary: true, shim: {} });
  await fixture.plantVenv();
  const probeArgv = [...LEG_PREFIX, 'python', join(fixture.repo, PROBE)];
  for (const { args, argvs, uvStatus = '0', status = 0 } of [
    ...LEGS.filter((leg) => leg.args[0] !== 'typecheck'),
    { args: ['probe', PROBE], argvs: [probeArgv] },
    { args: ['test'], argvs: [[...LEG_PREFIX, 'pytest']], uvStatus: '5', status: 1 },
    { args: ['probe', PROBE], argvs: [probeArgv], uvStatus: '7', status: 7 },
  ]) {
    const context = `${args.join(' ')}, uv exiting ${uvStatus}`;
    const result = await fixture.runScript(args, { env: { FAKE_UV_STATUS: uvStatus } });
    assert.equal(result.status, status, `${context}: ${result.stderr}`);
    assert.equal(result.stdout, '', context);
    assert.equal(result.stderr, '', context);
    assertCalls(await fixture.takeCalls(), fixture.repo, argvs, context);
    assertLinkSeen(fixture, await fixture.takeGitSeen(), argvs.length, context);
    const gitCalls = await fixture.takeGitCalls();
    assert.ok(gitCalls.some((call) => REV_PARSE.test(call)), `${context}: ${gitCalls.join(' | ')}`);
    assert.deepEqual(await fixture.takeXcrunCalls(), ['--find git'], context);
    assert.deepEqual(await fixture.linkDirsLeft(), [], context);
  }
});

test('check with the shim looks the real git up once, and every leg runs on that one link', NEEDS_SHIM_PATH, async (t) => {
  const fixture = await buildFixture(t, { shim: {} });
  for (const row of ROWS) await fixture.plantVenv(row);
  const result = await fixture.runScript(['check']);
  assert.equal(result.status, 0, result.stderr);
  assert.equal(result.stdout, checkLines(ROWS.flatMap(() => ['PASS', 'PASS'])));
  assert.equal(result.stderr, '');
  const calls = await fixture.takeCalls();
  ROWS.forEach((row, i) =>
    assertCalls(calls.slice(i * 3, i * 3 + 3), fixture.repo, CHECK_ARGVS, `check, ${row}`, row),
  );
  assertLinkSeen(fixture, await fixture.takeGitSeen(), CHECK_ARGVS.length * ROWS.length, 'check');
  const revParses = (await fixture.takeGitCalls()).filter((call) => REV_PARSE.test(call));
  assert.equal(revParses.length, 1 + ROWS.length * 2, 'the parent and each leg place the root through the real git');
  assert.deepEqual(await fixture.takeXcrunCalls(), ['--find git']);
  assert.deepEqual(await fixture.linkDirsLeft(), []);
});

test('container-test with the shim and a docker that fails `up` exits 1, tears down and leaves no link directory', NEEDS_SHIM_PATH, async (t) => {
  const fixture = await buildFixture(t, { shim: {} });
  await fixture.plantVenv();
  const dockerLog = join(fixture.root, 'docker-calls.log');
  const docker = `#!/bin/sh\necho "$*" >>'${dockerLog}'\ncase " $* " in *' up '*) exit 1 ;; esac\n`;
  await writeFile(join(fixture.bin, 'docker'), docker, { mode: 0o755 });
  const result = await fixture.runScript(['container-test']);
  assert.equal(result.status, 1, result.stderr);
  assert.match(result.stderr, /^container-test: could not start the compose postgres service \(project [^\n]*\)\n$/);
  const calls = await fixture.takeLines(dockerLog);
  assert.equal(calls.length, 2, calls.join(' | '));
  assert.ok(calls[0].endsWith(' up -d --wait postgres'), calls[0]);
  assert.ok(calls[1].endsWith(' down -v'), calls[1]);
  assert.deepEqual(await fixture.takeCalls(), []);
  assert.deepEqual(await fixture.takeXcrunCalls(), ['--find git']);
  assert.deepEqual(await fixture.linkDirsLeft(), []);
});

for (const [name, shim, expectedGit] of [
  ['uname prints Linux', { uname: 'Linux' }, () => '/usr/bin/git'],
  ['another git is first on PATH, as inside a round', { otherGit: true }, (fixture) => fixture.realGit],
]) {
  test(`no lookup, no link directory and no line about git: ${name}`, NEEDS_SHIM_PATH, async (t) => {
    const fixture = await buildFixture(t, { withLibrary: true, shim });
    await fixture.plantVenv();
    for (const args of [['test'], ['probe', PROBE]]) {
      const context = args.join(' ');
      const result = await fixture.runScript(args);
      assert.equal(result.status, 0, `${context}: ${result.stderr}`);
      assert.equal(result.stderr, '', context);
      const seen = (await fixture.takeGitSeen()).map(({ git, made }) => ({ git, made }));
      assert.deepEqual(seen, [{ git: expectedGit(fixture), made: '' }], context);
      assert.deepEqual(await fixture.takeXcrunCalls(), [], context);
      assert.deepEqual(await fixture.linkDirsLeft(), [], context);
    }
  });
}

test('a failed lookup costs one stderr line: uv sees the shim, and the exit status is unchanged', NEEDS_SHIM_PATH, async (t) => {
  const fixture = await buildFixture(t, { withLibrary: true, shim: { xcrunFails: true } });
  await fixture.plantVenv();
  for (const [args, uvStatus, status] of [
    [['test'], '0', 0],
    [['test'], '5', 1],
    [['probe', PROBE], '7', 7],
  ]) {
    const context = `${args.join(' ')}, uv exiting ${uvStatus}`;
    const result = await fixture.runScript(args, { env: { FAKE_UV_STATUS: uvStatus } });
    assert.equal(result.status, status, `${context}: ${result.stderr}`);
    assert.equal(result.stdout, '', context);
    assert.equal(
      result.stderr,
      "python-service: git: could not find the real git behind Apple's /usr/bin/git shim (xcrun --find git failed); " +
        'running with the shim, which can be much slower\n',
      context,
    );
    assert.deepEqual((await fixture.takeGitSeen()).map(({ git }) => git), ['/usr/bin/git'], context);
    assert.deepEqual(await fixture.takeXcrunCalls(), ['--find git'], context);
    assert.deepEqual(await fixture.linkDirsLeft(), [], context);
  }
});

test('the script carries exactly one `# PROVIDES: provision` line', () => {
  const matches = readFileSync(SCRIPT, 'utf8').split('\n').filter((line) => line === '# PROVIDES: provision');
  assert.equal(
    matches.length,
    1,
    "devscene.config.json → commands.depInstall runs provision only after `grep -qx '# PROVIDES: provision'` " +
      'finds this exact line; a respelling silently stops every run copy from provisioning',
  );
});
