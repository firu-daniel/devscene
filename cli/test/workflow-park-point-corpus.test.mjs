/**
 * The workflow park point's wire literals, across the plugin files and the shipped push wrapper.
 *
 * **The rule this suite exists to enforce: each literal below is spelled byte-identically in every
 * file that carries it, and each cited label sits on the citing line.**
 *
 * Registered as a tree guard by the `general` half of the unit that adds this file, which adds its
 * `treeGuards` entries to `devscene.config.json`.
 *
 * Not covered, deliberately:
 * - whether a file's prose around a literal is correct;
 * - the docs under `docs/`, which name the behaviour in adopter terms rather than these literals;
 * - `scripts/push-branch.sh`, this repository's self-adopted copy, which `init` writes from the
 *   template;
 * - a literal added to a further file.
 */

import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';

import { WORKSPACE_ROOT } from './helpers/fixture.mjs';

const SECTION_HEADING = '### Workflow change (applied by hand)';
const BLOCKER_PREFIX = 'workflow park point: ';
const IMPLEMENTER_LABEL = '**A workflow park point, in every mode.**';
const WRITER_ITEM = '**Workflow edits:**';
const REVIEWER_BULLET = '**No task commits a workflow edit.**';
const CONVENTIONS_BULLET = '**The workflow-edit rule, in the document that owns `.github/workflows/`.**';
const CONVENTIONS_CHECK = '17. **The workflow-edit rule is where it is owed.**';
const PROVENANCE_HEADER = 'NO UNATTENDED PUSH CHANGES A WORKFLOW FILE';

const PROCESS_HEADING = '## Process';
const REVISION_HEADING = '## Revision mode';

const LAYER_IMPLEMENTER = 'plugin/agents/layer-implementer.md';
const TASK_PLAN_WRITER = 'plugin/agents/task-plan-writer.md';
const TASK_PLAN_REVIEWER = 'plugin/agents/task-plan-reviewer.md';
const AUTONOMOUS_INSTRUCTIONS = 'plugin/instructions/plan_orchestration_instructions_autonomous.md';
const CONVENTIONS_WRITER = 'plugin/agents/conventions-writer.md';
const CONVENTIONS_REVIEWER = 'plugin/agents/conventions-reviewer.md';
const PUSH_TEMPLATE = 'cli/templates/scripts/push-branch.sh';

/** @param {string} relPath */
function read(relPath) {
  return readFileSync(join(WORKSPACE_ROOT, relPath), 'utf8');
}

/** @param {string[]} files @param {string} literal */
function assertInEvery(files, literal) {
  for (const file of files) {
    assert.ok(read(file).includes(literal), `${file} does not contain ${JSON.stringify(literal)}`);
  }
}

/** The `## ` section of `text` opened by `heading`, up to the next `## ` heading. */
function section(file, text, heading) {
  const lines = text.split('\n');
  const start = lines.indexOf(heading);
  assert.notEqual(start, -1, `${file} has no ${JSON.stringify(heading)} heading`);
  let end = lines.findIndex((line, i) => i > start && line.startsWith('## '));
  if (end === -1) end = lines.length;
  return lines.slice(start, end).join('\n');
}

/** The one line of `file` containing `marker`. */
function soleLine(file, marker) {
  const hits = read(file)
    .split('\n')
    .filter((line) => line.includes(marker));
  assert.equal(hits.length, 1, `${file} has ${hits.length} lines containing ${JSON.stringify(marker)}, expected 1`);
  return hits[0];
}

test('the park-point section heading is carried by every file that names it', () => {
  assertInEvery([LAYER_IMPLEMENTER, TASK_PLAN_REVIEWER, AUTONOMOUS_INSTRUCTIONS], SECTION_HEADING);
  const writer = read(TASK_PLAN_WRITER);
  for (const heading of [PROCESS_HEADING, REVISION_HEADING]) {
    assert.ok(
      section(TASK_PLAN_WRITER, writer, heading).includes(SECTION_HEADING),
      `${TASK_PLAN_WRITER} ${JSON.stringify(heading)} does not contain ${JSON.stringify(SECTION_HEADING)}`,
    );
  }
});

test('the blocker prefix is carried by the implementer and the autonomous instructions', () => {
  assertInEvery([LAYER_IMPLEMENTER, AUTONOMOUS_INSTRUCTIONS], BLOCKER_PREFIX);
});

test("the implementer paragraph's label is carried by its definition and its citers", () => {
  assertInEvery([LAYER_IMPLEMENTER, TASK_PLAN_WRITER, AUTONOMOUS_INSTRUCTIONS], IMPLEMENTER_LABEL);
});

test("the task plan reviewer's bullet cites the writer's checklist item on its own line", () => {
  assert.ok(
    soleLine(TASK_PLAN_REVIEWER, REVIEWER_BULLET).includes(WRITER_ITEM),
    `${TASK_PLAN_REVIEWER}: the ${JSON.stringify(REVIEWER_BULLET)} line does not contain ${JSON.stringify(WRITER_ITEM)}`,
  );
  assertInEvery([TASK_PLAN_WRITER], WRITER_ITEM);
});

test("the conventions reviewer's check (17) cites the conventions writer's bullet on its own line", () => {
  assert.ok(
    soleLine(CONVENTIONS_REVIEWER, CONVENTIONS_CHECK).includes(CONVENTIONS_BULLET),
    `${CONVENTIONS_REVIEWER}: the ${JSON.stringify(CONVENTIONS_CHECK)} line does not contain ${JSON.stringify(CONVENTIONS_BULLET)}`,
  );
  assertInEvery([CONVENTIONS_WRITER], CONVENTIONS_BULLET);
});

test('the provenance header literal is carried by both conventions agents and the shipped push wrapper', () => {
  assertInEvery([CONVENTIONS_WRITER, CONVENTIONS_REVIEWER, PUSH_TEMPLATE], PROVENANCE_HEADER);
});
