/**
 * The flow-progress ledger's phases, the headings of a round's and a docs catalog run's run summary
 * sections and the progress-comment switch — `hr_ledger_phases`, `hr_round_summary_heading`,
 * `HR_DOCS_SUMMARY_HEADING`, `hr_summary_holds_docs_only` and `hr_progress_comments` in the
 * generated run library.
 *
 * **The rule these tests exist to enforce: a phase is done only when every entry of its set is
 * `[x]` or `[-]`, and only a task or user-review ledger has phases.** Beside it,
 * `execution.progressComments` reads as on when `true` or absent, off when `false`, and
 * unresolvable when it is not a boolean. And for `hr_run_ledger_state`: **a run is finished only
 * when its own ledger says so, and an absent ledger is reported as absent, never as finished or
 * unfinished.** And for `hr_round_summary_heading`: only a user-review header with an all-digit
 * round yields `## User-review round <n>`, `<n>` in plain decimal. And for
 * `hr_summary_holds_docs_only`: a summary holds the docs catalog section alone only when that exact
 * heading is its one `## ` line.
 *
 * Each `hr_run_ledger_state` case below was run red once against a scratch copy of the written
 * library, never by editing the tracked template, under the mutation it names:
 * - the engine test dropped → the task-ledger-for-`user_review` case;
 * - the round test dropped → the stale-round case;
 * - the all-phases test dropped → the closing-entry-left-open cases;
 * - the entry test anchored at column 0 → the indented-entry case;
 * - the open-box test dropped → the one-open-entry docs case;
 * - the no-entry test dropped → the entry-less checklist case;
 * - an absent file returned as `finished` → the no-file cases;
 * - a non-ledger file returned as `unfinished` → the non-ledger case.
 *
 * And for `hr_ledger_phases`, under the same discipline:
 * - the present-only test on `P0` / `R0` dropped (the optional id always tested) → the two
 *   line-removed cases;
 * - any one of `Dd`, `Ds`, `Do`, `Dc`, `D` dropped from the task engine's phase 4 set → that id's
 *   left-open case, and for `Ds` the no-`Ds`-line case too;
 * - `RU` dropped from the user-review engine's phase 3 set → the open-`RU` and the no-`RU`-line cases;
 * - any one of `R5d`, `R5s`, `R5o`, `R5c`, `R5` dropped from the user-review engine's phase 4 set →
 *   that id's left-open case, and for `R5s` the no-`R5s`-line case too;
 * - `[-]` no longer settling an entry → the skipped-`Dd` and the skipped-`R5d` cases.
 *
 * The library is sourced out of an `init`-wired fixture, as `cli/test/branch-naming.test.mjs`
 * does, so the copy under test is the one an adopter receives. Every ledger is written into the
 * fixture's own temp directory.
 */

import assert from 'node:assert/strict';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { after, before, test } from 'node:test';

import { createFixture, INIT_SCRIPTS_DIR, runBash, runCli } from './helpers/fixture.mjs';

/** The library's path under the `scriptsDir` a configless `init` writes. */
const LIB_PATH = `${INIT_SCRIPTS_DIR}/lib/harness-run-lib.sh`;

const TASK_IDS = ['P0', 'P1', 'P2', 'P3', 'A', 'A1.5g', 'A1.5f', 'A2g', 'A2f', 'Bg', 'Bm', 'C', 'C2g', 'C2m', 'C2f', 'E', 'G', 'Dd', 'Ds', 'Do', 'Dc', 'D'];
const REVIEW_IDS = ['R0', 'R1', 'R2', 'R3', 'RU', 'R4', 'RG', 'R5d', 'R5s', 'R5o', 'R5c', 'R5'];

let fixture;
let dir = '';
let originalConfig = '';

before(async () => {
  fixture = await createFixture({
    files: {
      'package.json': { name: 'fixture-project', private: true, version: '0.0.0', scripts: { test: 'echo test' } },
      'README.md': '# fixture project\n',
    },
  });
  dir = fixture.dir;
  const init = await runCli(dir, ['init']);
  assert.equal(init.status, 0, `init exited ${init.status}\n${init.stdout}\n${init.stderr}`);
  originalConfig = readFileSync(join(dir, 'devscene.config.json'), 'utf8');
});

