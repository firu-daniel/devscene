import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import assert from 'node:assert/strict';

import { WORKSPACE_ROOT } from './helpers/fixture.mjs';

/**
 * The rule this suite enforces: an answered `fixable: 0` park's route — the G.2 clause, the
 * consumed marker, the park's origin and the fork-stated lookup — is spelled identically by every
 * file that writes it and every file that reads it, and the mode-free core names no clarification
 * path; and before Phase D, no orchestrator and no reviewer but `test-fix-plan-writer` reads a
 * Phase G answer.
 *
 * This is a source guard, the last resort `.claude/context/conventions.md` → `## The testing bar`
 * permits. The route is instruction prose an orchestrator session reads, so no behavioural test
 * reaches it. Phase G's flow-graph fixture, `cli/templates/scripts/flows/task_run_gates.graph.json`,
 * held to the core by `devscene-flow-host/tests/core_agreement.py`, reaches the G.2 prompts only as
 * fenced blocks under their headings — not the clause's route, the consumed marker or the
 * fork-stated lookup, which stay this guard's. No other suite quotes G.0 or G.2. A drift between
 * producer and consumer here is silent until a parked run resumes and its answer is never read.
 *
 * The task flow's fork owes neither the origin nor the lookup: the flow host runs a typed task run's
 * gates and hands `test-fix-plan-writer` its answers, so no session looks one up from that fork. Its
 * `<park_answer_lookup>` row still holds the lookup or `none`, because the core declares the binding
 * and an unbound one halts the flow. The user-review fork owes both: its session runs Phase G.
 *
 * The initial-write prompt is read from `### G.2`, the revision prompt from `### G.2.2`.
 *
 * Deliberately not covered: whether an orchestrator session actually follows G.0's pending-answer
 * arm, and whether a live session actually refrains from reading a Phase G answer. Both need a live
 * session, which no test in this package starts.
 *
 * Each assertion reads one section, sliced from its heading to the next heading of the same or a
 * higher level, so a match elsewhere in the file cannot satisfy it; a heading that is not found
 * fails its case by name.
 */

const read = (rel) => ({ rel, text: readFileSync(join(WORKSPACE_ROOT, rel), 'utf8') });

const CORE = read('plugin/instructions/plan_orchestration_instructions_core.md');
const AGENT = read('plugin/agents/test-fix-plan-writer.md');
const TASK_FORK = read('plugin/instructions/plan_orchestration_instructions_autonomous.md');
const REVIEW_FORK = read('plugin/instructions/user_review_fixes_instructions_autonomous.md');
const PLANNING_FORK = read('plugin/instructions/task_plan_writing_instructions_autonomous.md');
const FIX_PLANNING_FORK = read('plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md');
const ARCH_REVIEWER = read('plugin/agents/architecture-reviewer.md');

const CLAUSE = 'Park answer: <question_file> + <answer_file>.';
const MARKER = 'Park answer consumed:';
const ORIGIN = 'Phase G test-fix-plan-writer';
const LOOKUP =
  "grep -rlF --include='question_*.md' '<test_fix_plan_path>' <state_dir>/clarifications/<branch>/";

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

const LOOKUP_ROW = '| `<park_answer_lookup>` | ';

/** Fails unless `fork` binds `<park_answer_lookup>` to `LOOKUP`, or to `none` where `mayBeNone`. */
function assertBindsLookup(fork, { mayBeNone }) {
  const bindings = section(fork, '## Mode contract — bindings');
  const value = lineStarting(bindings, LOOKUP_ROW).slice(LOOKUP_ROW.length);
  assert.ok(
    value.startsWith(`\`${LOOKUP}\``) || (mayBeNone && value.startsWith('`none`')),
    `${bindings.where}: <park_answer_lookup> is not "${LOOKUP}"${mayBeNone ? ' or "none"' : ''}`,
  );
}

const PLANNING_CARRIER ='## Override 2 — resumability';
const IMPLEMENTATION_CARRIER = '### `<escalate>` — the clarification reroute';

/**
 * Whether the task flow states a sentence matching `pattern` in one of its two carriers: the planning
 * file's `PLANNING_CARRIER` section, which that file may lack, or the implementation fork's
 * `IMPLEMENTATION_CARRIER` section, which must exist.
 */
