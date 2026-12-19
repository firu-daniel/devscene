/**
 * The every-line-carries-a-rule entry, its non-rule-prose definition and the grades that enforce it.
 *
 * **The rule this suite exists to enforce: every agent and command that writes or reviews a
 * conventions document carries `layer-implementer`'s `## Minimal prose — every line carries a rule`
 * section byte-identical; the non-rule-prose definition, the point-of-use sentence and the exemption
 * literal are each one literal in that section, in `finding_grades.md` → `## Calibration` and in the
 * shared conventions skeleton; and every grade line, check line and rule block stays in its section.**
 *
 * Registered as a tree guard in `devscene.config.json` → `treeGuards`, one entry per covered glob.
 *
 * Reads tracked files as read-only input; the drift cases edit the text in memory only.
 *
 * Not covered, deliberately: whether any document's prose meets the rule, which only a reviewer can
 * judge.
 */

import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';

import { WORKSPACE_ROOT } from './helpers/fixture.mjs';

const ENTRY_HEADING = '## Minimal prose — every line carries a rule';
const DEFINITION =
  'a sentence that is not itself a rule: the argument for a rule, narrative, a description of the current code, several citations for one fact, or a rule restated from the document that owns it';
const POINT_OF_USE =
  'A conventions document may carry the one sentence a reader needs to apply the rule correctly at the point of use.';
const EXEMPTION =
  "The document contract's required parts are never non-rule prose: the `> **Read this when:**` banner, the example, each rule's provenance, the document-level provenance line with any closing clause naming a hand edit, the `## Not determined` entries, and the rule block kept from the shipped skeleton.";
const TEST_LABEL = '**The test — delete the line: who now reaches the wrong answer?**';
const HAND_EDIT = 'one a person or an agent makes by hand';
const TRIGGERS_HEADING = '### Must Fix triggers';

const IMPLEMENTER = 'plugin/agents/layer-implementer.md';
const WRITER = 'plugin/agents/conventions-writer.md';
const CONVENTIONS_REVIEWER = 'plugin/agents/conventions-reviewer.md';
const ANALYZE = 'plugin/commands/analyze.md';
const ENTRY_FILES = [IMPLEMENTER, WRITER, CONVENTIONS_REVIEWER, ANALYZE];
const GRADES = 'plugin/instructions/finding_grades.md';
const SKELETON = 'cli/templates/claude/context/conventions.md';
const PROSE_VOLUME_FILES = [
  'plugin/agents/layer-reviewer.md',
  'plugin/agents/branch-reviewer.md',
  'plugin/agents/skeptic-reviewer.md',
];

const ADDS_ROW = `| A change adds non-rule prose to a conventions document — ${DEFINITION}. ${POINT_OF_USE} ${EXEMPTION} | Must Fix, **Broken contract**: "If <reader> loads <document>, then it reads <quoted sentence>, which states no rule it applies." |`;
const ASKS_ROW =
  '| A task or finding asks for such prose. | Must Fix, **Wrong build**: "If the implementer follows <task or finding>, then <document> gains <quoted sentence>, which states no rule its reader applies." |';
const NEVER_LINE =
  'Non-rule prose a change adds to a conventions document is never on this list, whether the sentence is true or false: `## Calibration` grades it.';
const TRIGGERS_ROW =
  '| Each **Prose volume** non-rule sentence added to a conventions document | Broken contract |';
/** `[rel, heading, line]`: `line` must be a whole line under `heading`. */
const GRADE_LINES = [
  [GRADES, '## Calibration', ADDS_ROW],
  [GRADES, '## Calibration', ASKS_ROW],
  [GRADES, '## Never a Must Fix on its own', NEVER_LINE],
  ...PROSE_VOLUME_FILES.map((rel) => [rel, TRIGGERS_HEADING, TRIGGERS_ROW]),
];

