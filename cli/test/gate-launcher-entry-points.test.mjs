import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import assert from 'node:assert/strict';

import { WORKSPACE_ROOT } from './helpers/fixture.mjs';

/**
 * The rule this suite enforces: no session's instructions issue the gate launcher. The two
 * implementation cores, the mode contract and the four implementation forks name neither the
 * `<gate_launcher>` binding nor `launch-sandboxed-gates.sh`, and the core's G.1 issues the run form.
 * Only the run driver issues the launcher: a session has no per-run profile for it to read, so a
 * launcher issued there can only be refused.
 *
 * This is a source guard, the last resort `.claude/context/conventions.md` → `## The testing bar`
 * permits. The route is instruction prose an orchestrator session reads, so no behavioural test
 * reaches it. The checkers are pure functions over text, and case (c) proves they fire by feeding
 * them violating text held as strings; no file is written.
 *
 * Deliberately not covered: whether a live session issues the run form. That needs a live session,
 * which no test in this package starts.
 *
 * The G.1 assertion reads one section, sliced from its heading to the next heading of the same or a
 * higher level, so a match elsewhere in the file cannot satisfy it; a heading that is not found
 * fails its case by name.
 */

const read = (rel) => ({ rel, text: readFileSync(join(WORKSPACE_ROOT, rel), 'utf8') });

const CORE = read('plugin/instructions/plan_orchestration_instructions_core.md');
const FILES = [
  CORE,
  read('plugin/instructions/user_review_fixes_instructions_core.md'),
  read('plugin/instructions/mode_contract.md'),
  read('plugin/instructions/plan_orchestration_instructions_autonomous.md'),
  read('plugin/instructions/plan_orchestration_instructions_semi_autonomous.md'),
  read('plugin/instructions/user_review_fixes_instructions_autonomous.md'),
  read('plugin/instructions/user_review_fixes_instructions_semi_autonomous.md'),
];

const LAUNCHER_NAMES = ['<gate_launcher>', 'launch-sandboxed-gates.sh'];
const RUN_FORM =
  'Issue the run form: run `bash <scripts_dir>/run-test-suite.sh <gate_key>_round_<gate_round>`';

function section(file, heading) {
  const lines = file.text.split('\n');
  const start = lines.findIndex((line) => line === heading);
  assert.notEqual(start, -1, `${file.rel}: heading not found: ${heading}`);
  const level = heading.match(/^#+/)[0].length;
  const end = lines.findIndex(
    (line, i) => i > start && /^#+ /.test(line) && line.match(/^#+/)[0].length <= level,
  );
  return { where: `${file.rel} → ${heading}`, text: lines.slice(start, end === -1 ? undefined : end).join('\n') };
}

function launcherProblems(text) {
  return LAUNCHER_NAMES.filter((name) => text.includes(name)).map((name) => `names "${name}"`);
}

function runFormProblems(text) {
  return text.includes(RUN_FORM) ? [] : [`does not contain "${RUN_FORM}"`];
}

test('(a) no core, mode contract or fork names the gate launcher', () => {
  for (const file of FILES) {
    assert.deepEqual(launcherProblems(file.text), [], file.rel);
  }
});

test('(b) the core G.1 issues the run form', () => {
  const g1 = section(CORE, '### G.1 Run the gates');
  assert.deepEqual(runFormProblems(g1.text), [], g1.where);
});

test('(c) the checkers report each violating text held as data', () => {
  assert.deepEqual(launcherProblems('| `<gate_launcher>` | `none` — issue the run form. |'), [
    'names "<gate_launcher>"',
  ]);
  assert.deepEqual(
    launcherProblems(
      '2. Run `bash <MAIN_REPO>/<scripts_dir>/launch-sandboxed-gates.sh <repo_root> <gate_key>_round_<gate_round>`.',
    ),
    ['names "launch-sandboxed-gates.sh"'],
  );
  assert.equal(runFormProblems('2. Issue `<gate_launcher>`.').length, 1);
  assert.equal(
    runFormProblems('3. Issue `bash <scripts_dir>/run-test-suite.sh --wait <gate_key>_round_<gate_round>`.').length,
    1,
    'the wait form alone does not satisfy the run-form check',
  );
});
