/**
 * The reviewers' return schemas and definitions, held to `plugin/instructions/review_files.md`.
 *
 * **The rule this suite exists to enforce: a review that ran returns the file it saved, on `PASS`
 * and on `FAIL` alike; a review that could not run returns none; a `FAIL` carries a Must Fix count
 * of `0` only where the review fails on any finding; and the plugin files that cite
 * `review_files.md` are exactly its `## Who may cite this` roster.**
 *
 * This is a source guard, the last resort `.claude/context/conventions.md` → `## The testing bar`
 * permits: the rule is prose and JSON Schema that a reviewer session reads, and no behavioural test
 * starts one.
 *
 * Registered as a tree guard by Task 33 of `fix_reviewers_always_save_review_file`, which adds this
 * file's `treeGuards` entries to `devscene.config.json`.
 *
 * Not covered, deliberately:
 * - whether a live reviewer follows its definition, which needs a model session;
 * - whether the prose around a rule is right, which is review's;
 * - a reviewer missing from `SCHEMAS`: a new one adds its own row.
 *
 * `SCHEMAS`, `NAMERS_OFF_ROSTER`, `AGENT_HEADINGS` and `STALE` are literals here, never read from a
 * plugin file. Each check is a function over text returning its problems, and runs a second time on
 * inline bad samples it must reject, so none passes vacuously.
 */

import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import test from 'node:test';

import { WORKSPACE_ROOT } from './helpers/fixture.mjs';

const RULE_FILE = 'plugin/instructions/review_files.md';
const ROSTER_HEADING = '## Who may cite this';

/** Every field a schema names a saved review file by. */
const SAVED_FILE_FIELDS = ['findings_file', 'index_path'];

/**
 * Per reviewer: the outcomes that return the saved file, the field that carries it, the `minimum`
 * of `must_fix_count` on `FAIL` — `null` where the schema must not declare that field — and, where
 * it is more than `blocker`, the outcomes that return no saved file.
 */
const VERDICT = ['PASS', 'FAIL'];
const SCHEMAS = {
  'architecture-reviewer': { saves: VERDICT, field: 'findings_file', minimum: 0 },
  'branch-reviewer': { saves: ['returned'], field: 'index_path' },
  'business-parity-reviewer': { saves: VERDICT, field: 'findings_file', minimum: 0 },
  'docs-reviewer': { saves: VERDICT, field: 'findings_file', minimum: null, savesNone: ['phase_disabled', 'blocker'] },
  'layer-reviewer': { saves: VERDICT, field: 'findings_file', minimum: 1 },
  'qa-tester': { saves: VERDICT, field: 'findings_file', minimum: 0, savesNone: ['blocked', 'blocker'] },
  'review-plan-reviewer': { saves: VERDICT, field: 'findings_file', minimum: 1 },
  'skeptic-reviewer': { saves: VERDICT, field: 'index_path', minimum: 0 },
  'task-plan-reviewer': { saves: VERDICT, field: 'findings_file', minimum: 1 },
  'ui-tests-plan-reviewer': { saves: VERDICT, field: 'findings_file', minimum: 1 },
};

/** Files that name `review_files.md` without being citers: itself, the directory's index, and two rosters listing it. */
const NAMERS_OFF_ROSTER = new Set([
  RULE_FILE,
  'plugin/instructions/README.md',
  'plugin/instructions/agent_return_contract.md',
  'plugin/instructions/plan_review_rounds.md',
]);

const AGENT_HEADINGS = ['## The saving rule', '## The verdict', '## A file with no finding'];

const STALE = [
  'when PASS.',
  'must not touch disk',
  'touches no disk',
  'agent wrote no file',
  'only when it has findings to write',
  'only when you have findings to write',
];

function walk(dir) {
  const out = [];
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) out.push(...walk(path));
    else if (entry.isFile()) out.push(path);
  }
  return out;
}

const PLUGIN_FILES = walk(join(WORKSPACE_ROOT, 'plugin'))
  .map((abs) => ({ rel: relative(WORKSPACE_ROOT, abs).split(sep).join('/'), text: readFileSync(abs, 'utf8') }))
  .sort((a, b) => a.rel.localeCompare(b.rel));

