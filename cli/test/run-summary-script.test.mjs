/**
 * `run-summary.sh` — the hand-off to the flow host's `devscene-run-summary`, driven against the copy
 * `init` shipped into a throwaway fixture.
 *
 * **The rule this suite enforces: an unprovisioned checkout is refused with exit 2, one stderr line
 * naming the provisioning remedy and nothing on stdout; `init` writes the script executable; and the
 * generated permission profile allow-lists it in every form it allow-lists `flow-walker.sh`.** The
 * forms are read off the generated profile rather than restated, so a change to the profile's forms
 * moves both scripts together.
 *
 * Not covered here: the command's own behaviour, which `devscene-flow-host/tests/` covers.
 *
 * Every fixture repository is built under the system temp directory and torn down in process.
 */

import assert from 'node:assert/strict';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';

import { INIT_SCRIPTS_DIR, createFixture, runBash, runCli } from './helpers/fixture.mjs';

const SCRIPT = 'run-summary.sh';
const MODEL_SCRIPT = 'flow-walker.sh';
const PROFILE = '.claude/settings.autonomous.json';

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
