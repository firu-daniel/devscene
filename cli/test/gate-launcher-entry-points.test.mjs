import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import assert from 'node:assert/strict';

import { WORKSPACE_ROOT } from './helpers/fixture.mjs';

/**
 * The rule this suite enforces: an autonomous engine's Phase G issues the gate launcher only on
 * its headless / watcher entry point, and its manual / interactive entry point binds `none`,
 * identically in both autonomous implementation forks; the semi-autonomous forks bind `none`; and
 * the core's G.1 issues the run form on `none`. In a run copy, a hand-started session has no
 * per-run profile for the launcher to read, so a launcher issued there can only be refused.
 *
 * This is a source guard, the last resort `.claude/context/conventions.md` → `## The testing bar`
 * permits. The route is instruction prose an orchestrator session reads, so no behavioural test
 * reaches it. The checker is a pure function over a row's text, and case (d) proves it fires by
 * feeding it violating rows held as strings; no file is written.
 *
 * Deliberately not covered: whether a live session places itself on the right entry point. That
 * needs a live session, which no test in this package starts.
 *
 * Each assertion reads one section, sliced from its heading to the next heading of the same or a
 * higher level, so a match elsewhere in the file cannot satisfy it; a heading that is not found
 * fails its case by name.
 */

const read = (rel) => ({ rel, text: readFileSync(join(WORKSPACE_ROOT, rel), 'utf8') });

const CORE = read('plugin/instructions/plan_orchestration_instructions_core.md');
const TASK_FORK = read('plugin/instructions/plan_orchestration_instructions_autonomous.md');
const REVIEW_FORK = read('plugin/instructions/user_review_fixes_instructions_autonomous.md');
const TASK_SEMI = read('plugin/instructions/plan_orchestration_instructions_semi_autonomous.md');
const REVIEW_SEMI = read('plugin/instructions/user_review_fixes_instructions_semi_autonomous.md');

const BINDINGS = '## Mode contract — bindings';
const ROW_PREFIX = '| `<gate_launcher>` | ';
const HEADLESS = '**Headless / watcher entry point:** ';
const MANUAL = '**Manual / interactive entry point:** ';
const LAUNCHER =
  '`bash <MAIN_REPO>/<scripts_dir>/launch-sandboxed-gates.sh <repo_root> <gate_key>_round_<gate_round>`';
const LAUNCHER_SCRIPT = 'launch-sandboxed-gates.sh';
const NONE_ARM = '`none` — ';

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

function gateLauncherRow(file) {
  const sec = section(file, BINDINGS);
  const rows = sec.text.split('\n').filter((l) => l.startsWith(ROW_PREFIX));
  assert.equal(rows.length, 1, `${sec.where}: expected one row starting "${ROW_PREFIX}", found ${rows.length}`);
  return rows[0];
}

function autonomousRowProblems(row) {
  const problems = [];
  const h = row.indexOf(HEADLESS);
  const m = row.indexOf(MANUAL);
  if (h === -1) problems.push(`no "${HEADLESS}" marker`);
  if (m === -1) problems.push(`no "${MANUAL}" marker`);
  else if (h !== -1 && m < h) problems.push(`"${MANUAL}" comes before "${HEADLESS}"`);
  if (h !== -1) {
    const headlessEnd = m > h ? m : row.length;
    const headlessArm = row.slice(h + HEADLESS.length, headlessEnd);
    if (!headlessArm.includes(LAUNCHER)) problems.push(`the headless arm does not contain ${LAUNCHER}`);
  }
  if (m !== -1) {
    const manualArm = row.slice(m + MANUAL.length);
    if (!manualArm.startsWith(NONE_ARM)) problems.push(`the manual arm does not start with "${NONE_ARM}"`);
    if (manualArm.includes(LAUNCHER_SCRIPT)) problems.push(`the manual arm names "${LAUNCHER_SCRIPT}"`);
  }
  return problems;
}

test('(a) both autonomous forks bind the launcher by entry point, identically', () => {
  const taskRow = gateLauncherRow(TASK_FORK);
  const reviewRow = gateLauncherRow(REVIEW_FORK);
  assert.deepEqual(autonomousRowProblems(taskRow), [], `${TASK_FORK.rel}: <gate_launcher> row`);
  assert.deepEqual(autonomousRowProblems(reviewRow), [], `${REVIEW_FORK.rel}: <gate_launcher> row`);
  assert.ok(taskRow === reviewRow, `${TASK_FORK.rel} and ${REVIEW_FORK.rel}: the <gate_launcher> rows differ`);
});

test('(b) both semi-autonomous forks bind none', () => {
  for (const fork of [TASK_SEMI, REVIEW_SEMI]) {
    const row = gateLauncherRow(fork);
    assert.ok(
      row.slice(ROW_PREFIX.length).startsWith(NONE_ARM),
      `${fork.rel} → ${BINDINGS}: the <gate_launcher> value does not start with "${NONE_ARM}"`,
    );
  }
});

test('(c) the core G.1 issues the run form on none', () => {
  const g1 = section(CORE, '### G.1 Run the gates');
  const clause = 'When `<gate_launcher>` is `none`, issue the run form';
  assert.ok(g1.text.includes(clause), `${g1.where}: "${clause}" not found`);
});

test('(d) the checker reports each violating row held as data', async (t) => {
  const row = gateLauncherRow(TASK_FORK);
  const m = row.indexOf(MANUAL);
  const h = row.indexOf(HEADLESS);
  const lead = row.slice(0, h);
  const headlessArm = row.slice(h, m).trimEnd();
  const manualArm = row.slice(m).replace(/ \|$/, '');

  await t.test('the unedited row has no problems', () => {
    assert.deepEqual(autonomousRowProblems(row), []);
  });

  const violations = {
    'manual arm removed': `${row.slice(0, m).trimEnd()} |`,
    'manual arm routed to the launcher': row.replace(`${MANUAL}\`none\``, `${MANUAL}${LAUNCHER}`),
    'arms swapped': `${lead}${manualArm} ${headlessArm} |`,
    'headless command removed': row.replace(LAUNCHER, ''),
  };
  for (const [name, bad] of Object.entries(violations)) {
    await t.test(name, () => {
      assert.notEqual(bad, row, `${name}: the edit changed nothing`);
      const problems = autonomousRowProblems(bad);
      assert.ok(problems.length > 0, `${name}: no problem reported`);
      t.diagnostic(`${name}: ${problems.join('; ')}`);
    });
  }
});