/** Problems in one reviewer's schema text, against its `SCHEMAS` row. */
function schemaProblems(text, { saves, field, minimum, savesNone = ['blocker'] }) {
  const problems = [];
  const branches = JSON.parse(text).oneOf.map((branch) => ({
    outcome: branch.properties.outcome.const,
    properties: branch.properties,
    required: branch.required ?? [],
  }));
  const expected = [...saves, ...savesNone];
  for (const outcome of expected) {
    if (!branches.some((b) => b.outcome === outcome)) problems.push(`no ${outcome} outcome`);
  }
  for (const { outcome, properties, required } of branches) {
    if (!expected.includes(outcome)) {
      problems.push(`unexpected ${outcome} outcome`);
      continue;
    }
    if (savesNone.includes(outcome)) {
      for (const name of SAVED_FILE_FIELDS) {
        if (name in properties) problems.push(`${outcome} declares ${name}`);
      }
      continue;
    }
    if (!(field in properties) || !required.includes(field)) problems.push(`${outcome} does not require ${field}`);
    if (outcome !== 'FAIL') continue;
    const count = properties.must_fix_count;
    if (minimum === null) {
      if (count !== undefined) problems.push('FAIL declares must_fix_count');
    } else if (count?.minimum !== minimum) {
      problems.push(`FAIL must_fix_count minimum is ${count?.minimum}, not ${minimum}`);
    }
  }
  return problems;
}

