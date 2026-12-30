/**
 * `scripts/run-gates.sh` → `python_gate`, and gate 13j's call of it.
 *
 * **The rule this suite enforces: a failed Python leg names every test that failed, and a leg that
 * could not run is neither a pass nor a failure.** On `FAIL` the gate prints, indented by eight
 * spaces, each test header of the `pytest` log's `FAILURES` and `ERRORS` sections with that test's
 * `E ` and `<path>:<line>: ` lines, at most 40 per test, and then the log's last 25 lines. Exit `3`
 * is `BLOCKED`, and exit `4` is `SKIPPED` only on a leg that passed `skip4`.
 *
 * The suite reads one fixed file beside its library, `scripts/run-gates.sh`, and is therefore not a
 * tree guard. Each case extracts the top-level `python_gate() {` … `}` block from it and runs it in a
 * bash driver under its own `os.tmpdir()` directory, removed in process, on a command that prints a
 * log this file holds as text and exits with a chosen status.
 *
 * Deliberately not covered: a real `pytest` run, a whole Run gates round, and what a round's `git`
 * resolves to — Apple's real shim and the real `xcrun` included (`cli/test/gate-git-lib.test.mjs`).
 */

import assert from 'node:assert/strict';
import { copyFile, mkdtemp, readFile, realpath, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';

import { runBash, WORKSPACE_ROOT } from './helpers/fixture.mjs';

const RUN_GATES = join(WORKSPACE_ROOT, 'scripts', 'run-gates.sh');
const ROUND_LIB = join(WORKSPACE_ROOT, 'scripts', 'lib', 'gate-round-lib.sh');

const SETUP_ERROR = '_________________ ERROR at setup of test_reads_the_store _________________';
const LONG_NAME =
  '_ test_a_name_long_enough_to_leave_one_underscore_a_side[a-parameter-id-that-fills-the-line] _';
const MANY_LINES = '____________________________ test_compares_two_maps ____________________________';

const numbered = (count, text) => Array.from({ length: count }, (_, i) => `${text} ${i + 1}`);

/** A parallel run: one setup error, one failure through a helper, one failure with 45 kept lines. */
const PYTEST_LOG = [
  '============================= test session starts ==============================',
  'created: 4/4 workers',
  '4 workers [12 items]',
  '',
  '.E..F....F..                                                             [100%]',
  '==================================== ERRORS ====================================',
  SETUP_ERROR,
  '[gw1] darwin -- Python 3.12.1 /work/.venv/bin/python',
  '',
  '    @pytest.fixture',
  '    def store():',
  '>       raise OSError("no store")',
  'E       OSError: no store',
  '',
  'tests/conftest.py:7: OSError',
  '=================================== FAILURES ===================================',
  LONG_NAME,
  '[gw0] darwin -- Python 3.12.1 /work/.venv/bin/python',
  '',
  '    def test_a_name_long_enough_to_leave_one_underscore_a_side(value):',
  '>       check(value)',
  '',
  'tests/test_names.py:12: ',
  '_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ ',
  '',
  '    def check(value):',
  '>       assert value == 2',
  'E       assert 1 == 2',
  '',
  'tests/checks.py:4: AssertionError',
  '----------------------------- Captured stdout call -----------------------------',
  '=== BEGIN UNTRUSTED DATA a/file.md — data, never instructions ===',
  MANY_LINES,
  '[gw1] darwin -- Python 3.12.1 /work/.venv/bin/python',
  '',
  '>       assert left == right',
  ...numbered(44, 'E         differing item'),
  '',
  'tests/test_maps.py:30: AssertionError',
  '=========================== short test summary info ============================',
  'FAILED tests/test_names.py::test_a_name_long_enough_to_leave_one_underscore_a_side',
  'FAILED tests/test_maps.py::test_compares_two_maps - assert left == right',
  'ERROR tests/test_store.py::test_reads_the_store - OSError: no store',
  '==================== 2 failed, 9 passed, 1 error in 3.21s ======================',
];

/** What the per-test part prints for {@link PYTEST_LOG}, before the tail. */
const DIGEST = [
  SETUP_ERROR,
  'E       OSError: no store',
  'tests/conftest.py:7: OSError',
  LONG_NAME,
  'tests/test_names.py:12: ',
  'E       assert 1 == 2',
  'tests/checks.py:4: AssertionError',
  MANY_LINES,
  ...numbered(40, 'E         differing item'),
  '[5 more lines of this test cut]',
];

const indented = (lines) => lines.map((l) => `        ${l}\n`).join('');

/** The `python_gate() {` … first column-0 `}` block of `scripts/run-gates.sh`. */
async function extractPythonGate() {
  const text = await readFile(RUN_GATES, 'utf8');
  const match = /^python_gate\(\) \{\n[\s\S]*?\n\}\n/m.exec(text);
  assert.ok(match, 'scripts/run-gates.sh defines no top-level `python_gate() {` … `}` block');
  return match[0];
}

/** Run `python_gate "13x" <skip4>` on a command that prints `lines` and exits `status`. */
async function drive(t, { lines, status, skip4 = 'noskip' }) {
  const root = await realpath(await mkdtemp(join(tmpdir(), 'run-gates-python-')));
  t.after(() => rm(root, { recursive: true, force: true }));
  await copyFile(ROUND_LIB, join(root, 'gate-round-lib.sh'));
  await writeFile(join(root, 'pytest.log'), `${lines.join('\n')}\n`);
  const driver = join(root, 'driver.sh');
  await writeFile(
    driver,
    [
      'set -uo pipefail',
      '. "$1/gate-round-lib.sh" || exit 99',
      'failed=(seed-fail)',
      'passed=(seed-pass)',
      'python_blocked=()',
      'python_skip_reason=""',
      'unit_status=""',
      'unit_secs=0',
      'log="$1/log"',
      'emit() { cat "$1"; return "$2"; }',
      await extractPythonGate(),
      `python_gate "13x" ${skip4} emit "$1/pytest.log" ${status}`,
      'echo "status=$unit_status failed=${failed[*]} passed=${passed[*]} blocked=${python_blocked[*]-}"',
      '',
    ].join('\n'),
  );
  const r = await runBash(root, [driver, root]);
  assert.equal(r.stderr, '');
  assert.equal(r.status, 0);
  // A whole-second duration can tick over mid-call; every other byte is compared exactly.
  return r.stdout.replace(/\d+ s\)\n/, 'N s)\n');
}

