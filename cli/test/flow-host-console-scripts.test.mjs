/**
 * The flow host's console scripts, each run through the library launcher from a fixture `init` wrote.
 *
 * **The rule this suite enforces: every console script the shipped workspace declares runs through
 * `hr_flow_host_exec` from the tree `init` writes.** Each command is called with no arguments, so
 * it must load, parse and refuse: the exit status is that command's own usage status and stderr is
 * one line under its own prefix, with no traceback. Status and prefix are read off each command's
 * `main`: `devscene-flow-walker` answers a usage error with exit 1 under `flow-walker: `,
 * `devscene-run-driver` with its fault status 2 under `run-driver: `, and `devscene-run-summary` and
 * `devscene-run-reports` with exit 1 under `run-summary: `.
 *
 * The fixture borrows this checkout's provisioned environment through `linkWalkerEnv`, as every
 * walker suite does, and skips where that environment was never built or lacks one of the
 * commands; it never builds one.
 */

import assert from 'node:assert/strict';
import { accessSync, constants as fsConstants, readFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';

import { flowHostEnvDir } from '../dist/flowHost/layout.js';
import { flowHostProvisionInvocation } from '../dist/flowHost/provision.js';
import { INIT_SCRIPTS_DIR, runBash, WORKSPACE_ROOT } from './helpers/fixture.mjs';
import { walkerFixture, walkerUnavailable } from './helpers/walker.mjs';

const COMMANDS = [
  { script: 'devscene-flow-walker', status: 1, prefix: 'flow-walker: ' },
  { script: 'devscene-run-driver', status: 2, prefix: 'run-driver: ' },
  { script: 'devscene-run-summary', status: 1, prefix: 'run-summary: ' },
  { script: 'devscene-run-reports', status: 1, prefix: 'run-summary: ' },
];

/** The reason the borrowed environment cannot run every command, or `false`. */
function unavailable() {
  const walker = walkerUnavailable();
  if (walker) return walker;
  const config = JSON.parse(readFileSync(join(WORKSPACE_ROOT, 'devscene.config.json'), 'utf8'));
  const bin = join(WORKSPACE_ROOT, flowHostEnvDir(config), 'bin');
  for (const { script } of COMMANDS) {
    try {
      accessSync(join(bin, script), fsConstants.X_OK);
    } catch {
      return `${join(bin, script)} is not executable: run \`${flowHostProvisionInvocation(config)}\` from ${WORKSPACE_ROOT}, outside the sandbox`;
    }
  }
  return false;
}

const SKIP = unavailable();

test('every console script runs through hr_flow_host_exec from the tree init writes', { skip: SKIP }, async (t) => {
  const { dir, cleanup } = await walkerFixture({ parity: false, qa: false });
  t.after(cleanup);
  const scripts = join(dir, INIT_SCRIPTS_DIR);
  for (const { script, status, prefix } of COMMANDS) {
    await t.test(script, async () => {
      const result = await runBash(dir, [
        '-c',
        '. "$1/lib/harness-run-lib.sh" || exit 99; hr_flow_host_exec "$1" "$2"',
        '_',
        scripts,
        script,
      ]);
      const detail = `${script} exited ${result.status}\n${result.stdout}\n${result.stderr}`;
      assert.equal(result.status, status, detail);
      assert.equal(result.stdout, '', detail);
      const lines = result.stderr.split('\n').filter((line) => line !== '');
      assert.equal(lines.length, 1, detail);
      assert.ok(lines[0].startsWith(prefix), detail);
      assert.equal(result.stderr.includes('Traceback'), false, detail);
    });
  }
});
