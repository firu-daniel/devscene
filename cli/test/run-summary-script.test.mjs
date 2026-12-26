/**
 * `run-summary.sh` — the hand-off to the flow host's environment, driven against the copy `init`
 * shipped into a throwaway fixture.
 *
 * **The rule this suite enforces: a first argument of `report` reaches `devscene-run-reports` and
 * any other reaches `devscene-run-summary`, through `hr_flow_host_exec` with every shipped package's
 * sources on `PYTHONPATH`; a checkout missing the chosen console script is refused with exit 2, one
 * stderr line naming the provisioning remedy and nothing on stdout; `init` writes the script
 * executable; and the generated permission profile allow-lists it in every form it allow-lists
 * `flow-walker.sh`.** The forms are read off the generated profile rather than restated, so a change
 * to the profile's forms moves both scripts together. The routed cases run a stub `uv` that prints
 * what it was handed, against a planted environment marker and planted console scripts.
 *
 * Not covered here: the commands' own behaviour, which `devscene-run-report/tests/` and
 * `devscene-flow-host/tests/` cover.
 *
 * Every fixture repository is built under the system temp directory and torn down in process.
 */

import assert from 'node:assert/strict';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { chmod, mkdir, writeFile } from 'node:fs/promises';
import { delimiter, join, posix } from 'node:path';
import test from 'node:test';

import {
  FLOW_HOST_DIRNAME,
  FLOW_HOST_ENV_DIRNAME,
  FLOW_HOST_PACKAGES,
  FLOW_HOST_SOURCE_DIRNAME,
} from '../dist/flowHost/layout.js';
import { INIT_SCRIPTS_DIR, createFixture, runBash, runCli } from './helpers/fixture.mjs';

const SCRIPT = 'run-summary.sh';
const MODEL_SCRIPT = 'flow-walker.sh';
const PROFILE = '.claude/settings.autonomous.json';
const SUMMARY_SCRIPT = 'devscene-run-summary';
const REPORTS_SCRIPT = 'devscene-run-reports';

/** Prints `PYTHONPATH=<value>`, then one line per argument, and exits 0. */
const UV_STUB = [
  '#!/bin/bash',
  "printf 'PYTHONPATH=%s\\n' \"${PYTHONPATH-<unset>}\"",
  "printf '%s\\n' \"$@\"",
  'exit 0',
  '',
].join('\n');

/**
 * An `init`-ed fixture with a `uv` stub directory, a planted `pyvenv.cfg` and an executable
 * `bin/<name>` for each of `consoleScripts`.
 */
async function routedFixture(t, consoleScripts) {
  const dir = await initFixture(t);
  const py = join(dir, INIT_SCRIPTS_DIR, FLOW_HOST_DIRNAME);
  const venvBin = join(py, FLOW_HOST_ENV_DIRNAME, 'bin');
  await mkdir(venvBin, { recursive: true });
  await writeFile(join(py, FLOW_HOST_ENV_DIRNAME, 'pyvenv.cfg'), 'home = /nonexistent\n', 'utf8');
  for (const name of consoleScripts) {
    await writeFile(join(venvBin, name), '#!/bin/sh\nexit 0\n', 'utf8');
    await chmod(join(venvBin, name), 0o755);
  }
  const stubBin = join(dir, '.uv-stub-bin');
  await mkdir(stubBin, { recursive: true });
  await writeFile(join(stubBin, 'uv'), UV_STUB, 'utf8');
  await chmod(join(stubBin, 'uv'), 0o755);
  const stateDir = JSON.parse(readFileSync(join(dir, 'devscene.config.json'), 'utf8')).stateDir;
  const run = (args) =>
    runBash(dir, [join(dir, INIT_SCRIPTS_DIR, SCRIPT), ...args], {
      PATH: `${stubBin}${delimiter}${process.env.PATH ?? ''}`,
    });
  return { py, stateDir, run };
}

/** The stub's stdout `hr_flow_host_exec`'s header owes for `consoleScript` and `args`. */
function expectedStubOutput(py, consoleScript, args) {
  const pythonpath = FLOW_HOST_PACKAGES.map((pkg) => join(py, pkg, FLOW_HOST_SOURCE_DIRNAME)).join(':');
  const argv = ['run', '--frozen', '--no-sync', '--no-cache', '--project', py, consoleScript, ...args];
  return [`PYTHONPATH=${pythonpath}`, ...argv].map((line) => `${line}\n`).join('');
}

async function initFixture(t) {
  const fixture = await createFixture();
  t.after(fixture.cleanup);
  const { dir } = fixture;
  const init = await runCli(dir, ['init']);
  assert.equal(init.status, 0, `init exited ${init.status}\n${init.stdout}\n${init.stderr}`);
  return dir;
}