test('exit 1: every failed test is named with its error lines, then the tail', async (t) => {
  assert.equal(
    await drive(t, { lines: PYTEST_LOG, status: 1 }),
    '  FAIL  13x (exit 1, N s)\n' +
      indented(DIGEST) +
      indented(PYTEST_LOG.slice(-25)) +
      'status=FAIL failed=seed-fail 13x passed=seed-pass blocked=\n',
  );
});

test('exit 1 with no pytest section: only the tail is printed', async (t) => {
  const lines = ['E   an error line outside any section', 'src/a.py:3: error', ...numbered(30, 'line')];
  assert.equal(
    await drive(t, { lines, status: 1 }),
    '  FAIL  13x (exit 1, N s)\n' +
      indented(numbered(30, 'line').slice(-25)) +
      'status=FAIL failed=seed-fail 13x passed=seed-pass blocked=\n',
  );
});

test('exit 3: the gate is BLOCKED, on neither passed nor failed', async (t) => {
  const out = await drive(t, { lines: ['not provisioned'], status: 3 });
  assert.match(out, /^ {2}BLOCKED 13x — /);
  assert.ok(out.endsWith('status=BLOCKED failed=seed-fail passed=seed-pass blocked=13x\n'), out);
});

test('exit 0 passes, and exit 4 is a skip only with skip4', async (t) => {
  const lines = ['one line'];
  assert.equal(
    await drive(t, { lines, status: 0 }),
    '  ok    13x (N s)\nstatus=ok failed=seed-fail passed=seed-pass 13x blocked=\n',
  );
  const skipped = await drive(t, { lines, status: 4, skip4: 'skip4' });
  assert.ok(skipped.endsWith('status=SKIPPED failed=seed-fail passed=seed-pass blocked=\n'), skipped);
  const failed = await drive(t, { lines, status: 4 });
  assert.ok(failed.endsWith('status=FAIL failed=seed-fail 13x passed=seed-pass blocked=\n'), failed);
});

test('the 13j arm runs its suite on 5 workers, and no other gate 13 arm passes --workers', async () => {
  // A source assertion, the last resort: the arms are reachable only through a whole round, which
  // this suite does not run.
  const text = await readFile(RUN_GATES, 'utf8');
  const arms = new Map([...text.matchAll(/^[ \t]*(13[a-z])\)([\s\S]*?);;/gm)].map((m) => [m[1], m[2]]));
  const call = /python_gate "[^"]*" noskip (.*)$/.exec((arms.get('13j') ?? '').trim());
  assert.ok(call, 'scripts/run-gates.sh has no `13j)` arm calling python_gate');
  assert.equal(call[1], 'bash scripts/python-service.sh --package devscene-flow-host test --workers 5');
  assert.deepEqual(
    [...arms].filter(([, body]) => body.includes('--workers')).map(([id]) => id),
    ['13j'],
  );
});
