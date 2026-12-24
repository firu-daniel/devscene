/**
 * A configuration that still holds `execution.scriptDrivenPlanning`, against the compiled CLI.
 *
 * **The rule this suite enforces: a leftover removed setting, whatever its value, stops no command and
 * is reported as removed, and deletable once `init --upgrade` has run; every other unknown key stays
 * an error; and `init` never writes the setting.**
 *
 * Not covered here: what `config set` does when asked to write the setting itself.
 */

import assert from 'node:assert/strict';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, it } from 'node:test';

import { checkConfigShape, removedSettingWritten } from '../dist/config/check.js';
import { CASE_CONCURRENCY } from './helpers/concurrency.mjs';
import { createFixture, plantFlowHostEnvironment, readJson, runCli } from './helpers/fixture.mjs';

const CONFIG_FILE = 'devscene.config.json';
const CLAUDE_HOME_VARIABLE = 'CLAUDE_CONFIG_DIR';
const KEY = 'scriptDrivenPlanning';
const PATH = `execution.${KEY}`;

/** What the report must say of the key, on the one line that names it: removed, upgrade first, then delete. */
const REPORTED = /execution\.scriptDrivenPlanning: .*was removed.*init --upgrade.*can be deleted/;

const LEFTOVER_VALUES = [true, false, 'yes', 1, null, {}];

function assertOk(result, label) {
  assert.equal(result.status, 0, `${label} exited ${result.status}\n${result.stderr}\n${result.stdout}`);
}

/** A repository wired by the compiled `init`, with a built driver environment and its own agent-runner home. */
async function wired(t) {
  const home = await createFixture({ git: false });
  t.after(home.cleanup);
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
  const { dir } = fixture;
  const run = (args) => runCli(dir, args, { [CLAUDE_HOME_VARIABLE]: home.dir });
  assertOk(await run(['init']), 'init');
  plantFlowHostEnvironment(dir);
  return { dir, path: join(dir, CONFIG_FILE), run };
}

function editConfig({ path }, edit) {
  const config = readJson(path);
  edit(config);
  writeFileSync(path, `${JSON.stringify(config, null, 2)}\n`);
}

const leaveSetting = (repo, value) =>
  editConfig(repo, (config) => {
    config.execution = { ...config.execution, [KEY]: value };
  });

describe('a leftover removed setting', { concurrency: CASE_CONCURRENCY }, () => {
  for (const value of LEFTOVER_VALUES) {
    it(`${JSON.stringify(value)} stops no command, and each command that reports problems names it`, async (t) => {
      const repo = await wired(t);
      leaveSetting(repo, value);

      const init = await repo.run(['init']);
      assertOk(init, 'init');
      assert.match(init.stderr, REPORTED, 'init did not report the setting');

      const list = await repo.run(['config', 'list']);
      assertOk(list, 'config list');
      assert.match(list.stderr, REPORTED, 'config list did not report the setting');

      assertOk(await repo.run(['config', 'get', 'defaultBranch']), 'config get defaultBranch');

      const set = await repo.run(['config', 'set', 'agentEffort', 'high']);
      assertOk(set, 'config set agentEffort high');
      assert.match(set.stderr, REPORTED, 'config set did not report the setting');
      assert.equal(readJson(repo.path).agentEffort, 'high');

      const doctor = await repo.run(['doctor']);
      assertOk(doctor, 'doctor');
      const lines = `${doctor.stdout}\n${doctor.stderr}`.split('\n');
      const warning = lines.find((line) => /^! WARN {2}config\s/.test(line));
      assert.ok(warning, `doctor printed no WARN config line\n${lines.join('\n')}`);
      assert.match(warning, REPORTED);
      assert.ok(!lines.some((line) => /FAIL {2}config\s/.test(line)), `doctor failed config\n${lines.join('\n')}`);
    });
  }

  it('does not stop init --upgrade', async (t) => {
    const repo = await wired(t);
    leaveSetting(repo, true);

    assertOk(await repo.run(['init', '--upgrade']), 'init --upgrade');
  });

  it('is not in the file init writes, nor in the one init --reset-config writes over it', async (t) => {
    const repo = await wired(t);
    const holdsKey = () => Object.hasOwn(readJson(repo.path).execution ?? {}, KEY);
    assert.equal(holdsKey(), false, 'init wrote the setting');

    leaveSetting(repo, true);
    assertOk(await repo.run(['init', '--reset-config']), 'init --reset-config');
    assert.equal(holdsKey(), false, 'init --reset-config kept the setting');
  });

  it('is told apart from a misspelt neighbour and from the same name elsewhere, which are errors', async (t) => {
    const repo = await wired(t);
    const config = readJson(repo.path);
    const cases = [
      ['execution.scriptDrivenPlaning', { ...config, execution: { scriptDrivenPlaning: true } }],
      [KEY, { ...config, [KEY]: true }],
      // One top-level key whose own name holds the dot.
      [PATH, { ...config, [PATH]: true }],
    ];

    for (const [path, broken] of cases) {
      const problem = checkConfigShape(broken).find((entry) => entry.path === path);
      assert.equal(problem?.severity, 'error', `${path} is not an error`);
      assert.match(problem.message, /unknown key/);

      writeFileSync(repo.path, `${JSON.stringify(broken, null, 2)}\n`);
      const refused = await repo.run(['config', 'get', 'defaultBranch']);
      assert.equal(refused.status, 1, `config get accepted ${path}`);
      assert.ok(refused.stderr.includes(`${path}: unknown key`), refused.stderr);
    }
  });
});

describe('removedSettingWritten', () => {
  it('answers for the path itself, a path beneath it, and an object that holds it', () => {
    const answers = [
      removedSettingWritten(['execution', KEY], false),
      removedSettingWritten(['execution', KEY, 'phase'], true),
      removedSettingWritten(['execution'], { target: 'local', [KEY]: null }),
    ];
    for (const answer of answers) {
      assert.equal(answer?.path, PATH);
      assert.match(`${answer.path}: ${answer.message}`, REPORTED);
    }
  });

  it('answers undefined for a write that does not put the setting in the file', () => {
    assert.equal(removedSettingWritten(['execution', 'keepAwake'], false), undefined);
    assert.equal(removedSettingWritten(['execution'], { target: 'local' }), undefined);
    assert.equal(removedSettingWritten(['execution'], 'local'), undefined);
    assert.equal(removedSettingWritten([KEY], true), undefined);
  });
});