function taskFlowCarries(planning, implementation, pattern) {
  const carriers = [section(implementation, IMPLEMENTATION_CARRIER)];
  if (planning.text.split('\n').includes(PLANNING_CARRIER)) carriers.push(section(planning, PLANNING_CARRIER));
  return carriers.some((sec) => pattern.test(sec.text));
}

/**
 * The task fork's no-read sentence. What stands between its opening and `reads a question and answer
 * pair` is free, so the fork may name an exception, but no sentence or line may end there.
 */
const TASK_NO_READ =
  /No step of this fork\b(?:(?![.!?][*`"')]*\s)[^\n])* reads a question and answer pair under `<state_dir>\/clarifications\/<branch>\/`, whatever origin its question names\./;

/** Fails unless the task flow states `TASK_NO_READ` in one of its two carriers. */
function assertTaskFlowForbidsReading(planning, implementation) {
  assert.ok(
    taskFlowCarries(planning, implementation, TASK_NO_READ),
    `the no-read passage is in neither ${planning.rel} → ${PLANNING_CARRIER} nor ${implementation.rel} → ${IMPLEMENTATION_CARRIER}`,
  );
}

const PHASE_G_NO_READ =
  "Before Phase D, never open, quote or summarise a Phase G pair's `answer_<n>.md`: tell the pair's origin from its `question_<n>.md` alone.";
const FIX_PLANNING_CARRIER = '## Override 2 — resumability';
const FIXES_CARRIER = '### `<escalate>` / `<ask>` — the clarification reroute';

/**
 * Fails unless the fixes fork states `PHASE_G_NO_READ`, and the fix-plan file too while it has its
 * `FIX_PLANNING_CARRIER` section, which Task 25 of `feat_terminal_review_round_planning_on_graphs`
 * removes.
 */
function assertReviewForksForbidReading(fixPlanning, fixes) {
  const sites = [section(fixes, FIXES_CARRIER)];
  if (fixPlanning.text.split('\n').includes(FIX_PLANNING_CARRIER)) {
    sites.push(section(fixPlanning, FIX_PLANNING_CARRIER));
  }
  for (const sec of sites) {
    assert.ok(sec.text.includes(PHASE_G_NO_READ), `${sec.where}: the Phase G no-read passage not found`);
  }
}

test('(a) the Park answer clause closes both prompt forms in the core G.2 and G.2.2 and the agent contract', () => {
  const g2 = section(CORE, '### G.2 Write and review the test fix plan');
  assert.ok(
    g2.text.includes(
      `Write the test fix plan. Branch: <branch>. Test log: <log>. Earlier logs: <paths or none>. Output: <test_fix_plan_path>. ${CLAUSE}`,
    ),
    `${g2.where}: the initial-write prompt does not end with "${CLAUSE}"`,
  );
  const g22 = section(CORE, '### G.2.2 Revise the test fix plan');
  assert.ok(
    g22.text.includes(
      `Revise the test fix plan at <test_fix_plan_path> per architecture findings: <findings_file>. ${CLAUSE}`,
    ),
    `${g22.where}: the revision prompt does not end with "${CLAUSE}"`,
  );

  const contract = section(AGENT, '## Invocation contract');
  for (const prefix of ['Write the test fix plan.', 'Revise the test fix plan at']) {
    assert.ok(
      lineStarting(contract, prefix).endsWith(` ${CLAUSE}`),
      `${contract.where}: the form starting "${prefix}" does not end with "${CLAUSE}"`,
    );
  }
});

test('(b) the consumed marker is written by the agent and tested by the core G.0', () => {
  const steps = section(AGENT, '## Process');
  assert.ok(steps.text.includes(MARKER), `${steps.where}: "${MARKER}" not found`);

  const g0 = section(CORE, '### G.0 Resolve the round');
  assert.ok(g0.text.includes(`grep -c '^${MARKER}'`), `${g0.where}: "grep -c '^${MARKER}'" not found`);
});

test('(c) the test-fix-plan-writer origin is named by the core G.2 and by the user-review fork', () => {
  const sites = [
    section(CORE, '### G.2 Write and review the test fix plan'),
    section(REVIEW_FORK, '### `<escalate>` / `<ask>` — the clarification reroute'),
  ];
  for (const sec of sites) {
    assert.ok(sec.text.includes(ORIGIN), `${sec.where}: "${ORIGIN}" not found`);
  }
});

test('(d) the user-review fork binds the lookup, the task fork the lookup or none, and the core names no clarification path', () => {
  assertBindsLookup(REVIEW_FORK, { mayBeNone: false });
  assertBindsLookup(TASK_FORK, { mayBeNone: true });
  assert.ok(!CORE.text.includes('clarifications/'), `${CORE.rel}: the mode-free core names "clarifications/"`);
});

test('(e) the G.5 cap paragraph still covers the answered fixable: 0 park', () => {
  const g5 = section(CORE, '### G.5 Re-run, and the round cap');
  const lead = '**An answered park never buys a fresh cap.**';
  const paragraph = g5.text.split('\n\n').find((p) => p.startsWith(lead));
  assert.ok(paragraph, `${g5.where}: no paragraph opening "${lead}"`);
  assert.ok(paragraph.includes('fixable: 0'), `${g5.where}: the "${lead}" paragraph does not mention "fixable: 0"`);
  assert.ok(paragraph.includes('G.2'), `${g5.where}: the "${lead}" paragraph does not mention "G.2"`);
});

test('(f) the core forbids reading a Phase G answer and quoting one into a question file', () => {
  const g2 = section(CORE, '### G.2 Write and review the test fix plan');
  const byPath =
    "A later park's question file names an earlier park by its question and answer paths alone, never by quoting or summarising either file.";
  assert.ok(g2.text.includes(byPath), `${g2.where}: "${byPath}" not found`);

  const mustNot = section(CORE, '## What you must NOT do');
  assert.equal(
    lineStarting(mustNot, '- Do NOT open a park'),
    "- Do NOT open a park's question or answer file before Phase D, and never compose a dispatch or a question file from its content. Its paths travel only in G.2's `Park answer:` clause.",
    `${mustNot.where}: the "- Do NOT open a park" bullet drifted`,
  );
});

test('(g) the task flow and both user-review forks forbid opening a Phase G answer', () => {
  assertTaskFlowForbidsReading(PLANNING_FORK, TASK_FORK);
  assertReviewForksForbidReading(FIX_PLANNING_FORK, REVIEW_FORK);
});

test('(h) the Phase G architecture reviewer grades the quoted sentence and never opens the answer', () => {
  const steps = section(ARCH_REVIEWER, '## Process');
  const noOpen =
    "Never open an answer file that the index's `Park answer consumed:` line or a finding's `**Authorised by:**` line names: grade the quoted sentence, because `test-fix-plan-writer` is the answer's only reader.";
  assert.ok(steps.text.includes(noOpen), `${steps.where}: "${noOpen}" not found`);
});

const forkSample = (row) => ({ rel: 'fork.md', text: `# Fork\n\n## Mode contract — bindings\n\n${row}\n\n## Next\n` });

for (const [what, row, asReviewFork, asTaskFork] of [
  ['the lookup', `${LOOKUP_ROW}\`${LOOKUP}\` — it searches. |`, true, true],
  ['none', `${LOOKUP_ROW}\`none\` — no phase reads it. |`, false, true],
  ['another command', `${LOOKUP_ROW}\`grep -rl x y/\` |`, false, false],
  ['no lookup row', '| `<escalate>` | Stop. |', false, false],
]) {
  for (const [fork, mayBeNone, passes] of [
    ['user-review', false, asReviewFork],
    ['task', true, asTaskFork],
  ]) {
    test(`a ${fork} fork with ${what} is ${passes ? 'accepted' : 'refused'}`, () => {
      const check = () => assertBindsLookup(forkSample(row), { mayBeNone });
      if (passes) assert.doesNotThrow(check);
      else assert.throws(check, { name: 'AssertionError', message: /park_answer_lookup/ });
    });
  }
}

const SENTENCE = 'Never open the answer.';
const SENTENCE_PATTERN = /Never open the answer\./;
const WITH_HEADING = '## Override 2 — resumability\n\n';
const WITHOUT_HEADING = "## The session's part\n\n";
const planningSample = (body) => ({ rel: 'planning.md', text: `# Planning\n\n${body}\n` });
const implementationSample = (body) => ({
  rel: 'implementation.md',
  text: `# Implementation\n\n### \`<escalate>\` — the clarification reroute\n\n${body}\n\n## Next\n`,
});

for (const [where, planning, implementation, expected] of [
  ['the planning section alone', `${WITH_HEADING}${SENTENCE}`, 'Other.', true],
  ['the implementation section alone', `${WITH_HEADING}Other.`, SENTENCE, true],
  ['the implementation section, with no planning heading', `${WITHOUT_HEADING}Other.`, SENTENCE, true],
  ['neither section', `${WITH_HEADING}Other.`, 'Other.', false],
  ['no section, with no planning heading', `${WITHOUT_HEADING}Other.`, 'Other.', false],
  ['the planning file outside its section', `${WITH_HEADING}Other.\n\n## Override 3\n\n${SENTENCE}`, 'Other.', false],
]) {
  test(`taskFlowCarries is ${expected} for a sentence in ${where}`, () => {
    assert.equal(
      taskFlowCarries(planningSample(planning), implementationSample(implementation), SENTENCE_PATTERN),
      expected,
    );
  });
}

const fixesSample = (heading, body) => ({ rel: 'fixes.md', text: `# Fixes\n\n${heading}\n\n${body}\n\n## Next\n` });

for (const [what, planning, fixes, refusal] of [
  ['the sentence in both files', `${WITH_HEADING}${PHASE_G_NO_READ}`, fixesSample(FIXES_CARRIER, PHASE_G_NO_READ), null],
  ['a fix-plan file without the heading', `${WITHOUT_HEADING}Other.`, fixesSample(FIXES_CARRIER, PHASE_G_NO_READ), null],
  [
    'a fix-plan file with the heading and no sentence',
    `${WITH_HEADING}Other.`,
    fixesSample(FIXES_CARRIER, PHASE_G_NO_READ),
    /planning\.md → .*no-read passage not found/,
  ],
  [
    'a fixes fork with its heading and no sentence',
    `${WITHOUT_HEADING}Other.`,
    fixesSample(FIXES_CARRIER, 'Other.'),
    /fixes\.md → .*no-read passage not found/,
  ],
  [
    'a fixes fork without its heading',
    `${WITHOUT_HEADING}Other.`,
    fixesSample('### Other', PHASE_G_NO_READ),
    /fixes\.md: heading not found/,
  ],
]) {
  test(`the user-review forks with ${what} are ${refusal ? 'refused' : 'accepted'}`, () => {
    const check = () => assertReviewForksForbidReading(planningSample(planning), fixes);
    if (refusal) assert.throws(check, { name: 'AssertionError', message: refusal });
    else assert.doesNotThrow(check);
  });
}

const PAIR = 'reads a question and answer pair under `<state_dir>/clarifications/<branch>/`';
const ENDING = 'whatever origin its question names.';

for (const [what, sentence, passes] of [
  ['no exception', `No step of this fork ${PAIR}, ${ENDING}`, true],
  ['an exception', `No step of this fork but \`## Override J\`'s digest ${PAIR}, ${ENDING}`, true],
  ['no opening', `The session ${PAIR}, ${ENDING}`, false],
  ['its opening in an earlier sentence', `No step of this fork stops. The session ${PAIR}, ${ENDING}`, false],
  [
    'another directory',
    `No step of this fork reads a question and answer pair under \`<state_dir>/task_plans/<branch>/\`, ${ENDING}`,
    false,
  ],
  ['its ending cut', `No step of this fork ${PAIR}.`, false],
]) {
  test(`a task fork whose no-read sentence has ${what} is ${passes ? 'accepted' : 'refused'}`, () => {
    const check = () =>
      assertTaskFlowForbidsReading(planningSample(`${WITH_HEADING}Other.`), implementationSample(sentence));
    if (passes) assert.doesNotThrow(check);
    else assert.throws(check, { name: 'AssertionError', message: /neither planning\.md → .* nor implementation\.md → / });
  });
}
