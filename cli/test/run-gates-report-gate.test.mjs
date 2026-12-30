/**
 * `scripts/run-gates.sh` → `gate_report`, and gate 6a's call of it.
 *
 * **The rule this suite enforces: gate 6a's output is a report — a run-gates.sh unit graded by
 * `gate_report` prints its output under a REPORT line and fails no round.** A non-empty log prints
 * the `REPORT` line and the log indented by eight spaces, records `unit_status` `ok`, pushes onto
 * neither `passed` nor `failed`, and names the unit once in `reported_list`; an empty log passes as
 * an `ok` line.
 *
 * The suite reads one fixed file, `scripts/run-gates.sh`, and is therefore not a tree guard. Each
 * case extracts the top-level `gate_report() {` … `}` block from it and runs it in a bash driver
 * under its own `os.tmpdir()` directory, removed in process, that sources a copy of
 * `scripts/lib/gate-round-lib.sh` for `gr_gate_line` and seeds the globals the helper reads.
 *
 * Deliberately not covered: running `scripts/run-gates.sh` whole, which only a Run gates round does.
 */

import assert from 'node:assert/strict';
import { copyFile, mkdtemp, readFile, realpath, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';

import { runBash, WORKSPACE_ROOT } from './helpers/fixture.mjs';

const RUN_GATES = join(WORKSPACE_ROOT, 'scripts', 'run-gates.sh');
const ROUND_LIB = join(WORKSPACE_ROOT, 'scripts', 'lib', 'gate-round-lib.sh');

const STATE = 'echo "failed=${#failed[@]} passed=${#passed[@]} status=$unit_status reported=$reported_list"';
const REPORT_DETAIL = 'printed 2 line(s); report-only, never fails the round';

/** The `gate_report() {` … first column-0 `}` block of `scripts/run-gates.sh`. */
async function extractGateReport() {
  const text = await readFile(RUN_GATES, 'utf8');
  const match = /^gate_report\(\) \{\n[\s\S]*?\n\}\n/m.exec(text);
  assert.ok(match, 'scripts/run-gates.sh defines no top-level `gate_report() {` … `}` block');
  return match[0];
}

/** Run each bash line through `gate_report`'s driver, printing the globals after each. */
async function drive(t, calls) {
  const root = await realpath(await mkdtemp(join(tmpdir(), 'run-gates-report-')));
  t.after(() => rm(root, { recursive: true, force: true }));
  const lib = join(root, 'gate-round-lib.sh');
  await copyFile(ROUND_LIB, lib);
  const driver = join(root, 'driver.sh');
  await writeFile(
    driver,
    [
      'set -uo pipefail',
      '. "$1" || exit 99',
      'failed=(seed-fail)',
      'passed=(seed-pass)',
      'reported_list=""',
      'unit_status=""',
      'unit_secs=0',
      'log="$2/log"',
      await extractGateReport(),
      ...calls.flatMap((c) => [c, STATE]),
      '',
    ].join('\n'),
  );
  const r = await runBash(root, [driver, lib, root]);
  // A whole-second duration can tick over mid-call; every other byte is compared exactly.
  return { ...r, stdout: r.stdout.replace(/ \(\d+ s\)\n/g, ' (N s)\n') };
}

test('(a) a command printing two lines is REPORTed, indented, and fails nothing', async (t) => {
  const r = await drive(t, [`gate_report "unit 6a" printf 'a\\nb\\n'`]);
  assert.equal(r.stderr, '');
  assert.equal(r.status, 0);
  assert.equal(
    r.stdout,
    `  REPORT unit 6a — ${REPORT_DETAIL} (N s)\n` +
      '        a\n' +
      '        b\n' +
      'failed=1 passed=1 status=ok reported=unit 6a (2 line(s))\n',
  );
});

test('(b) a silent command passes as an ok line and reports nothing', async (t) => {
  const r = await drive(t, ['gate_report "unit 6a" true']);
  assert.equal(r.stderr, '');
  assert.equal(r.stdout, '  ok    unit 6a (N s)\nfailed=1 passed=2 status=ok reported=\n');
});

test('(c) a unit reported twice is named in reported_list once', async (t) => {
  const call = `gate_report "unit 6a" printf 'a\\nb\\n'`;
  const r = await drive(t, [call, call]);
  assert.equal(r.stderr, '');
  const states = r.stdout.split('\n').filter((l) => l.startsWith('failed='));
  assert.deepEqual(states, [
    'failed=1 passed=1 status=ok reported=unit 6a (2 line(s))',
    'failed=1 passed=1 status=ok reported=unit 6a (2 line(s))',
  ]);
});

test('(d) the 6a arm runs check-machine-paths.sh under gate_report, never gate_silent', async () => {
  // A source assertion, the last resort: the arm is reachable only through a whole round, which
  // this suite does not run.
  const text = await readFile(RUN_GATES, 'utf8');
  const arm = /^[ \t]*6a\)\n([\s\S]*?);;/m.exec(text);
  assert.ok(arm, 'scripts/run-gates.sh has no `6a)` arm');
  assert.ok(
    arm[1].includes('gate_report "6a no machine paths" bash scripts/check-machine-paths.sh'),
    'the 6a arm does not call gate_report on scripts/check-machine-paths.sh',
  );
  assert.deepEqual(
    text.split('\n').filter((l) => l.includes('gate_silent "6a')),
    [],
  );
});
