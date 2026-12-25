import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import assert from 'node:assert/strict';

import { WORKSPACE_ROOT } from './helpers/fixture.mjs';

/**
 * The rule this suite enforces: a Phase B or Phase C2 review question's park route — the two answer
 * re-dispatch forms, the `live answer` line, the two origins, the `Review park:` line and the `<ask>`
 * binding — is spelled identically by every file that writes it and every file that reads it, and the
 * retired "retained, not acted on" route is gone. The `Park answer:` clause and the consumed marker
 * are checked in the two reviewers alone: the flow host sends the clause, and the core's section
 * names neither.
 *
 * The autonomous fork is a site for its `<ask>` row alone: on an autonomous task run, typed or
 * headless, the flow host parks and answers a review question, and its own suites
 * (`devscene-flow-host/tests/test_review_literals.py`, `test_review_park.py`) hold the origins and the
 * `Review park:` line. The semi-autonomous fork runs the core's route.
 *
 * This is a source guard, the last resort `.claude/context/conventions.md` → `## The testing bar`
 * permits: the route is orchestrator and reviewer prose, and no behavioural test starts a session
 * that reads it.
 *
 * Deliberately not covered: whether a live session follows the route. That is tried by hand on a
 * throwaway branch where a reviewer returns a question.
 *
 * Every literal is a constant here, never read from a plugin file, so an edit made to every prose copy
 * at once still fails. Each case's check is also run once on a scratch copy with one literal flipped,
 * in memory, and must reject it, so no case passes vacuously.
 *
 * Each assertion reads one section, sliced from its heading to the next heading of the same or a
 * higher level; a heading that is not found fails its case by name. `section` and `lineStarting` are
 * copied from `run-gates-park-answer.test.mjs`, which exports nothing.
 */

const read = (rel) => ({ rel, text: readFileSync(join(WORKSPACE_ROOT, rel), 'utf8') });

const FILES = {
  CORE: read('plugin/instructions/plan_orchestration_instructions_core.md'),
  BRANCH: read('plugin/agents/branch-reviewer.md'),
  SKEPTIC: read('plugin/agents/skeptic-reviewer.md'),
  TASK_FORK: read('plugin/instructions/plan_orchestration_instructions_autonomous.md'),
  SEMI_FORK: read('plugin/instructions/plan_orchestration_instructions_semi_autonomous.md'),
};

const CODE_FORM =
  'Adjust the code-review index at <code_review_path> and the per-finding files in <code_review_findings_dir> per the answers to your questions.';
const SKEPTIC_FORM =
  'Adjust the skeptic-review index at <skeptic_review_path> and the per-finding files in <skeptic_review_findings_dir> per the answers to your questions.';
const CLAUSE = ' Park answer: <question_file> + <answer_file>.';
const LIVE = 'live answer';
const MARKER = 'Park answer consumed:';
const ORIGINS = ['Phase B review questions', 'Phase C2 review questions'];
const REVIEW_PARK = 'Review park: ';
const ASK_ROW = '| `<ask>` |';
const DELETED_BULLET = '- **Review questions:';
const RETAINED = 'retained, not acted on';

const CORE_PARKS = '## Review questions — every one parks';
const CONTRACT = '## Invocation contract';
const FORK_BINDINGS = '## Mode contract — bindings';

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

function lineStarting(sec, prefix) {
  const line = sec.text.split('\n').find((l) => l.startsWith(prefix));
  assert.ok(line, `${sec.where}: no line starting "${prefix}"`);
  return line;
}

function includes(sec, literal) {
  assert.ok(sec.text.includes(literal), `${sec.where}: "${literal}" not found`);
}

/** A copy of `files` with every occurrence of one literal in one file replaced; asserts there was one. */
function flipped(files, key, from, to) {
  assert.ok(files[key].text.includes(from), `${files[key].rel}: flip source "${from}" not found`);
  return { ...files, [key]: { ...files[key], text: files[key].text.replaceAll(from, to) } };
}

function checkForms(f) {
  const core = section(f.CORE, CORE_PARKS);
  includes(core, CODE_FORM);
  includes(core, SKEPTIC_FORM);
  for (const [key, form] of [
    ['BRANCH', CODE_FORM],
    ['SKEPTIC', SKEPTIC_FORM],
  ]) {
    const contract = section(f[key], CONTRACT);
    assert.equal(lineStarting(contract, form), `${form}${CLAUSE}`, `${contract.where}: the answer form drifted`);
  }
}

function checkLiveAndMarker(f) {
  const core = section(f.CORE, CORE_PARKS);
  includes(core, LIVE);
  for (const key of ['BRANCH', 'SKEPTIC']) {
    const contract = section(f[key], CONTRACT);
    includes(contract, LIVE);
    includes(contract, `${MARKER} `);
  }
}

function checkOrigins(f) {
  const core = section(f.CORE, CORE_PARKS);
  for (const origin of ORIGINS) includes(core, origin);
}

function checkParkLineAndAsk(f) {
  includes(section(f.CORE, CORE_PARKS), REVIEW_PARK);
  lineStarting(section(f.CORE, '## Mode contract — bindings this file uses'), ASK_ROW);
  lineStarting(section(f.TASK_FORK, FORK_BINDINGS), ASK_ROW);
  lineStarting(section(f.SEMI_FORK, FORK_BINDINGS), ASK_ROW);
}

function checkRetired(f) {
  const d2 = section(f.CORE, '### D.2 Done summary');
  assert.ok(
    !d2.text.split('\n').some((l) => l.startsWith(DELETED_BULLET)),
    `${d2.where}: a line opening "${DELETED_BULLET}" is back`,
  );
  for (const heading of ['### B.1 Generate the review plan', '### C2.1 Generate the skeptic review']) {
    const sec = section(f.CORE, heading);
    assert.ok(!sec.text.includes(RETAINED), `${sec.where}: "${RETAINED}" is back`);
  }
}

const CASES = [
  {
    name: '(a) the two answer re-dispatch forms match across the core and both reviewers, and the reviewers alone carry the Park answer clause',
    check: checkForms,
    bad: (f) => flipped(f, 'SKEPTIC', `${SKEPTIC_FORM}${CLAUSE}`, `${SKEPTIC_FORM} Park answers: <question_file> + <answer_file>.`),
  },
  {
    name: '(b) the live answer line is named by the core and both reviewers, and the consumed marker by the reviewers alone',
    check: checkLiveAndMarker,
    bad: (f) => flipped(f, 'BRANCH', `${MARKER} `, 'Park answers consumed: '),
  },
  {
    name: '(c) both review-question origins are named by the core',
    check: checkOrigins,
    bad: (f) => flipped(f, 'CORE', ORIGINS[1], 'Phase C2 reviewer questions'),
  },
  {
    name: '(d) the Review park line is named by the core, and the core and both forks carry an <ask> row',
    check: checkParkLineAndAsk,
    bad: (f) => flipped(f, 'SEMI_FORK', ASK_ROW, '| `<asked>` |'),
  },
  {
    name: '(e) the retired Done-summary bullet and the "retained, not acted on" wording stay gone',
    check: checkRetired,
    bad: (f) => flipped(f, 'CORE', '### D.2 Done summary\n', `### D.2 Done summary\n${DELETED_BULLET}** retained\n`),
  },
];

for (const { name, check, bad } of CASES) {
  test(name, () => {
    check(FILES);
    const scratch = bad(FILES);
    assert.throws(() => check(scratch), assert.AssertionError, `${name}: the check accepted a flipped literal`);
  });
}
