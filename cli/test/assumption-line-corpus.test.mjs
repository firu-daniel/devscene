/**
 * The `**Assumption:** ` line `layer-implementer` writes and its three reviewers read.
 *
 * **The rule this suite exists to enforce: the `**Assumption:** ` literal `layer-implementer`
 * records under **Ask or assume.** is the one both branch reviewers grep for and `layer-reviewer`
 * judges in its `## Process` section, and `branch-reviewer` and `skeptic-reviewer` carry their read
 * sentence byte-identical.**
 *
 * Reads five tracked files as read-only input; it writes nothing and plants nothing.
 *
 * Not covered, deliberately: whether a reviewer acts on the lines it reads — that is behaviour no
 * static check reaches.
 */

import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';

import { WORKSPACE_ROOT } from './helpers/fixture.mjs';

const LITERAL = '**Assumption:** ';
const LABEL = '**Ask or assume.**';
const READ_SENTENCE_START = `Then grep \`<state_dir>/task_plans/<branch>/\` for every line opening \`${LITERAL}\``;

const WRITER = 'plugin/agents/layer-implementer.md';
const POLICY = 'plugin/instructions/task_plan_writing_instructions_autonomous.md';
const REVIEWERS = ['plugin/agents/branch-reviewer.md', 'plugin/agents/skeptic-reviewer.md'];
const LAYER_REVIEWER = 'plugin/agents/layer-reviewer.md';
const LAYER_REVIEWER_SECTION = '## Process';

const read = (rel) => readFileSync(join(WORKSPACE_ROOT, rel), 'utf8');

/** The section's text, from its one heading line to the next `## ` line or the end of the file. */
function section(rel, heading) {
  const lines = read(rel).split('\n');
  const found = lines.filter((line) => line === heading).length;
  assert.equal(found, 1, `${rel}: expected exactly one "${heading}" heading, found ${found}`);
  const start = lines.indexOf(heading);
  const end = lines.findIndex((line, index) => index > start && line.startsWith('## '));
  return lines.slice(start, end === -1 ? undefined : end).join('\n');
}

/** The read sentence, from its opening words to the end of its line; one line must carry it. */
function readSentence(rel) {
  const lines = read(rel)
    .split('\n')
    .filter((line) => line.includes(READ_SENTENCE_START));
  assert.equal(
    lines.length,
    1,
    `${rel}: expected exactly one line holding "${READ_SENTENCE_START}", found ${lines.length}`,
  );
  return lines[0].slice(lines[0].indexOf(READ_SENTENCE_START));
}

test(`${WRITER} carries the ${LABEL} paragraph label`, () => {
  assert.ok(read(WRITER).includes(LABEL), `${WRITER}: missing "${LABEL}"`);
});

test(`${WRITER} records the ${LITERAL.trim()} literal`, () => {
  assert.ok(read(WRITER).includes(LITERAL), `${WRITER}: missing "${LITERAL}"`);
});

test(`${POLICY} names the ${LITERAL.trim()} literal`, () => {
  assert.ok(read(POLICY).includes(LITERAL), `${POLICY}: missing "${LITERAL}"`);
});

for (const reviewer of REVIEWERS) {
  test(`${reviewer} holds the read sentence on exactly one line`, () => {
    readSentence(reviewer);
  });
}

test('both branch reviewers carry the read sentence byte-identical', () => {
  const [first, second] = REVIEWERS.map(readSentence);
  assert.equal(
    second,
    first,
    `${REVIEWERS[1]}: read sentence differs from ${REVIEWERS[0]}'s`,
  );
});

test(`${LAYER_REVIEWER} holds the ${LITERAL.trim()} literal in its ${LAYER_REVIEWER_SECTION} section`, () => {
  assert.ok(
    section(LAYER_REVIEWER, LAYER_REVIEWER_SECTION).includes(LITERAL),
    `${LAYER_REVIEWER}: "${LAYER_REVIEWER_SECTION}" is missing "${LITERAL}"`,
  );
});
