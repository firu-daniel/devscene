/**
 * `config set` asked to write `execution.scriptDrivenPlanning`, against the compiled CLI.
 *
 * **The rule this suite enforces: `config set` never writes a removed setting, whichever key path or
 * value would put it in the file, and a refused `set` leaves the whole tree as it was; an edit that
 * does not write it goes through, leftover or not.**
 *
 * Not covered here: how the other commands treat a leftover setting (`removed-setting.test.mjs`).
 */

import assert from 'node:assert/strict';
import { existsSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, it } from 'node:test';

import { CASE_CONCURRENCY } from './helpers/concurrency.mjs';
import { createFixture, readJson, runCli, snapshotTree } from './helpers/fixture.mjs';

const CONFIG_FILE = 'devscene.config.json';
const BACKUP_FILE = `${CONFIG_FILE}.bak`;
const KEY = 'scriptDrivenPlanning';
const PATH = `execution.${KEY}`;

/** The report naming the key as removed, on one line. */
const REPORTED = /execution\.scriptDrivenPlanning: .*was removed/;

/** Every `<key> <value>` pair that would put the setting in the file. */
const REFUSED_FORMS = [
  [PATH, 'true'],
  [PATH, 'false'],
  [PATH, 'yes'],
  [`${PATH}.phase`, 'true'],
  ['execution', `{"${KEY}":true}`],
  ['execution', `{"target":"local","${KEY}":false}`],
];

/** What the configuration holds before the edit: no setting, or a leftover one. */
const STARTING_CONFIGS = [
  ['without the setting', undefined],
  ['with a leftover setting', true],
];

/** A repository wired by the compiled `init`, holding the setting at `leftover` unless that is `undefined`. */
async function wired(t, leftover) {
  const { dir, cleanup } = await createFixture({ files: { 'README.md': '# fixture project\n' } });
  t.after(cleanup);
  const init = await runCli(dir, ['init']);
  assert.equal(init.status, 0, `init exited ${init.status}\n${init.stderr}\n${init.stdout}`);

  const path = join(dir, CONFIG_FILE);
  if (leftover !== undefined) {
    const config = readJson(path);
    config.execution = { ...config.execution, [KEY]: leftover };
    writeFileSync(path, `${JSON.stringify(config, null, 2)}\n`);
  }
  return { dir, path };
}

describe('config set and a removed setting', { concurrency: CASE_CONCURRENCY }, () => {
  for (const [name, leftover] of STARTING_CONFIGS) {
    for (const flags of [[], ['--dry-run']]) {
      it(`refuses every form that writes it, on a configuration ${name}${flags.map((flag) => `, under ${flag}`).join('')}`, async (t) => {
        const { dir } = await wired(t, leftover);
        const before = await snapshotTree(dir);

        for (const [key, value] of REFUSED_FORMS) {
          const label = `config set ${key} ${value}`;
          const result = await runCli(dir, ['config', 'set', key, value, ...flags]);

          assert.equal(result.status, 1, `${label} exited ${result.status}\n${result.stderr}\n${result.stdout}`);
          assert.match(result.stderr, REPORTED, `${label} did not name the setting as removed`);
          assert.deepEqual(await snapshotTree(dir), before, `${label} changed the tree`);
          assert.equal(existsSync(join(dir, BACKUP_FILE)), false, `${label} left a ${BACKUP_FILE}`);
        }
      });
    }
  }

  it('an edit to a neighbouring key keeps a leftover setting as it was, and warns about it', async (t) => {
    const { dir, path } = await wired(t, 'yes');

    const result = await runCli(dir, ['config', 'set', 'execution.keepAwake', 'false']);

    assert.equal(result.status, 0, result.stderr);
    assert.match(result.stderr, REPORTED, 'the leftover setting was not reported');
    assert.deepEqual(readJson(path).execution, { [KEY]: 'yes', keepAwake: false });
  });

  it('replacing the section with an object that does not hold the setting drops a leftover one', async (t) => {
    const { dir, path } = await wired(t, true);

    const result = await runCli(dir, ['config', 'set', 'execution', '{"target":"local"}']);

    assert.equal(result.status, 0, result.stderr);
    assert.doesNotMatch(result.stderr, REPORTED, 'a setting the file no longer holds was reported');
    assert.deepEqual(readJson(path).execution, { target: 'local' });
  });
});