const PROSE_VOLUME_OPENING = '**Prose volume — the receiving side.**';
const CHECK_18_OPENING = '18. **Every line carries a rule.**';
const C7_OPENING = 'C7. **Non-rule prose across the set**';
/** `[rel, opening, contained]`: exactly one line opens with `opening`, holding every `contained`. */
const OPENING_LINES = [
  ...PROSE_VOLUME_FILES.map((rel) => [
    rel,
    PROSE_VOLUME_OPENING,
    ['Non-rule prose the change adds to a conventions document', 'which also names the text that is never such prose'],
  ]),
  [CONVENTIONS_REVIEWER, CHECK_18_OPENING, [`\`${ENTRY_HEADING}\``]],
  [CONVENTIONS_REVIEWER, C7_OPENING, ['check (18)']],
];

const WHAT_BELONGS = '**What belongs here**';
const RULE_BLOCK_HEADING = '**One harness rule, kept whatever else this document says**';
const EXAMPLE_OPENING = '**One generic example';
const SKELETON_LITERALS = [DEFINITION, POINT_OF_USE, EXEMPTION, HAND_EDIT];

const read = (rel) => readFileSync(join(WORKSPACE_ROOT, rel), 'utf8');

/** The heading line and every line after it up to the next `## ` line or the end of the file. */
function entrySection(rel, text) {
  const lines = text.split('\n');
  const starts = lines.filter((line) => line === ENTRY_HEADING).length;
  assert.equal(starts, 1, `${rel}: expected exactly one line "${ENTRY_HEADING}", found ${starts}`);
  const start = lines.indexOf(ENTRY_HEADING);
  const next = lines.findIndex((line, i) => i > start && line.startsWith('## '));
  return lines.slice(start, next === -1 ? lines.length : next).join('\n');
}

function checkSource(rel, text) {
  const section = entrySection(rel, text);
  for (const literal of [DEFINITION, POINT_OF_USE, EXEMPTION]) {
    assert.ok(section.includes(literal), `${rel}: the entry section lacks "${literal}"`);
  }
  assert.ok(
    section.split('\n').some((line) => line.startsWith(TEST_LABEL)),
    `${rel}: no paragraph of the entry section opens with "${TEST_LABEL}"`,
  );
}

/** `entries` is `[rel, text]` per file; every section is held against the first file's. */
function checkSections(entries) {
  const [[firstRel, firstText], ...rest] = entries;
  const first = entrySection(firstRel, firstText);
  for (const [rel, text] of rest) {
    assert.ok(entrySection(rel, text) === first, `${rel}: entry section differs from ${firstRel}'s`);
  }
}