after(async () => {
  if (fixture) await fixture.cleanup();
});

/** Source the written library, then run `script` with the remaining values as `$1`, `$2`, …. */
function libCall(script, args = []) {
  return runBash(dir, ['-c', `. "$1"; shift; ${script}`, '_', join(dir, LIB_PATH), ...args]);
}

/**
 * A ledger in the template's shape: `marks` maps an id to `x` or `-`; every other listed id is `[ ]`.
 * Ids in `omit` get no line at all.
 */
function ledger(header, ids, marks = {}, omit = []) {
  const lines = [header, '', '## Run mode', '- skipped: none', ''];
  for (const id of ids) {
    if (omit.includes(id)) continue;
    lines.push(`- [${marks[id] ?? ' '}] ${`${id}.`.padEnd(8)} label for ${id}`);
  }
  return `${lines.join('\n')}\n`;
}

const TASK_HEADER = '# Flow progress — feat/some_branch   (engine: task)';
const reviewHeader = (n) => `# Flow progress — fix_review_thing   (engine: user_review, round ${n})`;

let ledgers = 0;
async function phases(content) {
  const file = join(dir, `ledger_${++ledgers}.md`);
  writeFileSync(file, content, 'utf8');
  return libCall('hr_ledger_phases "$1"', [file]);
}

const allExcept = (ids, skip, mark = 'x') => Object.fromEntries(ids.filter((id) => !skip.includes(id)).map((id) => [id, mark]));

test('hr_ledger_phases reports a fresh task ledger as all pending', async () => {
  const r = await phases(ledger(TASK_HEADER, TASK_IDS));
  assert.equal(r.status, 0, r.stderr);
  assert.equal(r.stdout, 'task - pending pending pending pending\n');
});

test('hr_ledger_phases settles a phase on [x] and [-] alike', async () => {
  const r = await phases(ledger(TASK_HEADER, TASK_IDS, { P0: 'x', P1: 'x', P2: '-', P3: 'x' }));
  assert.equal(r.status, 0, r.stderr);
  assert.equal(r.stdout, 'task - done pending pending pending\n');
});

test('hr_ledger_phases leaves phase 4 pending until D is settled', async () => {
  const marks = { ...allExcept(TASK_IDS, ['D']), E: '-', 'A1.5g': '-', 'A1.5f': '-' };
  const r = await phases(ledger(TASK_HEADER, TASK_IDS, marks));
  assert.equal(r.status, 0, r.stderr);
  assert.equal(r.stdout, 'task - done done done pending\n');
});

test('hr_ledger_phases counts a closing phase with no Ds line as pending', async () => {
  const r = await phases(ledger(TASK_HEADER, TASK_IDS, allExcept(TASK_IDS, ['Ds']), ['Ds']));
  assert.equal(r.status, 0, r.stderr);
  assert.equal(r.stdout, 'task - done done done pending\n');
});

test('hr_ledger_phases reads the user-review engine and its round', async () => {
  const r = await phases(ledger(reviewHeader(3), REVIEW_IDS, { R0: 'x', R1: 'x', R2: 'x', R3: 'x' }));
  assert.equal(r.status, 0, r.stderr);
  assert.equal(r.stdout, 'user_review 3 done done pending pending\n');
});

test("hr_ledger_phases leaves a round's phase 3 pending on an open RU", async () => {
  const r = await phases(ledger(reviewHeader(2), REVIEW_IDS, allExcept(REVIEW_IDS, ['RU'])));
  assert.equal(r.status, 0, r.stderr);
  assert.equal(r.stdout, 'user_review 2 done done pending done\n');
});

test('hr_ledger_phases counts a round with no RU line as phase 3 pending', async () => {
  const r = await phases(ledger(reviewHeader(2), REVIEW_IDS, allExcept(REVIEW_IDS, ['RU']), ['RU']));
  assert.equal(r.status, 0, r.stderr);
  assert.equal(r.stdout, 'user_review 2 done done pending done\n');
});

test('hr_ledger_phases counts a round ledger with R5 [x] and no R5s line as phase 4 pending', async () => {
  const r = await phases(ledger(reviewHeader(2), REVIEW_IDS, allExcept(REVIEW_IDS, ['R5s']), ['R5s']));
  assert.equal(r.status, 0, r.stderr);
  assert.equal(r.stdout, 'user_review 2 done done done pending\n');
});

