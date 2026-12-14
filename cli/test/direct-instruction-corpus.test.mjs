/**
 * The wording and grade of the rule on what an agent, command or instruction file may carry.
 *
 * **The rule this suite exists to enforce: every definition that states the rule names the same
 * covered files and the same content that may stay, and every reviewer that grades a breach grades
 * it alike.**
 *
 * Registered as a tree guard in `devscene.config.json` → `treeGuards`.
 *
 * Reads tracked files as read-only input; the drift cases edit the text in memory only.
 *
 * Not covered, deliberately: whether the other text in a plugin file meets the rule, which only a
 * reviewer can judge.
 */

import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';

import { WORKSPACE_ROOT } from './helpers/fixture.mjs';

const COVERED_FILES = 'agent, command or instruction file';
const MAY_STAY = 'what its reader must do, the facts it needs to do that, and every edge case';
const PARAGRAPH_START = '**Prose volume — the receiving side.**';
const GRADED_ADDITION = `${MAY_STAY} is a **Must Fix**`;
const TRIGGERS_HEADING = '### Must Fix triggers';

const PLAN_REVIEWER = 'plugin/agents/task-plan-reviewer.md';
const IMPLEMENTER = 'plugin/agents/layer-implementer.md';
const PARAGRAPH_FILES = [
  'plugin/agents/branch-reviewer.md',
  'plugin/agents/layer-reviewer.md',
  'plugin/agents/skeptic-reviewer.md',
];
const WORDING_FILES = [
  'plugin/agents/task-plan-writer.md',
  PLAN_REVIEWER,
  IMPLEMENTER,
  ...PARAGRAPH_FILES,
  'plugin/instructions/finding_grades.md',
];

const PROSE_VOLUME_ROW =
  '| Each **Prose volume** addition to an agent, command or instruction file | Broken contract |';
const PLAN_ROW = '| **No text without a reader** | Wrong build |';
const TRIGGER_ROWS = [...PARAGRAPH_FILES.map((rel) => [rel, PROSE_VOLUME_ROW]), [PLAN_REVIEWER, PLAN_ROW]];

const read = (rel) => readFileSync(join(WORKSPACE_ROOT, rel), 'utf8');

function checkWording(rel, text) {
  const lines = text.split('\n').filter((line) => line.includes(MAY_STAY));
  assert.equal(lines.length, 1, `${rel}: expected exactly one line holding "${MAY_STAY}", found ${lines.length}`);
  assert.ok(lines[0].includes(COVERED_FILES), `${rel}: the line holding "${MAY_STAY}" lacks "${COVERED_FILES}"`);
}

/** The shared paragraph of one file, which must occur once and grade the addition. */
function gradedParagraph(rel, text) {
  const lines = text.split('\n').filter((line) => line.startsWith(PARAGRAPH_START));
  assert.equal(lines.length, 1, `${rel}: expected exactly one line opening "${PARAGRAPH_START}", found ${lines.length}`);
  assert.ok(lines[0].includes(GRADED_ADDITION), `${rel}: the shared paragraph lacks "${GRADED_ADDITION}"`);
  return lines[0];
}

/** `entries` is `[rel, text]` per file; every paragraph is held against the first file's. */
function checkParagraphs(entries) {
  const [[firstRel, firstText], ...rest] = entries;
  const first = gradedParagraph(firstRel, firstText);
  for (const [rel, text] of rest) {
    assert.equal(gradedParagraph(rel, text), first, `${rel}: shared paragraph differs from ${firstRel}'s`);
  }
}