function checkGradeLine(rel, text, heading, expected) {
  let inSection = false;
  let found = 0;
  for (const line of text.split('\n')) {
    if (/^#{1,6} /.test(line)) inSection = line === heading;
    else if (inSection && line === expected) found += 1;
  }
  assert.equal(found, 1, `${rel}: expected one line "${expected}" under "${heading}", found ${found}`);
}

function checkOpeningLine(rel, text, opening, contained) {
  const lines = text.split('\n').filter((line) => line.startsWith(opening));
  assert.equal(lines.length, 1, `${rel}: expected exactly one line opening "${opening}", found ${lines.length}`);
  for (const part of contained) {
    assert.ok(lines[0].includes(part), `${rel}: the line opening "${opening}" lacks "${part}"`);
  }
}

function checkSkeleton(rel, text) {
  for (const literal of SKELETON_LITERALS) {
    const found = text.split(literal).length - 1;
    assert.equal(found, 1, `${rel}: expected exactly one occurrence of "${literal}", found ${found}`);
  }
  const lines = text.split('\n');
  const what = lines.indexOf(WHAT_BELONGS);
  const block = lines.indexOf(RULE_BLOCK_HEADING);
  const example = lines.findIndex((line) => line.startsWith(EXAMPLE_OPENING));
  assert.ok(
    what !== -1 && what < block && block < example,
    `${rel}: "${RULE_BLOCK_HEADING}" does not sit after "${WHAT_BELONGS}" and before "${EXAMPLE_OPENING}"`,
  );
}

test(`${IMPLEMENTER} carries the entry with the definition, the exemption and the test label`, () => {
  checkSource(IMPLEMENTER, read(IMPLEMENTER));
});

test('every file carrying the entry carries it byte-identical to the implementer', () => {
  checkSections(ENTRY_FILES.map((rel) => [rel, read(rel)]));
});

for (const [rel, heading, line] of GRADE_LINES) {
  test(`${rel} states its grade under ${heading}: ${line.slice(0, 60)}`, () => {
    checkGradeLine(rel, read(rel), heading, line);
  });
}

for (const [rel, opening, contained] of OPENING_LINES) {
  test(`${rel} carries the line opening ${opening}`, () => {
    checkOpeningLine(rel, read(rel), opening, contained);
  });
}

test(`${SKELETON} carries the rule block once, between what belongs and the example`, () => {
  checkSkeleton(SKELETON, read(SKELETON));
});

/** Replaces the one occurrence of `from`, so an edit that no longer applies fails rather than passes. */
function replaceOnce(text, from, to) {
  assert.equal(text.split(from).length, 2, `expected exactly one occurrence of: ${from}`);
  return text.replace(from, () => to);
}

const checkSectionsWith = (rel, text) =>
  checkSections(ENTRY_FILES.map((file) => [file, file === rel ? text : read(file)]));

function moveRuleBlockBelowExample(text) {
  const bullet = text.split('\n').find((line) => line.startsWith('- **Every line carries a rule.**'));
  assert.ok(bullet, `${SKELETON}: the rule block's bullet is missing`);
  const block = `${RULE_BLOCK_HEADING}\n\n${bullet}\n\n`;
  const example = text.split('\n').find((line) => line.startsWith(EXAMPLE_OPENING));
  return replaceOnce(replaceOnce(text, block, ''), `${example}\n`, `${example}\n\n${block}`);
}

const ADDS_ROW_DRIFT = [
  ['a reworded definition', DEFINITION, DEFINITION.replace('narrative', 'history')],
  ['a lowered grade', 'Must Fix', 'Should Fix'],
  ['a removed exemption', ` ${EXEMPTION}`, ''],
].map(([title, from, to]) => ({
  title: `${title} in the conventions-document row`,
  rel: GRADES,
  edit: (text) => replaceOnce(text, ADDS_ROW, replaceOnce(ADDS_ROW, from, to)),
  check: (file, text) => checkGradeLine(file, text, '## Calibration', ADDS_ROW),
  message: `${GRADES}: expected one line "${ADDS_ROW}" under "## Calibration", found 0`,
}));

const DRIFT_CASES = [
  {
    title: 'one word changed in the copied entry',
    rel: WRITER,
    edit: (text) => {
      const section = entrySection(WRITER, text);
      return replaceOnce(text, section, replaceOnce(section, 'compressing one is a defect', 'compressing one is a fault'));
    },
    check: checkSectionsWith,
    message: `${WRITER}: entry section differs from ${IMPLEMENTER}'s`,
  },
  {
    title: 'the entry heading removed',
    rel: ANALYZE,
    edit: (text) => replaceOnce(text, `${ENTRY_HEADING}\n`, '## Minimal prose\n'),
    check: checkSectionsWith,
    message: `${ANALYZE}: expected exactly one line "${ENTRY_HEADING}", found 0`,
  },
  ...ADDS_ROW_DRIFT,
  {
    title: 'the rule block moved below the example',
    rel: SKELETON,
    edit: moveRuleBlockBelowExample,
    check: checkSkeleton,
    message: `${SKELETON}: "${RULE_BLOCK_HEADING}" does not sit after "${WHAT_BELONGS}" and before "${EXAMPLE_OPENING}"`,
  },
  {
    title: 'the C7 line dropped',
    rel: CONVENTIONS_REVIEWER,
    edit: (text) => {
      const line = text.split('\n').find((l) => l.startsWith(C7_OPENING));
      assert.ok(line, `${CONVENTIONS_REVIEWER}: the line opening "${C7_OPENING}" is missing`);
      return replaceOnce(text, `${line}\n`, '');
    },
    check: (file, text) => checkOpeningLine(file, text, C7_OPENING, ['check (18)']),
    message: `${CONVENTIONS_REVIEWER}: expected exactly one line opening "${C7_OPENING}", found 0`,
  },
  {
    title: 'a reworded exemption in the rule block',
    rel: SKELETON,
    edit: (text) => replaceOnce(text, EXEMPTION, EXEMPTION.replace('the example, ', '')),
    check: checkSkeleton,
    message: `${SKELETON}: expected exactly one occurrence of "${EXEMPTION}", found 0`,
  },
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