test('hr_ledger_phases counts a missing entry as not settled', async () => {
  const r = await phases(ledger(TASK_HEADER, TASK_IDS, allExcept(TASK_IDS, ['G', 'D']), ['G']));
  assert.equal(r.status, 0, r.stderr);
  assert.equal(r.stdout, 'task - done done pending pending\n');
});

/** `content` with two indented `screened:` record lines inserted after the entry line for `id`. */
function withScreenedRecords(content, id) {
  return content.replace(new RegExp(`^(- \\[.\\] ${id}\\..*)$`, 'm'), '$1\n  - screened: task prompt — SAFE\n  - screened: story plan — SAFE');
}

for (const { id, header, ids, engine, round } of [
  { id: 'P0', header: TASK_HEADER, ids: TASK_IDS, engine: 'task', round: '-' },
  { id: 'R0', header: reviewHeader(2), ids: REVIEW_IDS, engine: 'user_review', round: '2' },
]) {
  test(`hr_ledger_phases keeps phase 1 pending on an open ${id}`, async () => {
    const r = await phases(ledger(header, ids, allExcept(ids, [id])));
    assert.equal(r.status, 0, r.stderr);
    assert.equal(r.stdout, `${engine} ${round} pending done done done\n`);
  });

  test(`hr_ledger_phases leaves phase 1 to the other ids when the ${id} line is absent`, async () => {
    const r = await phases(ledger(header, ids, allExcept(ids, [id]), [id]));
    assert.equal(r.status, 0, r.stderr);
    assert.equal(r.stdout, `${engine} ${round} done done done done\n`);
  });

  test(`hr_ledger_phases reads a ${id} entry followed by screened records as one entry`, async () => {
    const open = withScreenedRecords(ledger(header, ids, allExcept(ids, [id])), id);
    assert.match(open, /\n {2}- screened: story plan — SAFE\n/);
    const r1 = await phases(open);
    assert.equal(r1.status, 0, r1.stderr);
    assert.equal(r1.stdout, `${engine} ${round} pending done done done\n`);
    const r2 = await phases(withScreenedRecords(ledger(header, ids, allExcept(ids, [])), id));
    assert.equal(r2.status, 0, r2.stderr);
    assert.equal(r2.stdout, `${engine} ${round} done done done done\n`);
  });
}

test('hr_ledger_phases refuses a docs-engine ledger and a non-ledger file', async () => {
  for (const content of [
    ledger('# Flow progress — some_branch   (engine: docs)', TASK_IDS, allExcept(TASK_IDS, [])),
    'just some notes\n- [x] P1. looks like an entry\n',
    '',
  ]) {
    const r = await phases(content);
    assert.equal(r.status, 1);
    assert.equal(r.stdout, '');
    assert.equal(r.stderr, '');
  }
});

test('hr_ledger_phases refuses a missing file', async () => {
  const r = await libCall('hr_ledger_phases "$1"', [join(dir, 'no_such_ledger.md')]);
  assert.equal(r.status, 1);
  assert.equal(r.stdout, '');
});

test('hr_round_summary_heading', async (t) => {
  const heading = (text) => libCall('hr_round_summary_heading "$1"', [text]);

  for (const { round, expected } of [
    { round: '1', expected: '## User-review round 1\n' },
    { round: '2', expected: '## User-review round 2\n' },
    { round: '10', expected: '## User-review round 10\n' },
    { round: '08', expected: '## User-review round 8\n' },
  ]) {
    await t.test(`round ${round}`, async () => {
      const r = await heading(ledger(reviewHeader(round), REVIEW_IDS));
      assert.equal(r.status, 0, r.stderr);
      assert.equal(r.stdout, expected);
    });
  }

  for (const { name, text } of [
    { name: 'a task header', text: ledger(TASK_HEADER, TASK_IDS) },
    { name: 'a header with no digits', text: ledger(reviewHeader('<n>'), REVIEW_IDS) },
    { name: 'a header with an empty round', text: ledger(reviewHeader(''), REVIEW_IDS) },
    { name: 'a round header below the first line', text: `# notes\n${reviewHeader(1)}\n` },
    { name: 'an empty text', text: '' },
  ]) {
    await t.test(`${name} is refused`, async () => {
      const r = await heading(text);
      assert.equal(r.status, 1);
      assert.equal(r.stdout, '');
      assert.equal(r.stderr, '');
    });
  }
});

