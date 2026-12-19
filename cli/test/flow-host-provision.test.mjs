/**
 * `flow-host-provision.sh` and the library functions it and the flow host's callers share,
 * `hr_flow_host_provision` and `hr_flow_host_missing` in `cli/templates/scripts/lib/harness-run-lib.sh`.
 *
 * **The rule this suite enforces: the script builds exactly one environment, its own checkout's
 * `<scriptsDir>/python/.venv`, from the one workspace `<scriptsDir>/python`, through one
 * `uv lock --check --offline` call and then one `uv sync --frozen --all-packages --no-dev
 * --no-editable` call; a missing `uv`, a missing workspace root file, a missing member, a stale lock
 * and a failed sync are each a `failed` line and exit 1, with the sync never run on any but the
 * last, and any argument is exit 2. A workspace missing a root file is answered
 * `npx devscene init --upgrade` by `flow-walker.sh` and `run-summary.sh`, never
 * `flow-host-provision.sh`.** The library's six layout `HR_FLOW_HOST_*` names are a declared mirror
 * of `cli/src/flowHost/layout.ts` and of `cli/src/flowHost/provision.ts` → `ENV_MARKER_FILE`, and
 * the expected paths below are built from those modules' compiled exports, so a rename on either
 * side fails here.
 *
 * `uv` is a stub on `PATH` that appends one line per call, `<UV_PROJECT_ENVIRONMENT>|<argv>` — the
 * stub-binary pattern `cli/test/job-layout-root.test.mjs` uses — so no case reaches the network or
 * the shared `uv` cache. The fixture is a throwaway repository under the system temp directory with
 * the scripts and `lib/` copied in from the template tree; `init` is not run, because the subject is
 * the scripts, not the writer. The `no uv` case builds a `PATH` holding links to only `bash`,
 * `dirname`, `git` and `jq`, and is skipped where `jq` does not resolve, since the script cannot
 * read its configuration without it.
 */