function checkTriggerRow(rel, text, row) {
  let inSection = false;
  let found = 0;
  for (const line of text.split('\n')) {
    if (/^#{1,6} /.test(line)) inSection = line === TRIGGERS_HEADING;
    else if (inSection && line === row) found += 1;
  }
  assert.equal(found, 1, `${rel}: expected one row "${row}" under "${TRIGGERS_HEADING}", found ${found}`);
}

for (const rel of WORDING_FILES) {
  test(`${rel} states the covered files and what may stay on one line`, () => {
    checkWording(rel, read(rel));
  });
}

test('the three reviewers carry the shared paragraph byte-identical, graded Must Fix', () => {
  checkParagraphs(PARAGRAPH_FILES.map((rel) => [rel, read(rel)]));
});

for (const [rel, row] of TRIGGER_ROWS) {
  test(`${rel} lists its row under ${TRIGGERS_HEADING}`, () => {
    checkTriggerRow(rel, read(rel), row);
  });
}

/** Replaces the one occurrence of `from`, so an edit that no longer applies fails rather than passes. */
function replaceOnce(text, from, to) {
  assert.equal(text.split(from).length, 2, `expected exactly one occurrence of: ${from}`);
  return text.replace(from, () => to);
}

const [FIRST_REVIEWER, SECOND_REVIEWER] = PARAGRAPH_FILES;

const checkParagraphsWith = (rel, text) =>
  checkParagraphs(PARAGRAPH_FILES.map((file) => [file, file === rel ? text : read(file)]));

const DRIFT_CASES = [
  {
    title: 'reworded text on what may stay',
    rel: IMPLEMENTER,
    edit: (text) => replaceOnce(text, MAY_STAY, 'what its reader must do'),
    check: checkWording,
    message: `${IMPLEMENTER}: expected exactly one line holding "${MAY_STAY}", found 0`,
  },
  {
    title: 'a second line on what may stay',
    rel: IMPLEMENTER,
    edit: (text) => replaceOnce(text, MAY_STAY, `${MAY_STAY}\n${MAY_STAY}`),
    check: checkWording,
    message: `${IMPLEMENTER}: expected exactly one line holding "${MAY_STAY}", found 2`,
  },
  {
    title: 'renamed covered files',
    rel: IMPLEMENTER,
    edit: (text) => replaceOnce(text, `${COVERED_FILES} carries only ${MAY_STAY}`, `agent file carries only ${MAY_STAY}`),
    check: checkWording,
    message: `${IMPLEMENTER}: the line holding "${MAY_STAY}" lacks "${COVERED_FILES}"`,
  },
  {
    title: 'a missing shared paragraph',
    rel: SECOND_REVIEWER,
    edit: (text) => replaceOnce(text, PARAGRAPH_START, '**Prose volume.**'),
    check: checkParagraphsWith,
    message: `${SECOND_REVIEWER}: expected exactly one line opening "${PARAGRAPH_START}", found 0`,
  },
  {
    title: 'a lowered grade in the shared paragraph',
    rel: SECOND_REVIEWER,
    edit: (text) => replaceOnce(text, GRADED_ADDITION, `${MAY_STAY} is a **Should Fix**`),
    check: checkParagraphsWith,
    message: `${SECOND_REVIEWER}: the shared paragraph lacks "${GRADED_ADDITION}"`,
  },
  {
    title: 'a shared paragraph edited in one file',
    rel: SECOND_REVIEWER,
    edit: (text) => replaceOnce(text, PARAGRAPH_START, `${PARAGRAPH_START} Edited.`),
    check: checkParagraphsWith,
    message: `${SECOND_REVIEWER}: shared paragraph differs from ${FIRST_REVIEWER}'s`,
  },
  ...[
    [FIRST_REVIEWER, PROSE_VOLUME_ROW],
    [PLAN_REVIEWER, PLAN_ROW],
  ].map(([rel, row]) => ({
    title: 'a triggers row moved out of its section',
    rel,
    edit: (text) => `${replaceOnce(text, `${row}\n`, '')}\n## Elsewhere\n\n${row}\n`,
    check: (file, text) => checkTriggerRow(file, text, row),
    message: `${rel}: expected one row "${row}" under "${TRIGGERS_HEADING}", found 0`,
  })),
];

for (const { title, rel, edit, check, message } of DRIFT_CASES) {
  test(`drift is caught: ${title} in ${rel}`, () => {
    // Edited outside `throws`, so an edit that no longer applies is never read as the caught drift.
    const edited = edit(read(rel));
    assert.throws(
      () => check(rel, edited),
      (error) => {
        // Some Node versions append the compared values to a custom message.
        assert.ok(error.message.startsWith(message), `expected "${message}", got "${error.message}"`);
        return true;
      },
    );
  });
}
