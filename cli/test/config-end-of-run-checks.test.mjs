/**
 * The `endOfRunChecks` key: its structural check through `config set` / `get` against the compiled
 * CLI, and the accessor that lists the scripts it names.
 *
 * **The rule this suite exists to enforce: every `endOfRunChecks` entry carries a unique legal
 * `name`, a `check` and a `fix` that are repo-relative script paths, and optionally `helpers` of the
 * same form; a `set` that breaks that names the place and writes nothing.** A refusal is asserted on
 * the bytes on disk: the whole tree is snapshotted before and compared after.
 *
 * Whether a path names a real file is not the shape check's question, so no case here plants one.
 *
 * It reads one fixed schema file, not a tree, so it owes no `treeGuards` entry.
 */

import assert from 'node:assert/strict';
import { join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

import { checkConfigShape } from '../dist/config/check.js';
import { END_OF_RUN_CHECK_NAME_PATTERN, endOfRunCheckScripts, SCRIPT_PATH_PATTERN } from '../dist/config/model.js';
import { createFixture, readJson, runCli, snapshotTree } from './helpers/fixture.mjs';

const CONFIG_FILE = 'devscene.config.json';
const SCHEMA_FILE = fileURLToPath(new URL('../../schemas/devscene.config.schema.json', import.meta.url));

/** A repository whose stack detection resolves every command, so `init` writes a config the check passes. */
function nodeProjectFiles() {
  return {
    'package.json': {
      name: 'fixture-project',
      private: true,
      version: '0.0.0',
      scripts: { typecheck: 'echo typecheck', test: 'echo test', build: 'echo build', dev: 'echo dev' },
    },
    'README.md': '# fixture project\n',
  };
}

async function wiredFixture(t) {
  const fixture = await createFixture({ files: nodeProjectFiles() });
  t.after(fixture.cleanup);
  const result = await runCli(fixture.dir, ['init']);
  assert.equal(result.status, 0, `init exited ${result.status}\n${result.stdout}\n${result.stderr}`);
  return fixture.dir;
}

const PATHS = {
  name: 'machine-paths',
  check: 'scripts/check-machine-paths.sh',
  fix: 'scripts/fix-machine-paths.sh',
  helpers: ['scripts/lib/machine-paths.sh', '.tools/scan..v2.py'],
};
const FORMAT = { name: 'format', check: 'check.sh', fix: 'fix.sh' };

/** `entry` without `key`. */
function without(entry, key) {
  const copy = { ...entry };
  delete copy[key];
  return copy;
}

/** The opening of the refusal of a script path outside its pattern. */
function notAPath(value) {
  return `${JSON.stringify(value)} is not a repo-relative script path: write it from the repository root`;
}

test('set accepts well-formed entries, with and without helpers, and get reads them back', async (t) => {
  const dir = await wiredFixture(t);
  const checks = [PATHS, FORMAT];

  const set = await runCli(dir, ['config', 'set', 'endOfRunChecks', JSON.stringify(checks)]);
  assert.equal(set.status, 0, `set exited ${set.status}\n${set.stdout}\n${set.stderr}`);

  assert.deepEqual(readJson(join(dir, CONFIG_FILE)).endOfRunChecks, checks);
  const get = await runCli(dir, ['config', 'get', 'endOfRunChecks']);
  assert.equal(get.status, 0, `get exited ${get.status}\n${get.stdout}\n${get.stderr}`);
  assert.deepEqual(JSON.parse(get.stdout), checks);
});

test('set refuses a malformed endOfRunChecks value and writes nothing', async (t) => {
  const dir = await wiredFixture(t);

  const refused = [
    ['a non-array', FORMAT, 'endOfRunChecks: must be an array of objects'],
    ['a non-object entry', [FORMAT, 'check.sh'], 'endOfRunChecks[1]: must be an object'],
    ['an unknown key', [{ ...FORMAT, layer: 'cli' }], 'endOfRunChecks[0].layer: unknown key'],
    ['a missing name', [without(FORMAT, 'name')], 'endOfRunChecks[0].name: is required'],
    ['a missing check', [without(FORMAT, 'check')], 'endOfRunChecks[0].check: is required'],
    ['a missing fix', [without(FORMAT, 'fix')], 'endOfRunChecks[0].fix: is required'],
    ['a non-string name', [{ ...FORMAT, name: 1 }], 'endOfRunChecks[0].name: must be a string, not a number'],
    ['a non-string check', [{ ...FORMAT, check: null }], 'endOfRunChecks[0].check: must be a string, not null'],
    ['a non-string fix', [{ ...FORMAT, fix: ['fix.sh'] }], 'endOfRunChecks[0].fix: must be a string, not an array'],
    ['a name outside its pattern', [{ ...FORMAT, name: 'Format' }], 'endOfRunChecks[0].name: "Format" is not a check name: write'],
    ['an empty path', [{ ...FORMAT, check: '' }], `endOfRunChecks[0].check: ${notAPath('')}`],
    ['an absolute path', [{ ...FORMAT, check: '/bin/check.sh' }], `endOfRunChecks[0].check: ${notAPath('/bin/check.sh')}`],
    ['a path leaving the repository', [{ ...FORMAT, fix: 'a/../../fix.sh' }], `endOfRunChecks[0].fix: ${notAPath('a/../../fix.sh')}`],
    ['a glob', [{ ...FORMAT, fix: 'scripts/*.sh' }], `endOfRunChecks[0].fix: ${notAPath('scripts/*.sh')}`],
    ['a non-array helpers', [{ ...FORMAT, helpers: 'lib.sh' }], 'endOfRunChecks[0].helpers: must be an array of script paths'],
    ['a helper outside the pattern', [{ ...FORMAT, helpers: ['lib.sh', 'my lib.sh'] }], `endOfRunChecks[0].helpers[1]: ${notAPath('my lib.sh')}`],
    ['a non-string helper', [{ ...FORMAT, helpers: [{}] }], 'endOfRunChecks[0].helpers[0]: must be a string, not an object'],
    ['a repeated name', [FORMAT, PATHS, { ...PATHS, name: 'format' }], 'endOfRunChecks[2].name: "format" is already the name of endOfRunChecks[0]'],
  ];
  for (const [name, value, expected] of refused) {
    await t.test(`${name} is refused`, async () => {
      const before = await snapshotTree(dir);
      const { status, stdout, stderr } = await runCli(dir, ['config', 'set', 'endOfRunChecks', JSON.stringify(value)]);
      assert.equal(status, 1, `set exited ${status}\n${stdout}\n${stderr}`);
      assert.ok(stderr.includes(expected), `stderr does not carry ${JSON.stringify(expected)}\n${stderr}`);
      assert.deepEqual(await snapshotTree(dir), before, 'a refused set changed the tree');
    });
  }
});

test('an absent key and an empty list are both reported as no problem', () => {
  const config = {
    version: 1,
    defaultBranch: 'main',
    stateDir: 'devscene/',
    layers: [{ name: 'general', path: '.', conventions: 'conventions.md' }],
    commands: { typecheck: 'echo typecheck', test: 'echo test' },
  };
  assert.deepEqual(checkConfigShape(config), []);
  assert.deepEqual(checkConfigShape({ ...config, endOfRunChecks: [] }), []);
  assert.deepEqual(endOfRunCheckScripts(config), []);
});

test("both patterns are the schema's own", () => {
  const { name, check, fix, helpers } = readJson(SCHEMA_FILE).properties.endOfRunChecks.items.properties;
  assert.equal(END_OF_RUN_CHECK_NAME_PATTERN.source, new RegExp(name.pattern).source);
  for (const property of [check, fix, helpers.items]) {
    assert.equal(SCRIPT_PATH_PATTERN.source, new RegExp(property.pattern).source);
  }
});

test('endOfRunCheckScripts lists check, fix and helpers in order, each path once under its first entry', () => {
  const endOfRunChecks = [
    { name: 'first', check: 'a/check.sh', fix: 'a/fix.sh', helpers: ['a/lib.sh'] },
    { name: 'second', check: 'b/check.sh', fix: 'a/fix.sh', helpers: ['a/lib.sh', 'b/lib.sh', 'b/check.sh'] },
  ];
  assert.deepEqual(endOfRunCheckScripts({ endOfRunChecks }), [
    { path: 'a/check.sh', name: 'first' },
    { path: 'a/fix.sh', name: 'first' },
    { path: 'a/lib.sh', name: 'first' },
    { path: 'b/check.sh', name: 'second' },
    { path: 'b/lib.sh', name: 'second' },
  ]);
});

test('endOfRunCheckScripts skips what is malformed and never throws', () => {
  for (const endOfRunChecks of [null, 'check.sh', 7, {}, [null, 'check.sh', 7, [], {}]]) {
    assert.deepEqual(endOfRunCheckScripts({ endOfRunChecks }), [], JSON.stringify(endOfRunChecks));
  }
  const endOfRunChecks = [
    { name: 'partial', check: '../check.sh', fix: 'fix.sh', helpers: [null, 'a b.sh', 'lib.sh'] },
    { name: 7, check: 'other.sh', fix: null, helpers: 'lib2.sh' },
  ];
  assert.deepEqual(endOfRunCheckScripts({ endOfRunChecks }), [
    { path: 'fix.sh', name: 'partial' },
    { path: 'lib.sh', name: 'partial' },
    { path: 'other.sh', name: 'endOfRunChecks[1]' },
  ]);
});
