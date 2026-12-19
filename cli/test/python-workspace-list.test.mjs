/**
 * The shipped Python workspace's package list, proved on a planted three-package workspace.
 *
 * **The rule this suite enforces: a package joins the shipped workspace by being added to the list:
 * given a third name, staging, provisioning and `PYTHONPATH` take it with no other edit.** The only
 * inputs that change are the list given to `stagePythonPackages` and the library's
 * `HR_FLOW_HOST_PACKAGES`, assigned after the library is sourced; the workspace root's file set does
 * not change when a package joins, so `FLOW_HOST_WORKSPACE_FILES` and `HR_FLOW_HOST_WORKSPACE_FILES`
 * keep their shipped values. The planted names are deliberately not the shipped ones: the suite
 * proves the list, not its current members.
 *
 * `uv` is a stub on `PATH`, so no case reaches the network: for provisioning it appends
 * `<UV_PROJECT_ENVIRONMENT>|<argv>` per call; for `hr_flow_host_exec` it ignores its arguments and
 * execs `python3`, which imports all three packages through the `PYTHONPATH` the library built.
 */

import assert from 'node:assert/strict';
import { chmod, cp, mkdir, mkdtemp, readFile, realpath, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { delimiter, join } from 'node:path';
import test from 'node:test';

import { FLOW_HOST_DIRNAME, FLOW_HOST_ENV_DIRNAME, FLOW_HOST_WORKSPACE_FILES } from '../dist/flowHost/layout.js';
import { stagePythonPackages } from '../dist/flowHost/stage.js';
import { PACKAGE_ROOT, runBash } from './helpers/fixture.mjs';

const PACKAGES = ['alpha', 'beta', 'gamma'];
const LIBRARY = 'lib/harness-run-lib.sh';
/** The "list entry": the shell list with a third name, assigned after the library's own. */
const LIST_ENTRY = `HR_FLOW_HOST_PACKAGES='${PACKAGES.join(' ')}'`;

const python3 = await runBash(PACKAGE_ROOT, ['-c', 'command -v python3']);
const NO_PYTHON3 = python3.status === 0 ? false : "python3 does not resolve on this process's PATH";

/**
 * A planted workspace, staged into `<scripts>/python/` beside a copy of the template library, with
 * one `bin/` per `uv` stub; torn down in `t.after`.
 *
 * @param {import('node:test').TestContext} t
 */
async function fixture(t) {
  const w = await realpath(await mkdtemp(join(tmpdir(), 'python-workspace-list-')));
  t.after(() => rm(w, { recursive: true, force: true }));
  const workspaceRoot = join(w, 'workspace');
  for (const file of FLOW_HOST_WORKSPACE_FILES) {
    await mkdir(workspaceRoot, { recursive: true });
    await writeFile(join(workspaceRoot, file), `# placeholder ${file}\n`, 'utf8');
  }
  for (const name of PACKAGES) {
    const module = join(workspaceRoot, name, 'src', `${name}_mod`);
    await mkdir(module, { recursive: true });
    await writeFile(join(workspaceRoot, name, 'pyproject.toml'), `[project]\nname = "${name}"\n`, 'utf8');
    await writeFile(join(module, '__init__.py'), `NAME = '${name}'\n`, 'utf8');
  }
  const outDir = join(w, 'staged');
  const scripts = join(w, 'repo', 'scripts');
  const py = join(scripts, FLOW_HOST_DIRNAME);
  await mkdir(join(scripts, 'lib'), { recursive: true });
  await cp(join(PACKAGE_ROOT, 'templates', 'scripts', LIBRARY), join(scripts, LIBRARY));
  return { w, workspaceRoot, outDir, scripts, py, argsFile: join(w, 'uv.args') };
}

/** A `bin/` under `w` holding one `uv` stub with the given body, as a `PATH` env. */
async function stubPath(w, name, body) {
  const bin = join(w, name);
  await mkdir(bin);
  await writeFile(join(bin, 'uv'), `#!/usr/bin/env bash\n${body}`, 'utf8');
  await chmod(join(bin, 'uv'), 0o755);
  return { PATH: `${bin}${delimiter}${process.env.PATH ?? ''}` };
}

/** Stage the planted workspace and copy the staged tree to the fixture's `<scripts>/python/`. */
async function stageInto(f) {
  const staged = stagePythonPackages({ workspaceRoot: f.workspaceRoot, outDir: f.outDir, packages: PACKAGES });
  await cp(f.outDir, f.py, { recursive: true });
  return staged;
}

const sourced = (call) => ['-c', `. "$1" || exit 99; ${LIST_ENTRY}; ${call}`, 'hr'];

test('staging takes a third listed package: the root files first, then each package in list order', async (t) => {
  const f = await fixture(t);
  assert.deepEqual(await stageInto(f), [
    ...FLOW_HOST_WORKSPACE_FILES,
    ...PACKAGES.flatMap((name) => [`${name}/pyproject.toml`, `${name}/src/${name}_mod/__init__.py`]),
  ]);
});

test('provisioning checks and syncs a third listed package, and refuses when it is missing', async (t) => {
  const f = await fixture(t);
  await stageInto(f);
  const env = await stubPath(f.w, 'record-bin', `printf '%s|%s\\n' "\${UV_PROJECT_ENVIRONMENT-}" "$*" >> '${f.argsFile}'\n`);
  const provision = sourced('hr_flow_host_provision "$2" "$2"');
  const environment = join(f.py, FLOW_HOST_ENV_DIRNAME);

  const result = await runBash(f.w, [...provision, join(f.scripts, LIBRARY), f.scripts], env);
  assert.deepEqual(
    { status: result.status, stdout: result.stdout, stderr: result.stderr },
    { status: 0, stdout: `flow-host: provisioned ${environment}\n`, stderr: '' },
  );
  assert.equal(
    await readFile(f.argsFile, 'utf8'),
    `|lock --check --offline --project ${f.py}\n` +
      `${environment}|sync --frozen --all-packages --no-dev --no-editable --project ${f.py}\n`,
  );

  await rm(join(f.py, 'gamma', 'pyproject.toml'));
  await rm(f.argsFile);
  const refused = await runBash(f.w, [...provision, join(f.scripts, LIBRARY), f.scripts], env);
  assert.deepEqual(
    { status: refused.status, stdout: refused.stdout, stderr: refused.stderr },
    {
      status: 1,
      stdout: '',
      stderr: `flow-host: provision: failed — no flow host package gamma at ${f.py}/gamma; run npx devscene init --upgrade\n`,
    },
  );
});

test('hr_flow_host_exec puts a third listed package on PYTHONPATH', { skip: NO_PYTHON3 }, async (t) => {
  const f = await fixture(t);
  await stageInto(f);
  const program = 'import alpha_mod, beta_mod, gamma_mod; print(alpha_mod.NAME, beta_mod.NAME, gamma_mod.NAME)';
  const env = await stubPath(f.w, 'python-bin', `exec python3 -c '${program}'\n`);
  const result = await runBash(f.w, [...sourced('hr_flow_host_exec "$2" probe'), join(f.scripts, LIBRARY), f.scripts], env);
  assert.deepEqual(
    { status: result.status, stdout: result.stdout, stderr: result.stderr },
    { status: 0, stdout: 'alpha beta gamma\n', stderr: '' },
  );
});