import assert from 'node:assert/strict';
import { chmod, cp, mkdir, mkdtemp, realpath, rm, symlink, writeFile } from 'node:fs/promises';
import { existsSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { delimiter, join } from 'node:path';
import test from 'node:test';

import {
  FLOW_HOST_DIRNAME,
  FLOW_HOST_ENV_DIRNAME,
  FLOW_HOST_PACKAGES,
  FLOW_HOST_SOURCE_DIRNAME,
  FLOW_HOST_WORKSPACE_FILES,
} from '../dist/flowHost/layout.js';
import { ENV_MARKER_FILE } from '../dist/flowHost/provision.js';
import { PACKAGE_ROOT, runBash, runGit } from './helpers/fixture.mjs';

const TEMPLATE_SCRIPTS = join(PACKAGE_ROOT, 'templates', 'scripts');
const SCRIPT = 'flow-host-provision.sh';
const WALKER = 'flow-walker.sh';
const SUMMARY = 'run-summary.sh';
const LIBRARY = 'lib/harness-run-lib.sh';
/** Not the schema default, so a script reading the default instead of the key fails. */
const SCRIPTS_DIR = 'tools/harness';
const ARGS_FILE = 'uv.args';

/** The binaries the script reaches before its `uv` check, by name. */
const NEEDED_BINARIES = ['bash', 'dirname', 'git', 'jq'];

const whichOf = async (name) => {
  const result = await runBash(PACKAGE_ROOT, ['-c', 'command -v "$1"', '_', name]);
  return result.status === 0 ? result.stdout.trim() : undefined;
};
const NO_JQ = (await whichOf('jq')) === undefined ? 'jq does not resolve on this process\'s PATH' : false;

/**
 * A stub `uv` appending `<UV_PROJECT_ENVIRONMENT>|<argv>` to `argsFile`, then exiting `lockStatus`
 * for `lock` and `syncStatus` for anything else.
 */
const stubUv = (argsFile, lockStatus, syncStatus) =>
  `#!/usr/bin/env bash\nprintf '%s|%s\\n' "\${UV_PROJECT_ENVIRONMENT-}" "$*" >> '${argsFile}'\n` +
  `if [ "\${1-}" = lock ]; then exit ${lockStatus}; fi\nexit ${syncStatus}\n`;

/**
 * A repository with the scripts, their library, the workspace root files, every member's
 * `pyproject.toml` and a stub `uv`; every directory is torn down in `t.after`.
 *
 * @param {import('node:test').TestContext} t
 * @param {{ lockStatus?: number, syncStatus?: number }} [options]
 */
async function fixture(t, { lockStatus = 0, syncStatus = 0 } = {}) {
  const w = await realpath(await mkdtemp(join(tmpdir(), 'flow-host-provision-')));
  t.after(() => rm(w, { recursive: true, force: true }));
  const d = join(w, 'demo');
  const scripts = join(d, ...SCRIPTS_DIR.split('/'));
  const bin = join(w, 'bin');
  await mkdir(join(scripts, 'lib'), { recursive: true });
  await mkdir(bin);
  await runGit(w, ['init', '--quiet', '-b', 'trunk', d]);
  await writeFile(
    join(d, 'devscene.config.json'),
    JSON.stringify({ version: 1, defaultBranch: 'trunk', scriptsDir: SCRIPTS_DIR, layers: [] }),
    'utf8',
  );
  for (const name of [SCRIPT, WALKER, SUMMARY, LIBRARY]) {
    await cp(join(TEMPLATE_SCRIPTS, name), join(scripts, name));
  }
  const py = join(scripts, FLOW_HOST_DIRNAME);
  for (const pkg of FLOW_HOST_PACKAGES) {
    await mkdir(join(py, pkg), { recursive: true });
    await writeFile(join(py, pkg, 'pyproject.toml'), '', 'utf8');
  }
  for (const file of FLOW_HOST_WORKSPACE_FILES) await writeFile(join(py, file), '', 'utf8');
  const argsFile = join(w, ARGS_FILE);
  await writeFile(join(bin, 'uv'), stubUv(argsFile, lockStatus, syncStatus), 'utf8');
  await chmod(join(bin, 'uv'), 0o755);
  return {
    w,
    d,
    scripts,
    py,
    argsFile,
    environment: join(py, FLOW_HOST_ENV_DIRNAME),
    env: { PATH: `${bin}${delimiter}${process.env.PATH ?? ''}` },
    run: (args = [], env) => runBash(w, [join(scripts, SCRIPT), ...args], env),
  };
}

const outcome = (result) => ({ status: result.status, stdout: result.stdout, stderr: result.stderr });
const uvCalls = (f) => (existsSync(f.argsFile) ? readFileSync(f.argsFile, 'utf8') : '');

test('a provision checks the lock, then syncs every member, with the exact argv and environment', { skip: NO_JQ }, async (t) => {
  const f = await fixture(t);
  const result = await f.run([], f.env);
  assert.deepEqual(outcome(result), { status: 0, stdout: `flow-host: provisioned ${f.environment}\n`, stderr: '' });
  assert.equal(
    uvCalls(f),
    `|lock --check --offline --project ${f.py}\n` +
      `${f.environment}|sync --frozen --all-packages --no-dev --no-editable --project ${f.py}\n`,
  );
});

test('a failed sync prints the failure line and exits 1', { skip: NO_JQ }, async (t) => {
  const f = await fixture(t, { syncStatus: 3 });
  const result = await f.run([], f.env);
  assert.deepEqual(outcome(result), { status: 1, stdout: '', stderr: 'flow-host: provision: failed (exit 3)\n' });
});

test('a failed lock check is a failed line naming both remedies, exit 1, with sync never run', { skip: NO_JQ }, async (t) => {
  const f = await fixture(t, { lockStatus: 1 });
  const result = await f.run([], f.env);
  assert.deepEqual(outcome(result), {
    status: 1,
    stdout: '',
    stderr:
      `flow-host: provision: failed — the lock ${f.py}/uv.lock does not match its members' pyproject.toml ` +
      `(uv lock --check exit 1); re-lock it with uv lock --project ${f.py} outside the sandbox, ` +
      'or restore the shipped files with npx devscene init --upgrade\n',
  });
  assert.equal(uvCalls(f), `|lock --check --offline --project ${f.py}\n`, 'sync ran after a failed lock check');
});

for (const file of FLOW_HOST_WORKSPACE_FILES) {
  test(`no workspace ${file} is a failed line and exit 1, with uv never run`, { skip: NO_JQ }, async (t) => {
    const f = await fixture(t);
    await rm(join(f.py, file));
    const result = await f.run([], f.env);
    assert.deepEqual(outcome(result), {
      status: 1,
      stdout: '',
      stderr: `flow-host: provision: failed — no flow host workspace at ${f.py} (no ${file}); run npx devscene init --upgrade\n`,
    });
    assert.equal(existsSync(f.argsFile), false, `uv ran with no workspace ${file}`);
  });
}

test('a missing member is a failed line and exit 1, with uv never run', { skip: NO_JQ }, async (t) => {
  const f = await fixture(t);
  const pkg = FLOW_HOST_PACKAGES[0];
  await rm(join(f.py, pkg, 'pyproject.toml'));
  const result = await f.run([], f.env);
  assert.deepEqual(outcome(result), {
    status: 1,
    stdout: '',
    stderr: `flow-host: provision: failed — no flow host package ${pkg} at ${f.py}/${pkg}; run npx devscene init --upgrade\n`,
  });
  assert.equal(existsSync(f.argsFile), false, 'uv ran with a member missing');
});

test('no uv on PATH is a failed line naming this script, and exit 1', { skip: NO_JQ }, async (t) => {
  const f = await fixture(t);
  const bare = join(f.w, 'bare-bin');
  await mkdir(bare);
  for (const name of NEEDED_BINARIES) {
    const target = await whichOf(name);
    assert.ok(target, `${name} does not resolve`);
    await symlink(target, join(bare, name));
  }
  const result = await runBash(f.w, [join(f.scripts, SCRIPT)], { PATH: bare });
  assert.deepEqual(outcome(result), {
    status: 1,
    stdout: '',
    stderr: `flow-host: provision: failed — uv is not on PATH; install uv, then run bash ${f.scripts}/${SCRIPT} outside the sandbox\n`,
  });
});

test('any argument is usage, exit 2, with uv never run', async (t) => {
  const f = await fixture(t);
  for (const args of [['x'], ['--target', f.d], ['']]) {
    const result = await f.run(args, f.env);
    assert.equal(result.status, 2, `${JSON.stringify(args)}: ${result.stderr}`);
    assert.equal(result.stdout, '');
  }
  assert.equal(existsSync(f.argsFile), false, 'uv ran on a usage error');
});

/** The two callers' runs, each with the stderr prefix its refusal lines carry. */
const CALLERS = [
  { script: WALKER, prefix: 'flow-walker', args: ['check-round-file', '--findings', 'absent.md'] },
  { script: SUMMARY, prefix: 'run-summary', args: ['write', 'feat_x'] },
];

test('an incomplete workspace is status 2 from hr_flow_host_missing, answered init --upgrade by each caller', async (t) => {
  const f = await fixture(t);
  await rm(join(f.py, 'pyproject.toml'));
  const cause = `no flow host workspace at ${f.py} (no pyproject.toml)`;

  const missing = await runBash(
    f.w,
    ['-c', '. "$1" || exit 99; hr_flow_host_missing "$2" devscene-flow-walker', 'hr', join(f.scripts, LIBRARY), f.scripts],
    f.env,
  );
  assert.deepEqual(outcome(missing), { status: 2, stdout: `${cause}\n`, stderr: '' });

  for (const { script, prefix, args } of CALLERS) {
    const result = await runBash(f.d, [join(f.scripts, script), ...args], f.env);
    assert.deepEqual(
      outcome(result),
      {
        status: 2,
        stdout: '',
        stderr: `${prefix}: the flow host workspace is incomplete (${cause}): run npx devscene init --upgrade\n`,
      },
      script,
    );
    assert.equal(result.stderr.includes(SCRIPT), false, `${script} named ${SCRIPT} for an incomplete workspace`);
  }
  assert.equal(existsSync(f.argsFile), false, 'uv ran for an incomplete workspace');
});

test('a complete workspace with no environment keeps each caller\'s flow-host-provision.sh line', async (t) => {
  const f = await fixture(t);
  for (const { script, prefix, args } of CALLERS) {
    const result = await runBash(f.d, [join(f.scripts, script), ...args], f.env);
    assert.deepEqual(
      outcome(result),
      {
        status: 2,
        stdout: '',
        stderr:
          `${prefix}: the flow host is not provisioned (no environment at ${f.environment}): ` +
          `run bash ${f.scripts}/${SCRIPT} outside the sandbox\n`,
      },
      script,
    );
  }
});

test('the library sets the six layout HR_FLOW_HOST_* names as cli/src/flowHost/layout.ts and provision.ts export them', async () => {
  const names = [
    'HR_FLOW_HOST_DIRNAME',
    'HR_FLOW_HOST_PACKAGES',
    'HR_FLOW_HOST_WORKSPACE_FILES',
    'HR_FLOW_HOST_ENV_DIRNAME',
    'HR_FLOW_HOST_SOURCE_DIRNAME',
    'HR_FLOW_HOST_ENV_MARKER',
  ];
  const result = await runBash(PACKAGE_ROOT, [
    '-c',
    '. "$1" || exit 99; shift; for name in "$@"; do printf "%s=%s\\n" "$name" "${!name-<unset>}"; done',
    'hr',
    join(TEMPLATE_SCRIPTS, LIBRARY),
    ...names,
  ]);
  assert.equal(result.status, 0, `${result.stdout}\n${result.stderr}`);
  const sourced = Object.fromEntries(
    result.stdout
      .split('\n')
      .filter((line) => line !== '')
      .map((line) => [line.slice(0, line.indexOf('=')), line.slice(line.indexOf('=') + 1)]),
  );
  assert.deepEqual(sourced, {
    HR_FLOW_HOST_DIRNAME: FLOW_HOST_DIRNAME,
    HR_FLOW_HOST_PACKAGES: FLOW_HOST_PACKAGES.join(' '),
    HR_FLOW_HOST_WORKSPACE_FILES: FLOW_HOST_WORKSPACE_FILES.join(' '),
    HR_FLOW_HOST_ENV_DIRNAME: FLOW_HOST_ENV_DIRNAME,
    HR_FLOW_HOST_SOURCE_DIRNAME: FLOW_HOST_SOURCE_DIRNAME,
    HR_FLOW_HOST_ENV_MARKER: ENV_MARKER_FILE,
  });
});