test('HR_DOCS_SUMMARY_HEADING is the docs catalog section heading', async () => {
  const r = await libCall('printf "%s\\n" "$HR_DOCS_SUMMARY_HEADING"');
  assert.equal(r.status, 0, r.stderr);
  assert.equal(r.stdout, '## Docs catalog run\n');
});

test('hr_summary_holds_docs_only answers through its status alone', async (t) => {
  const title = '# Run summary — some_branch\n';
  const docs = '\n## Docs catalog run\n\n**Outcome:** finished\n\n### Documents\n\n- one\n';
  const task = '\n## Task run\n\n**Outcome:** finished\n';
  const round = '\n## User-review round 1\n\n**Outcome:** finished\n';

  for (const { name, text, status } of [
    { name: 'the docs section alone', text: `${title}${docs}`, status: 0 },
    { name: 'the heading as the whole text, with no newline', text: '## Docs catalog run', status: 0 },
    { name: 'a task section before it', text: `${title}${task}${docs}`, status: 1 },
    { name: 'a task section after it', text: `${title}${docs}${task}`, status: 1 },
    { name: "a round's section before it", text: `${title}${round}${docs}`, status: 1 },
    { name: "a round's section after it", text: `${title}${docs}${round}`, status: 1 },
    { name: 'another section directly under the heading', text: '## Docs catalog run\n## Task run\n', status: 1 },
    { name: 'a heading that only starts with it', text: `${title}\n## Docs catalog run 2\n`, status: 1 },
    { name: 'the heading inside a longer line', text: `${title}\nsee ## Docs catalog run\n`, status: 1 },
    { name: 'a task section alone', text: `${title}${task}`, status: 1 },
    { name: 'no section at all', text: title, status: 1 },
    { name: 'an empty text', text: '', status: 1 },
  ]) {
    await t.test(name, async () => {
      const r = await libCall('hr_summary_holds_docs_only "$1"', [text]);
      assert.equal(r.status, status, r.stderr);
      assert.equal(r.stdout, '');
      assert.equal(r.stderr, '');
    });
  }
});

const BRANCH = 'some_branch';

let stateTrees = 0;
/** A fresh state directory under the fixture's temp directory, holding `files` (relative path → content). */
function stateTree(files = {}) {
  const root = join(dir, `state_${++stateTrees}`);
  mkdirSync(root, { recursive: true });
  for (const [rel, content] of Object.entries(files)) {
    mkdirSync(join(root, rel, '..'), { recursive: true });
    writeFileSync(join(root, rel), content, 'utf8');
  }
  return root;
}

const runState = (root, engine) => libCall('hr_run_ledger_state "$1" "$2" "$3"', [root, BRANCH, engine]);

const TASK_LEDGER = `flow_progress/${BRANCH}_progress.md`;
const DOCS_CHECKLIST = `docs_catalog/${BRANCH}_docs.md`;
const finishedTask = () => ledger(TASK_HEADER, TASK_IDS, allExcept(TASK_IDS, []));
const finishedReview = (n) => ledger(reviewHeader(n), REVIEW_IDS, allExcept(REVIEW_IDS, []));

/** A docs checklist in the parse contract's shape: two entries plus the INDEX, continuation lines indented. */
function checklist(boxes, indent = ['', '', '']) {
  const slugs = ['first-feature', 'second-concept', 'index'];
  const lines = ['# Docs catalog — some_branch', ''];
  slugs.forEach((slug, i) => {
    lines.push(`${indent[i]}- [${boxes[i]}] \`${slug}\` · feature · docs/features/${slug}.md`);
    lines.push(`      title: ${slug}`);
    lines.push(`      entry: usecases: ${slug}`);
  });
  return `${lines.join('\n')}\n`;
}