test('an unprovisioned checkout is refused with the provisioning remedy, and nothing runs', async (t) => {
  const dir = await initFixture(t);
  assert.equal(existsSync(join(dir, INIT_SCRIPTS_DIR, 'python', '.venv')), false, 'the fixture has a flow host environment');

  const result = await runBash(dir, [join(dir, INIT_SCRIPTS_DIR, SCRIPT), 'write', 'feat_x']);

  assert.equal(result.status, 2, `${result.stdout}\n${result.stderr}`);
  assert.equal(result.stdout, '');
  const lines = result.stderr.split('\n').filter((line) => line !== '');
  assert.equal(lines.length, 1, result.stderr);
  assert.ok(lines[0].startsWith('run-summary: the flow host is not provisioned ('), lines[0]);
  assert.match(lines[0], /flow-host-provision\.sh/);
});

test(`write reaches ${SUMMARY_SCRIPT} through the flow host's uv run, with every shipped package on PYTHONPATH`, async (t) => {
  const f = await routedFixture(t, [SUMMARY_SCRIPT, REPORTS_SCRIPT]);

  const result = await f.run(['write', 'feat_x']);

  assert.equal(result.status, 0, `${result.stdout}\n${result.stderr}`);
  assert.equal(result.stdout, expectedStubOutput(f.py, SUMMARY_SCRIPT, ['write', 'feat_x']));
});

test(`write-round, write-docs and put-back reach ${SUMMARY_SCRIPT} with both arguments untouched`, async (t) => {
  const f = await routedFixture(t, [SUMMARY_SCRIPT, REPORTS_SCRIPT]);

  for (const verb of ['write-round', 'write-docs', 'put-back']) {
    const result = await f.run([verb, 'feat_x']);

    assert.equal(result.status, 0, `${verb}: ${result.stdout}\n${result.stderr}`);
    assert.equal(result.stdout, expectedStubOutput(f.py, SUMMARY_SCRIPT, [verb, 'feat_x']));
  }
});

test(`report reaches ${REPORTS_SCRIPT} through the flow host's uv run, with every shipped package on PYTHONPATH`, async (t) => {
  const f = await routedFixture(t, [SUMMARY_SCRIPT, REPORTS_SCRIPT]);
  const args = ['report', 'feat_x', 'task-plan-writer', posix.join(f.stateDir, 'scratch', 'r.json')];

  const result = await f.run(args);

  assert.equal(result.status, 0, `${result.stdout}\n${result.stderr}`);
  assert.equal(result.stdout, expectedStubOutput(f.py, REPORTS_SCRIPT, args));
});

test(`report with no ${REPORTS_SCRIPT} in the environment is refused with the provisioning remedy, and nothing runs`, async (t) => {
  const f = await routedFixture(t, [SUMMARY_SCRIPT]);

  const result = await f.run(['report', 'feat_x', 'task-plan-writer', posix.join(f.stateDir, 'scratch', 'r.json')]);

  assert.equal(result.status, 2, `${result.stdout}\n${result.stderr}`);
  assert.equal(result.stdout, '');
  const lines = result.stderr.split('\n').filter((line) => line !== '');
  assert.equal(lines.length, 1, result.stderr);
  assert.ok(lines[0].startsWith('run-summary: the flow host is not provisioned ('), lines[0]);
  assert.ok(lines[0].includes(`has no ${REPORTS_SCRIPT}`), lines[0]);
  assert.match(lines[0], /flow-host-provision\.sh/);
});

test('init writes the script with mode 0755', async (t) => {
  const dir = await initFixture(t);
  const path = join(dir, INIT_SCRIPTS_DIR, SCRIPT);

  assert.ok(existsSync(path), `${path} was not written`);
  assert.equal(statSync(path).mode & 0o777, 0o755);
});

test('the generated profile allow-lists the script in every form it allow-lists flow-walker.sh', async (t) => {
  const dir = await initFixture(t);
  const allow = JSON.parse(readFileSync(join(dir, PROFILE), 'utf8')).permissions?.allow ?? [];

  const modelEntries = allow.filter((entry) => entry.includes(`/${MODEL_SCRIPT}`));
  assert.ok(modelEntries.length > 0, `the profile carries no ${MODEL_SCRIPT} entry to model on`);
  for (const entry of modelEntries) {
    const expected = entry.split(`/${MODEL_SCRIPT}`).join(`/${SCRIPT}`);
    assert.ok(allow.includes(expected), `the profile lacks ${expected}`);
  }
});
