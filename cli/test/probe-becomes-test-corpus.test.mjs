/**
 * The probe-becomes-test convention's wire literals, across the plan writer, both plan reviewers,
 * the probe route and the conventions skeleton.
 *
 * **The rule this suite exists to enforce: the probe-becomes-test literal and the reviewer check
 * label are spelled byte-identically in every file that carries them, each in its stated section.**
 *
 * Registered as a tree guard by the `general` unit of Task 4, which adds its `treeGuards` entry to
 * `devscene.config.json`.
 *
 * Not covered, deliberately:
 * - whether the prose around a literal is correct;
 * - a literal added to a further file;
 * - any scan of the working tree for a leftover probe file, which the owner declined.
 */

import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';

import { WORKSPACE_ROOT } from './helpers/fixture.mjs';

const PROBE_LITERAL = 'a probe that proves a check becomes a committed test';
const CHECK_LABEL = '**No write-then-delete verification.**';
const TRIGGER_ROW = '| **No write-then-delete verification** | Wrong build |';
const TESTING_BAR_BULLET = '- Logging, error handling, and the testing bar a change clears before it counts as done';

const PROCESS_HEADING = '## Process';
const ROUTE_HEADING = '## The route';
const TRIGGERS_HEADING = '### Must Fix triggers';

const TASK_PLAN_WRITER = 'plugin/agents/task-plan-writer.md';
const TASK_PLAN_REVIEWER = 'plugin/agents/task-plan-reviewer.md';
const ARCHITECTURE_REVIEWER = 'plugin/agents/architecture-reviewer.md';
const PROBE_ROUTE = 'plugin/instructions/probe_route.md';
const CONVENTIONS_SKELETON = 'cli/templates/claude/context/conventions.md';

const REVIEWERS = [TASK_PLAN_REVIEWER, ARCHITECTURE_REVIEWER];

/** @param {string} relPath */
function read(relPath) {
  return readFileSync(join(WORKSPACE_ROOT, relPath), 'utf8');
}

/**
 * The section of `text` opened by `heading`, up to the next heading of the same or a higher level.
 * @param {string} file @param {string} text @param {string} heading
 */
function section(file, text, heading) {
  const level = heading.indexOf(' ');
  const lines = text.split('\n');
  const start = lines.indexOf(heading);
  assert.notEqual(start, -1, `${file} has no ${JSON.stringify(heading)} heading`);
  let end = lines.findIndex((line, i) => {
    if (i <= start) return false;
    const m = /^(#+) /.exec(line);
    return m !== null && m[1].length <= level;
  });
  if (end === -1) end = lines.length;
  return lines.slice(start, end).join('\n');
}

/** @param {string} file @param {string} text @param {string} heading */
function assertLiteralInSection(file, text, heading) {
  assert.ok(
    section(file, text, heading).includes(PROBE_LITERAL),
    `${file} ${JSON.stringify(heading)} does not contain ${JSON.stringify(PROBE_LITERAL)}`,
  );
}

/** @param {string} text */
function assertLiteralOnTestingBarBullet(text) {
  const bullet = text.split('\n').filter((line) => line.startsWith(TESTING_BAR_BULLET));
  assert.equal(bullet.length, 1, `${CONVENTIONS_SKELETON} has ${bullet.length} testing-bar bullets, expected 1`);
  assert.ok(
    bullet[0].includes(PROBE_LITERAL),
    `${CONVENTIONS_SKELETON}: the testing-bar bullet does not contain ${JSON.stringify(PROBE_LITERAL)}`,
  );
}

/** @param {string} file @param {string} text */
function assertReviewerCarriesCheck(file, text) {
  assert.ok(text.includes(PROBE_LITERAL), `${file} does not contain ${JSON.stringify(PROBE_LITERAL)}`);
  const labelLines = text.split('\n').filter((line) => line.includes(CHECK_LABEL) && !line.startsWith('|'));
  assert.ok(labelLines.length > 0, `${file} has no line outside a table carrying ${JSON.stringify(CHECK_LABEL)}`);
  assert.ok(
    section(file, text, TRIGGERS_HEADING).split('\n').includes(TRIGGER_ROW),
    `${file} ${JSON.stringify(TRIGGERS_HEADING)} does not carry the row ${JSON.stringify(TRIGGER_ROW)}`,
  );
}

/** `text` with `from` replaced by `to`, failing unless `from` occurs exactly once. */
function replaceOnce(text, from, to) {
  const count = text.split(from).length - 1;
  assert.equal(count, 1, `the drift edit expected exactly one ${JSON.stringify(from)}, found ${count}`);
  return text.replace(from, to);
}

test("the literal sits in the plan writer's Process section", () => {
  assertLiteralInSection(TASK_PLAN_WRITER, read(TASK_PLAN_WRITER), PROCESS_HEADING);
});

test("the literal sits in the probe route's The route section", () => {
  assertLiteralInSection(PROBE_ROUTE, read(PROBE_ROUTE), ROUTE_HEADING);
});

test("the literal sits on the conventions skeleton's testing-bar bullet", () => {
  assertLiteralOnTestingBarBullet(read(CONVENTIONS_SKELETON));
});

for (const reviewer of REVIEWERS) {
  test(`${reviewer} carries the literal, the check label outside its table and the triggers row`, () => {
    assertReviewerCarriesCheck(reviewer, read(reviewer));
  });
}

test('removing the literal from the skeleton bullet makes its assertion fail', () => {
  const drifted = replaceOnce(read(CONVENTIONS_SKELETON), PROBE_LITERAL, 'a probe');
  assert.throws(() => assertLiteralOnTestingBarBullet(drifted), assert.AssertionError);
});

test("removing the literal from the writer's Process section makes its assertion fail", () => {
  const drifted = replaceOnce(read(TASK_PLAN_WRITER), PROBE_LITERAL, 'a probe');
  assert.throws(() => assertLiteralInSection(TASK_PLAN_WRITER, drifted, PROCESS_HEADING), assert.AssertionError);
});

test("removing the triggers row from a reviewer's text makes its assertion fail", () => {
  const drifted = replaceOnce(read(TASK_PLAN_REVIEWER), `${TRIGGER_ROW}\n`, '');
  assert.throws(() => assertReviewerCarriesCheck(TASK_PLAN_REVIEWER, drifted), assert.AssertionError);
});