/** The repo-relative paths `## Who may cite this` lists. */
function roster(ruleText) {
  const lines = ruleText.split('\n');
  const start = lines.indexOf(ROSTER_HEADING);
  assert.notEqual(start, -1, `${RULE_FILE}: heading not found: ${ROSTER_HEADING}`);
  const end = lines.findIndex((line, i) => i > start && /^#{1,2} /.test(line));
  return lines
    .slice(start, end === -1 ? undefined : end)
    .map((line) => line.match(/^- `\$\{CLAUDE_PLUGIN_ROOT\}\/([^`]+)`/)?.[1])
    .filter(Boolean)
    .map((path) => `plugin/${path}`);
}

/** Problems between the files naming `review_files.md` and the roster, then in each rostered agent's citation. */
function citationProblems(files, ruleText) {
  const problems = [];
  const listed = roster(ruleText);
  const citing = files
    .filter(({ rel, text }) => !NAMERS_OFF_ROSTER.has(rel) && /(?<![\w-])review_files\.md/.test(text))
    .map(({ rel }) => rel);
  for (const rel of citing) if (!listed.includes(rel)) problems.push(`${rel}: cites it, not on the roster`);
  for (const rel of listed) if (!citing.includes(rel)) problems.push(`${rel}: on the roster, does not cite it`);

  for (const { rel, text } of files) {
    if (!rel.startsWith('plugin/agents/') || !listed.includes(rel)) continue;
    // Only the headings written straight after the path count: `## The verdict` is also a heading
    // of plan_review_rounds.md, which the same agents cite.
    const named = [...text.matchAll(/(?<![\w-])review_files\.md` → ((?:`## [^`]+`(?:, | and )?)+)/g)].flatMap((m) =>
      [...m[1].matchAll(/`(## [^`]+)`/g)].map((h) => h[1]),
    );
    if (!AGENT_HEADINGS.some((heading) => named.includes(heading))) {
      problems.push(`${rel}: names none of ${AGENT_HEADINGS.join(', ')}`);
    }
  }
  return problems;
}

/** `<file>: <literal>` for each stale literal, matched across a line wrap. */
function staleProblems(files) {
  return files.flatMap(({ rel, text }) => {
    const flat = text.replace(/\s+/g, ' ');
    return STALE.filter((literal) => flat.includes(literal)).map((literal) => `${rel}: ${literal}`);
  });
}

// ---------------------------------------------------------------------------
// The schemas
// ---------------------------------------------------------------------------

for (const [agent, row] of Object.entries(SCHEMAS)) {
  test(`${agent}: its schema states the saving and verdict rule`, () => {
    const rel = `plugin/schemas/${agent}.return.json`;
    const file = PLUGIN_FILES.find((f) => f.rel === rel);
    assert.ok(file, `${rel}: not found`);
    assert.deepEqual(schemaProblems(file.text, row), []);
  });
}

const branch = (outcome, required = [], properties = {}) => ({
  properties: { outcome: { const: outcome }, ...Object.fromEntries(required.map((name) => [name, {}])), ...properties },
  required: ['outcome', ...required],
});
const schema = (...oneOf) => JSON.stringify({ oneOf });

const GRADED = { saves: VERDICT, field: 'findings_file', minimum: 1 };
const PASS = branch('PASS', ['findings_file']);
const FAIL = branch('FAIL', ['findings_file'], { must_fix_count: { minimum: 1 } });
const BLOCKER = branch('blocker', ['blocker']);

const BAD_SCHEMAS = [
  ['a PASS with no saved file', GRADED, [branch('PASS'), FAIL, BLOCKER], 'PASS does not require findings_file'],
  [
    'a PASS whose saved file is optional',
    GRADED,
    [branch('PASS', [], { findings_file: {} }), FAIL, BLOCKER],
    'PASS does not require findings_file',
  ],
  [
    'a FAIL with no saved file',
    GRADED,
    [PASS, branch('FAIL', [], { must_fix_count: { minimum: 1 } }), BLOCKER],
    'FAIL does not require findings_file',
  ],
  [
    'a FAIL whose count has the wrong minimum',
    { ...GRADED, minimum: 0 },
    [PASS, FAIL, BLOCKER],
    'FAIL must_fix_count minimum is 1, not 0',
  ],
  [
    'a graded FAIL with no count',
    GRADED,
    [PASS, branch('FAIL', ['findings_file']), BLOCKER],
    'FAIL must_fix_count minimum is undefined, not 1',
  ],
  ['an ungraded FAIL with a count', { ...GRADED, minimum: null }, [PASS, FAIL, BLOCKER], 'FAIL declares must_fix_count'],
  [
    'a blocker naming a saved file',
    GRADED,
    [PASS, FAIL, branch('blocker', ['blocker'], { findings_file: {} })],
    'blocker declares findings_file',
  ],
  [
    'a blocked test naming a saved file',
    { ...GRADED, savesNone: ['blocked', 'blocker'] },
    [PASS, FAIL, BLOCKER, branch('blocked', [], { index_path: {} })],
    'blocked declares index_path',
  ],
  [
    'a branch review with a verdict',
    SCHEMAS['branch-reviewer'],
    [branch('returned', ['index_path']), PASS, BLOCKER],
    'unexpected PASS outcome',
  ],
  ['a missing outcome', GRADED, [PASS, BLOCKER], 'no FAIL outcome'],
];

test('the schema check accepts a good sample', () => {
  assert.deepEqual(schemaProblems(schema(PASS, FAIL, BLOCKER), GRADED), []);
});

for (const [name, row, branches, problem] of BAD_SCHEMAS) {
  test(`the schema check rejects ${name}`, () => {
    assert.deepEqual(schemaProblems(schema(...branches), row), [problem]);
  });
}

// ---------------------------------------------------------------------------
// The citations
// ---------------------------------------------------------------------------

test('the files citing review_files.md are its roster, and each rostered agent names a rule heading', () => {
  const rule = PLUGIN_FILES.find(({ rel }) => rel === RULE_FILE);
  assert.ok(rule, `${RULE_FILE}: not found`);
  assert.deepEqual(citationProblems(PLUGIN_FILES, rule.text), []);
});

const SAMPLE_AGENT = 'plugin/agents/sample-reviewer.md';
const SAMPLE_RULE = `${ROSTER_HEADING}\n\n- \`\${CLAUDE_PLUGIN_ROOT}/agents/sample-reviewer.md\`\n`;
const citing = (heading) => `\`\${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md\` → \`${heading}\``;

test('the citation check accepts a good sample', () => {
  const files = [{ rel: SAMPLE_AGENT, text: citing('## The saving rule') }];
  assert.deepEqual(citationProblems(files, SAMPLE_RULE), []);
});

test('the citation check rejects a citer off the roster', () => {
  const files = [
    { rel: SAMPLE_AGENT, text: citing('## The saving rule') },
    { rel: 'plugin/commands/sample.md', text: citing('## The verdict') },
  ];
  assert.deepEqual(citationProblems(files, SAMPLE_RULE), ['plugin/commands/sample.md: cites it, not on the roster']);
});

test('the citation check rejects a roster member that cites nothing', () => {
  const rule = `${SAMPLE_RULE}- \`\${CLAUDE_PLUGIN_ROOT}/instructions/sample.md\`\n`;
  const files = [
    { rel: SAMPLE_AGENT, text: citing('## The saving rule') },
    { rel: 'plugin/instructions/sample.md', text: 'user_review_files.md' },
  ];
  assert.deepEqual(citationProblems(files, rule), ['plugin/instructions/sample.md: on the roster, does not cite it']);
});

test("the citation check rejects an agent naming only another file's verdict heading", () => {
  const text = `${citing('## Reading a saved review')}, and \`plan_review_rounds.md\` → \`## The verdict\``;
  assert.deepEqual(citationProblems([{ rel: SAMPLE_AGENT, text }], SAMPLE_RULE), [
    `${SAMPLE_AGENT}: names none of ${AGENT_HEADINGS.join(', ')}`,
  ]);
});

// ---------------------------------------------------------------------------
// The stale text
// ---------------------------------------------------------------------------

test('no agent or instruction file says a passing review saves nothing', () => {
  const files = PLUGIN_FILES.filter(({ rel }) => /^plugin\/(agents|instructions)\//.test(rel));
  assert.notEqual(files.length, 0, 'no file read under plugin/agents/ or plugin/instructions/');
  assert.deepEqual(staleProblems(files), []);
});

for (const literal of STALE) {
  test(`the stale-text check rejects "${literal}", on one line and wrapped`, () => {
    const text = `Before ${literal} after`;
    const wrapped = `Before ${literal.replace(' ', '\n  ')} after`;
    assert.deepEqual(staleProblems([{ rel: 'a.md', text }, { rel: 'b.md', text: wrapped }]), [
      `a.md: ${literal}`,
      `b.md: ${literal}`,
    ]);
  });
}