test('hr_run_ledger_state', async (t) => {
  await t.test('a task ledger all [x] / [-] is finished', async () => {
    const marks = { ...allExcept(TASK_IDS, []), E: '-', 'A1.5g': '-' };
    const r = await runState(stateTree({ [TASK_LEDGER]: ledger(TASK_HEADER, TASK_IDS, marks) }), 'task');
    assert.equal(r.status, 0, r.stderr);
    assert.equal(r.stdout, 'finished task - done done done done\n');
  });

  await t.test('an empty engine reads as task', async () => {
    const r = await runState(stateTree({ [TASK_LEDGER]: finishedTask() }), '');
    assert.equal(r.status, 0, r.stderr);
    assert.match(r.stdout, /^finished task /);
  });

  await t.test('a task ledger with Dd skipped and the other closing entries done is finished', async () => {
    const marks = { ...allExcept(TASK_IDS, []), Dd: '-' };
    const r = await runState(stateTree({ [TASK_LEDGER]: ledger(TASK_HEADER, TASK_IDS, marks) }), 'task');
    assert.equal(r.status, 0, r.stderr);
    assert.equal(r.stdout, 'finished task - done done done done\n');
  });

  for (const id of ['Dd', 'Ds', 'Do', 'Dc', 'D']) {
    await t.test(`a task ledger with only ${id} left open is unfinished, carrying the phases line`, async () => {
      const r = await runState(stateTree({ [TASK_LEDGER]: ledger(TASK_HEADER, TASK_IDS, allExcept(TASK_IDS, [id])) }), 'task');
      assert.equal(r.status, 1, r.stderr);
      assert.equal(r.stdout, 'unfinished task - done done done pending\n');
    });
  }

  await t.test('no ledger is absent', async () => {
    const r = await runState(stateTree(), 'task');
    assert.equal(r.status, 2, r.stderr);
    assert.match(r.stdout, /^absent /);
  });

  await t.test('a file that is not a ledger is unreadable', async () => {
    const r = await runState(stateTree({ [TASK_LEDGER]: 'just some notes\n- [x] P1. looks like an entry\n' }), 'task');
    assert.equal(r.status, 3, r.stderr);
    assert.match(r.stdout, /^unreadable /);
  });

  await t.test('a finished task ledger read for user_review is unfinished', async () => {
    const r = await runState(stateTree({ [TASK_LEDGER]: finishedTask() }), 'user_review');
    assert.equal(r.status, 1, r.stderr);
    assert.equal(r.stdout, 'unfinished ledger engine task, run engine user_review\n');
  });

  await t.test('a finished round-1 review ledger with a round-2 review file is unfinished', async () => {
    const root = stateTree({
      [TASK_LEDGER]: finishedReview(1),
      [`user_reviews/${BRANCH}_review.md`]: '# review\n',
      [`user_reviews/${BRANCH}_review_2.md`]: '# review 2\n',
    });
    const r = await runState(root, 'user_review');
    assert.equal(r.status, 1, r.stderr);
    assert.equal(r.stdout, 'unfinished ledger round 1, active round 2\n');
  });

  await t.test('a finished round-1 review ledger with only the first review file is finished', async () => {
    const root = stateTree({ [TASK_LEDGER]: finishedReview(1), [`user_reviews/${BRANCH}_review.md`]: '# review\n' });
    const r = await runState(root, 'user_review');
    assert.equal(r.status, 0, r.stderr);
    assert.equal(r.stdout, 'finished user_review 1 done done done done\n');
  });

  await t.test('a review ledger with only RU left open is unfinished, carrying the phases line', async () => {
    const r = await runState(stateTree({ [TASK_LEDGER]: ledger(reviewHeader(1), REVIEW_IDS, allExcept(REVIEW_IDS, ['RU'])) }), 'user_review');
    assert.equal(r.status, 1, r.stderr);
    assert.equal(r.stdout, 'unfinished user_review 1 done done pending done\n');
  });

  for (const id of ['R5d', 'R5s', 'R5o', 'R5c', 'R5']) {
    await t.test(`a review ledger of the active round with only ${id} left open is unfinished, carrying the phases line`, async () => {
      const root = stateTree({
        [TASK_LEDGER]: ledger(reviewHeader(1), REVIEW_IDS, allExcept(REVIEW_IDS, [id])),
        [`user_reviews/${BRANCH}_review.md`]: '# review\n',
      });
      const r = await runState(root, 'user_review');
      assert.equal(r.status, 1, r.stderr);
      assert.equal(r.stdout, 'unfinished user_review 1 done done done pending\n');
    });
  }

  await t.test('a review ledger with R5d skipped and the other closing entries done is finished', async () => {
    const root = stateTree({
      [TASK_LEDGER]: ledger(reviewHeader(1), REVIEW_IDS, { ...allExcept(REVIEW_IDS, []), R5d: '-' }),
      [`user_reviews/${BRANCH}_review.md`]: '# review\n',
    });
    const r = await runState(root, 'user_review');
    assert.equal(r.status, 0, r.stderr);
    assert.equal(r.stdout, 'finished user_review 1 done done done done\n');
  });

  for (const { name, marks } of [
    { name: 'RU done and R4 skipped', marks: { R4: '-' } },
    { name: 'RU and R4 both skipped', marks: { RU: '-', R4: '-' } },
  ]) {
    await t.test(`a review ledger with ${name} is finished`, async () => {
      const content = ledger(reviewHeader(1), REVIEW_IDS, { ...allExcept(REVIEW_IDS, []), ...marks });
      const r = await runState(stateTree({ [TASK_LEDGER]: content }), 'user_review');
      assert.equal(r.status, 0, r.stderr);
      assert.equal(r.stdout, 'finished user_review 1 done done done done\n');
    });
  }

  await t.test('a docs checklist all [x] is finished', async () => {
    const r = await runState(stateTree({ [DOCS_CHECKLIST]: checklist(['x', 'x', 'x']) }), 'docs');
    assert.equal(r.status, 0, r.stderr);
    assert.equal(r.stdout, 'finished checklist 3/3\n');
  });

  await t.test('a docs checklist with one open entry is unfinished', async () => {
    const r = await runState(stateTree({ [DOCS_CHECKLIST]: checklist(['x', ' ', 'x']) }), 'docs');
    assert.equal(r.status, 1, r.stderr);
    assert.equal(r.stdout, 'unfinished checklist 2/3\n');
  });

  await t.test('an open docs entry indented by two spaces is unfinished', async () => {
    const r = await runState(stateTree({ [DOCS_CHECKLIST]: checklist(['x', ' ', 'x'], ['', '  ', '']) }), 'docs');
    assert.equal(r.status, 1, r.stderr);
    assert.equal(r.stdout, 'unfinished checklist 2/3\n');
  });

  await t.test('no docs checklist is absent', async () => {
    const r = await runState(stateTree(), 'docs');
    assert.equal(r.status, 2, r.stderr);
    assert.match(r.stdout, /^absent /);
  });

  await t.test('a docs checklist with no entry line is unreadable', async () => {
    const r = await runState(stateTree({ [DOCS_CHECKLIST]: '# Docs catalog — some_branch\n\nnothing listed yet\n' }), 'docs');
    assert.equal(r.status, 3, r.stderr);
    assert.match(r.stdout, /^unreadable /);
  });

  await t.test('an unknown engine is unreadable', async () => {
    const r = await runState(stateTree({ [TASK_LEDGER]: finishedTask() }), 'nightly');
    assert.equal(r.status, 3, r.stderr);
    assert.equal(r.stdout, 'unreadable unknown engine nightly\n');
  });
});

test('hr_progress_comments answers through its status alone', async (t) => {
  const cases = [
    { name: 'absent', value: undefined, status: 0 },
    { name: 'true', value: true, status: 0 },
    { name: 'false', value: false, status: 1 },
    { name: '"no"', value: 'no', status: 2 },
  ];
  for (const { name, value, status } of cases) {
    await t.test(name, async () => {
      const config = JSON.parse(originalConfig);
      if (value === undefined) {
        if (config.execution) delete config.execution.progressComments;
      } else {
        config.execution = { ...(config.execution ?? {}), progressComments: value };
      }
      writeFileSync(join(dir, 'devscene.config.json'), `${JSON.stringify(config, null, 2)}\n`, 'utf8');
      const r = await libCall('hr_progress_comments "$1"', [dir]);
      assert.equal(r.status, status);
      assert.equal(r.stdout, '');
    });
  }
});
