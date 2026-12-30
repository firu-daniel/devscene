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
 * - the Python copies of the section heading, the blocker prefix and the manual step's opening, held
 *   by `devscene-flow-host/tests/test_workflow_change.py` and
 *   `devscene-run-report/tests/test_task_run_review.py`;
 * - a literal added to a further file.
 */

import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';

import { WORKSPACE_ROOT } from './helpers/fixture.mjs';

const SECTION_HEADING = '### Workflow change (applied by hand)';
const BLOCKER_PREFIX = 'workflow park point: ';
const MANUAL_STEP_OPENING = 'Workflow change (Task <K>): ';
const MANUAL_SETUP_LABEL = 'Manual setup required:';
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
const AUTONOMOUS_INSTRUCTIONS = 'plugin/instructions/task_plan_writing_instructions_autonomous.md';
const USER_REVIEW_INSTRUCTIONS = 'plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md';
const BRANCH_ANSWER = 'plugin/commands/branch-answer.md';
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
  assertInEvery(
    [LAYER_IMPLEMENTER, TASK_PLAN_REVIEWER, AUTONOMOUS_INSTRUCTIONS, USER_REVIEW_INSTRUCTIONS],
    SECTION_HEADING,
  );
  const writer = read(TASK_PLAN_WRITER);
  for (const heading of [PROCESS_HEADING, REVISION_HEADING]) {
    assert.ok(
      section(TASK_PLAN_WRITER, writer, heading).includes(SECTION_HEADING),
      `${TASK_PLAN_WRITER} ${JSON.stringify(heading)} does not contain ${JSON.stringify(SECTION_HEADING)}`,
    );
  }
});

test('the blocker prefix is carried by the implementer and every file that tells the user how to answer it', () => {
  assertInEvery(
    [LAYER_IMPLEMENTER, AUTONOMOUS_INSTRUCTIONS, USER_REVIEW_INSTRUCTIONS, BRANCH_ANSWER],
    BLOCKER_PREFIX,
  );
});

test("the manual step's opening is the writer's, and the reviewer grades it in the manual-setup list", () => {
  assert.ok(
    section(TASK_PLAN_WRITER, read(TASK_PLAN_WRITER), PROCESS_HEADING).includes(MANUAL_STEP_OPENING),
    `${TASK_PLAN_WRITER} ${JSON.stringify(PROCESS_HEADING)} does not contain ${JSON.stringify(MANUAL_STEP_OPENING)}`,
  );
  const bullet = soleLine(TASK_PLAN_REVIEWER, REVIEWER_BULLET);
  for (const literal of [MANUAL_SETUP_LABEL, MANUAL_STEP_OPENING]) {
    assert.ok(
      bullet.includes(literal),
      `${TASK_PLAN_REVIEWER}: the ${JSON.stringify(REVIEWER_BULLET)} line does not contain ${JSON.stringify(literal)}`,
    );
  }
});

test("the implementer paragraph's label is carried by its definition and its citer", () => {
  assertInEvery([LAYER_IMPLEMENTER, TASK_PLAN_WRITER], IMPLEMENTER_LABEL);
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
