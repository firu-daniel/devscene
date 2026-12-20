/**
 * The write protection of the scripts `endOfRunChecks` names.
 *
 * **The rule this suite enforces: anything that runs outside the sandbox must not be writable from
 * inside it.** An end-of-run check and its fix run from the main checkout, outside the sandbox, so
 * the profile denies writes to the main checkout's copy of every script an entry names, on both
 * sides, and a remote job refuses a branch that changed one. A run copy's copy is never run, so it
 * stays off the run-copy surface.
 *
 * Every fixture lives under the system temp directory and is removed in process; no case reaches the
 * network. These run against the **compiled** CLI, so `npm run build` precedes `npm test`.
 */

import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { mkdir, symlink, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { test } from 'node:test';

import { copySurfacePaths, jobSurfacePaths, protectedPaths } from '../dist/generators/writeProtection.js';
import { createFixture, readJson, runCli } from './helpers/fixture.mjs';

const PROFILE_FILE = '.claude/settings.autonomous.json';
const CONFIG_FILE = 'devscene.config.json';
const CHECK = 'tools/check-machine-paths.sh';
const FIX = 'tools/fix-machine-paths.sh';
const HELPER = 'tools/lib/machine-paths.sh';
const SCRIPTS = [CHECK, FIX, HELPER];
const MACHINE_PATHS = { name: 'machine-paths', check: CHECK, fix: FIX, helpers: [HELPER] };

/** Run `init` with `args` in `dir`, requiring success. */
async function init(dir, args = []) {
  const result = await runCli(dir, ['init', ...args]);
  assert.equal(result.status, 0, `init exited ${result.status}\n${result.stdout}\n${result.stderr}`);
}

/** A repository `init` has wired, torn down after `t`. */
async function wiredFixture(t) {
  const fixture = await createFixture({
    files: {
      'package.json': {
        name: 'fixture-project',
        private: true,
        version: '0.0.0',
        scripts: { typecheck: 'echo typecheck', test: 'echo test', build: 'echo build', dev: 'echo dev' },
      },
      'README.md': '# fixture project\n',
    },
  });
  t.after(fixture.cleanup);
  await init(fixture.dir);
  return fixture.dir;
}

/** Set `endOfRunChecks` in `dir`'s configuration, or drop it when `checks` is undefined; return the configuration. */
async function configure(dir, checks) {
  const config = readJson(join(dir, CONFIG_FILE));
  delete config.endOfRunChecks;
  if (checks !== undefined) config.endOfRunChecks = checks;
  await writeFile(join(dir, CONFIG_FILE), `${JSON.stringify(config, null, 2)}\n`, 'utf8');
  return config;
}

/** Assert the profile in `dir` denies writes to the file at `absolute` on both sides, once each. */
function assertDenied(dir, absolute) {
  const profile = readJson(join(dir, PROFILE_FILE));
  const count = (list, value) => list.filter((entry) => entry === value).length;
  assert.equal(count(profile.sandbox.filesystem.denyWrite, absolute), 1, `${absolute} in denyWrite`);
  assert.equal(count(profile.permissions.deny, `Edit(/${absolute})`), 1, `Edit(/${absolute}) in permissions.deny`);
}

/** The paths `protectedPaths` answers for `dir`, repeats kept. */
function protectedIn(dir, config) {
  return protectedPaths({ repoRoot: dir, workRoot: dirname(dir), config, additionalDirectories: [] }).map(({ path }) => path);
}

test("the profile denies writes to the main checkout's check, fix and helper on both sides", async (t) => {
  const dir = await wiredFixture(t);
  await configure(dir, [MACHINE_PATHS]);
  await init(dir, ['--force']);

  for (const script of SCRIPTS) assertDenied(dir, join(dir, script));
  assert.ok(
    readFileSync(join(dir, PROFILE_FILE), 'utf8').includes(
      "the end-of-run check machine-paths runs the main checkout's copy of it outside the sandbox",
    ),
    'the profile does not name the check',
  );
});

test('a linked script has its target protected too, and a dangling link adds only itself', async (t) => {
  const dir = await wiredFixture(t);
  const target = join(dir, 'shared', 'check.sh');
  const missing = join(dir, 'shared', 'missing.sh');
  await mkdir(dirname(target), { recursive: true });
  await mkdir(join(dir, 'tools'), { recursive: true });
  await writeFile(target, '#!/usr/bin/env bash\n', 'utf8');
  await symlink(target, join(dir, CHECK));
  await symlink(missing, join(dir, FIX));
  const config = await configure(dir, [MACHINE_PATHS]);
  await init(dir, ['--force']);

  for (const script of SCRIPTS) assertDenied(dir, join(dir, script));
  assertDenied(dir, target);
  assert.ok(!protectedIn(dir, config).includes(missing), `${missing} is protected`);
});

test('a script reached through a linked directory has the real file protected too', async (t) => {
  const dir = await wiredFixture(t);
  const target = join(dir, 'shared', 'check-machine-paths.sh');
  await mkdir(dirname(target), { recursive: true });
  await writeFile(target, '#!/usr/bin/env bash\n', 'utf8');
  await symlink('shared', join(dir, 'tools'));
  await configure(dir, [MACHINE_PATHS]);
  await init(dir, ['--force']);

  assertDenied(dir, join(dir, CHECK));
  assertDenied(dir, target);
});

test('an absent key and an empty list render the same profile, naming no end-of-run check', async (t) => {
  const dir = await wiredFixture(t);
  const profiles = [];
  for (const checks of [undefined, []]) {
    await configure(dir, checks);
    await init(dir, ['--force']);
    profiles.push(readFileSync(join(dir, PROFILE_FILE), 'utf8'));
  }

  assert.equal(profiles[0], profiles[1]);
  assert.ok(!profiles[0].includes('end-of-run check'), 'the profile names an end-of-run check');
});

test('the scripts are job surfaces and off the run-copy surface', () => {
  const config = { version: 1, projectName: 'demo', endOfRunChecks: [MACHINE_PATHS] };
  const job = jobSurfacePaths(config);
  const copy = copySurfacePaths(config);
  for (const script of SCRIPTS) {
    assert.ok(job.includes(script), `${script} is not a job surface`);
    assert.ok(!copy.includes(script), `${script} is on the run-copy surface`);
  }
});

test('a script two entries list, or one already protected, gives one protected path', () => {
  const dir = '/fixture/repo';
  const wrapper = 'scripts/commit-on-branch.sh';
  const config = {
    version: 1,
    projectName: 'demo',
    scriptsDir: 'scripts',
    endOfRunChecks: [MACHINE_PATHS, { name: 'format', check: wrapper, fix: FIX, helpers: [HELPER] }],
  };
  const paths = protectedIn(dir, config);
  for (const script of [...SCRIPTS, wrapper]) {
    assert.equal(paths.filter((path) => path === join(dir, script)).length, 1, script);
  }
});
