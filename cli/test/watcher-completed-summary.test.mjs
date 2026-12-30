/**
 * The run summary clause on the local watcher's `completed` notification — `autonomous-watcher.sh`
 * → `classify_run_exit`, its zero-exit `completed` arm — driven by inbox drops through one `tick`
 * each, outside job mode.
 *
 * **The rule this suite enforces: a `completed` detail names `devscene/run_summaries/<branch>.md` —
 * alone, or after `; ` following the headless interactive-test detail — only when, at the run copy's
 * `HEAD`, a `task` run's file is committed and holds more than a docs catalog run's section, a
 * `user_review` run's file holds the whole line `## User-review round <n>` for the round its
 * committed ledger names, or a `docs` run's file holds the whole line `## Docs catalog run`. Every
 * other detail is unchanged: no file, a file or section left uncommitted, a file holding only other
 * runs' sections, and a round with no ledger.**
 *
 * Deliberately not covered: job mode, whose `job_report` withholds the detail, and the GitHub
 * job's comment, which is `remote-run.sh deliver`'s. Each launch is the stand-in driver's
 * (`helpers/watcher.mjs`, choice 11), and its session's stub stands in for the run-complete step;
 * the summary it writes takes the producer's shape (`devscene-run-report` →
 * `render/run_summary.py` → `SUMMARY_HEADER`, `render/summary_templates/task_run.md`,
 * `render/review_round.py` → `REVIEW_ROUND_HEADING`).
 *
 * Every expected string is a literal spelled in this file, never read from the watcher.
 */

import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { rm, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import test from 'node:test';

import { runGit } from './helpers/fixture.mjs';
import { createWatcherFixture } from './helpers/watcher.mjs';

const STATE_DIR = 'devscene';
const INBOX = `${STATE_DIR}/autonomous_inbox`;
const SUMMARY = `${STATE_DIR}/run_summaries/feat_x.md`;
const LEDGER = `${STATE_DIR}/flow_progress/feat_x_progress.md`;

const SUMMARY_DETAIL = 'run summary on the branch: devscene/run_summaries/feat_x.md';
const HEADLESS_DETAIL =
  'ready for review; interactive tests skipped (headless run): run /devscene:branch-qa-test feat_x from a terminal session';
const JOINED_DETAIL =
  'ready for review; interactive tests skipped (headless run): run /devscene:branch-qa-test feat_x from a terminal session; run summary on the branch: devscene/run_summaries/feat_x.md';

/** A stub body (Bash 3.2) writing the summary in the run copy, the session's working directory. */
const WRITE_SUMMARY = [
  `mkdir -p '${STATE_DIR}/run_summaries'`,
  `printf '%s\\n' '# Run summary — feat_x' '' '## Task run' '' '**Outcome:** completed' > '${SUMMARY}'`,
].join('\n');

/** The same, then committed; the clone's config carries no identity, so the command line does. */
const COMMIT_SUMMARY = [
  WRITE_SUMMARY,
  `git add '${SUMMARY}'`,
  "git -c user.name='Harness Fixture' -c user.email=fixture@example.invalid commit --quiet --no-verify -m 'run summary' || :",
].join('\n');

/** A stub body writing a summary that holds one section under each of `headings`. */
function writeSections(headings) {
  const lines = ['# Run summary — feat_x', ...headings.flatMap((heading) => ['', heading, '', '**Outcome:** completed'])];
  return [
    `mkdir -p '${STATE_DIR}/run_summaries'`,
    `printf '%s\\n' ${lines.map((line) => `'${line}'`).join(' ')} > '${SUMMARY}'`,
  ].join('\n');
}

const REVIEW_LEDGER_IDS = ['R0', 'R1', 'R2', 'R3', 'RU', 'R4', 'RG', 'R5d', 'R5s', 'R5o', 'R5c', 'R5'];

/** A stub body writing round `round`'s ledger, every id `[x]`: an unfinished one classifies as `paused`. */
function writeRoundLedger(round) {
  const lines = [
    `# Flow progress — feat_x   (engine: user_review, round ${round})`,
    '',
    ...REVIEW_LEDGER_IDS.map((id) => `- [x] ${`${id}.`.padEnd(8)} label for ${id}`),
  ];
  return [
    `mkdir -p '${STATE_DIR}/flow_progress'`,
    `printf '%s\\n' ${lines.map((line) => `'${line}'`).join(' ')} > '${LEDGER}'`,
  ].join('\n');
}

/** A stub body committing `paths`, with the identity {@link COMMIT_SUMMARY} passes. */
function commitPaths(...paths) {
  return [
    `git add ${paths.map((path) => `'${path}'`).join(' ')}`,
    "git -c user.name='Harness Fixture' -c user.email=fixture@example.invalid commit --quiet --no-verify -m 'round' || :",
  ].join('\n');
}

/** A stub body for a finished round: its ledger and a summary holding `headings`, both committed. */
function commitRound(round, headings) {
  return [writeRoundLedger(round), writeSections(headings), commitPaths(LEDGER, SUMMARY)].join('\n');
}

/**
 * A watcher fixture with `phases.qa` set to `qa`, adopted and pushed to its `origin` so the
 * watcher's working-copy cut has the harness to clone — `watcher-headless-qa-skip.test.mjs` →
 * `createSkipFixture`'s shape. `docs` turns `phases.docs` on in that pushed configuration, so the
 * main checkout and the run copy both have it: a docs launch takes the driver only then.
 *
 * @param {import('node:test').TestContext} t
 * @param {boolean} qa
 * @param {{ docs?: boolean }} [options]
 */
async function createSummaryFixture(t, qa, { docs = false } = {}) {
  const w = await createWatcherFixture(t, { driver: true });
  if (w === null) return null;
  t.after(() => rm(`${w.dir}-${w.branch}`, { recursive: true, force: true }));

  const configPath = join(w.dir, 'devscene.config.json');
  const config = JSON.parse(readFileSync(configPath, 'utf8'));
  delete config.commands.depInstall;
  delete config.commands.build;
  config.phases = { ...config.phases, qa, docs };
  await writeFile(configPath, `${JSON.stringify(config, null, 2)}\n`, 'utf8');

  await runGit(w.dir, ['add', '-A']);
  await runGit(w.dir, ['commit', '--quiet', '--no-verify', '-m', 'fixture: adopt the harness']);
  await runGit(w.dir, ['push', '--quiet', '--force', '--no-verify', 'origin', `HEAD:refs/heads/${config.defaultBranch}`]);

  return {
    ...w,
    /** Drop `name` into the inbox, run one pass that launches `engine`, and return its one `completed` detail. */
    async launch(engine, name, body) {
      const launches = w.launches().length;
      const notifications = w.notifications().length;
      await writeFile(join(w.dir, INBOX, name), body, 'utf8');
      await w.tick();
      const log = `${JSON.stringify(w.notifications())}\n${w.watcherLog()}`;
      assert.equal(w.launches().length, launches + 1, `${name} was not launched once\n${log}`);
      assert.equal(w.launches().at(-1).engine, engine, log);
      assert.equal(w.record().status, 'completed', log);
      const completed = w.notifications().slice(notifications).filter((n) => n.event === 'completed');
      assert.equal(completed.length, 1, `${name}: not one completed notification\n${log}`);
      return completed[0].detail;
    },
    /** Whether the summary is committed at the run copy's `HEAD`. */
    summaryCommitted: () =>
      runGit(w.record().worktree, ['cat-file', '-e', `HEAD:${SUMMARY}`]).then(
        () => true,
        () => false,
      ),
  };
}

test('phases.qa false: a task launch that commits the summary names it', async (t) => {
  const f = await createSummaryFixture(t, false);
  if (f === null) return;
  await f.setStub(COMMIT_SUMMARY);

  const detail = await f.launch('task', `${f.branch}_task_prompt.md`, 'do the thing\n');
  assert.ok(await f.summaryCommitted(), 'the stub did not commit the summary');
  assert.equal(detail, SUMMARY_DETAIL);
});

test('phases.qa false: a task launch with no summary keeps the detail empty', async (t) => {
  const f = await createSummaryFixture(t, false);
  if (f === null) return;

  const detail = await f.launch('task', `${f.branch}_task_prompt.md`, 'do the thing\n');
  assert.equal(detail, '');
  assert.ok(!f.watcherLog().includes('run summary'), 'the watcher logged a line about the summary');
});

test('a task launch whose summary is written but not committed does not name it', async (t) => {
  const f = await createSummaryFixture(t, false);
  if (f === null) return;
  await f.setStub(WRITE_SUMMARY);

  const detail = await f.launch('task', `${f.branch}_task_prompt.md`, 'do the thing\n');
  assert.ok(!(await f.summaryCommitted()), 'the summary is committed');
  assert.equal(detail, '');
});

test('a user_review launch on a branch whose summary is committed does not name it', async (t) => {
  const f = await createSummaryFixture(t, false);
  if (f === null) return;
  await f.setStub(COMMIT_SUMMARY);

  assert.equal(await f.launch('task', `${f.branch}_task_prompt.md`, 'do the thing\n'), SUMMARY_DETAIL);

  const review = await f.launch('user_review', `${f.branch}_review.md`, 'fix the button\n');
  assert.equal(f.record().engine, 'user_review');
  assert.ok(await f.summaryCommitted(), 'user_review: the summary is not committed');
  assert.ok(!review.includes('run summary'), `user_review: completed detail is ${review}`);
});

// A docs launch cuts its own working copy, so it cannot follow the task launch above in one
// fixture; its stub commits the summary in that copy instead.
test("a docs launch on a branch whose summary holds only the task run's section does not name it", async (t) => {
  const f = await createSummaryFixture(t, false, { docs: true });
  if (f === null) return;
  await f.setStub(COMMIT_SUMMARY);

  const docs = await f.launch('docs', `${f.branch}_docs.md`, '# Docs catalog — feat_x\n');
  assert.equal(f.record().engine, 'docs');
  assert.ok(await f.summaryCommitted(), 'docs: the summary is not committed');
  assert.ok(!docs.includes('run summary'), `docs: completed detail is ${docs}`);
});

const DOCS_HEADING = '## Docs catalog run';

/** Launch a docs run under `stub` and return its detail. */
async function launchDocs(f, stub) {
  await f.setStub(stub);
  const detail = await f.launch('docs', `${f.branch}_docs.md`, '# Docs catalog — feat_x\n');
  assert.equal(f.record().engine, 'docs');
  return detail;
}

for (const { name, headings } of [
  { name: 'only its own section', headings: [DOCS_HEADING] },
  { name: "its section after the task run's and a round's", headings: ['## Task run', '## User-review round 1', DOCS_HEADING] },
]) {
  test(`a docs launch whose committed summary holds ${name} names it`, async (t) => {
    const f = await createSummaryFixture(t, false, { docs: true });
    if (f === null) return;

    const detail = await launchDocs(f, [writeSections(headings), commitPaths(SUMMARY)].join('\n'));
    assert.ok(await f.summaryCommitted(), 'the stub did not commit the summary');
    assert.equal(detail, SUMMARY_DETAIL);
  });
}

test('a docs launch with no summary keeps the detail empty', async (t) => {
  const f = await createSummaryFixture(t, false, { docs: true });
  if (f === null) return;

  assert.equal(await f.launch('docs', `${f.branch}_docs.md`, '# Docs catalog — feat_x\n'), '');
  assert.equal(f.record().engine, 'docs');
  assert.ok(!f.watcherLog().includes('run summary'), 'the watcher logged a line about the summary');
});

test('a docs launch whose section is written but not committed does not name the summary', async (t) => {
  const f = await createSummaryFixture(t, false, { docs: true });
  if (f === null) return;

  const stub = [writeSections(['## Task run']), commitPaths(SUMMARY), writeSections(['## Task run', DOCS_HEADING])].join('\n');
  const detail = await launchDocs(f, stub);
  assert.ok(await f.summaryCommitted(), "the stub did not commit the task run's section");
  assert.equal(detail, '');
});

for (const { name, headings } of [
  { name: "only a round's section", headings: ['## User-review round 1'] },
  { name: 'only a longer heading that starts with its own', headings: [`${DOCS_HEADING} 2`] },
]) {
  test(`a docs launch whose committed summary holds ${name} does not name it`, async (t) => {
    const f = await createSummaryFixture(t, false, { docs: true });
    if (f === null) return;

    const detail = await launchDocs(f, [writeSections(headings), commitPaths(SUMMARY)].join('\n'));
    assert.ok(await f.summaryCommitted(), 'the stub did not commit the summary');
    assert.equal(detail, '');
  });
}

test("a task launch whose committed summary holds only a docs catalog run's section does not name it", async (t) => {
  const f = await createSummaryFixture(t, false);
  if (f === null) return;
  await f.setStub([writeSections([DOCS_HEADING]), commitPaths(SUMMARY)].join('\n'));

  const detail = await f.launch('task', `${f.branch}_task_prompt.md`, 'do the thing\n');
  assert.ok(await f.summaryCommitted(), 'the stub did not commit the summary');
  assert.equal(detail, '');
});

test("a task launch whose summary also holds a docs catalog run's section names it as before", async (t) => {
  const f = await createSummaryFixture(t, false);
  if (f === null) return;
  await f.setStub([writeSections([DOCS_HEADING, '## Task run']), commitPaths(SUMMARY)].join('\n'));

  const detail = await f.launch('task', `${f.branch}_task_prompt.md`, 'do the thing\n');
  assert.ok(await f.summaryCommitted(), 'the stub did not commit the summary');
  assert.equal(detail, SUMMARY_DETAIL);
});

test("a round whose summary also holds a docs catalog run's section names it as before", async (t) => {
  const f = await createSummaryFixture(t, false);
  if (f === null) return;

  const detail = await launchRound(f, commitRound(1, ['## Task run', DOCS_HEADING, '## User-review round 1']));
  assert.ok(await f.summaryCommitted(), 'the stub did not commit the summary');
  assert.equal(detail, SUMMARY_DETAIL);
});

test('phases.qa true: a task launch that commits the summary joins it after the headless detail', async (t) => {
  const f = await createSummaryFixture(t, true);
  if (f === null) return;
  await f.setStub(COMMIT_SUMMARY);

  const detail = await f.launch('task', `${f.branch}_task_prompt.md`, 'do the thing\n');
  assert.ok(await f.summaryCommitted(), 'the stub did not commit the summary');
  assert.ok(detail.startsWith(HEADLESS_DETAIL), detail);
  assert.equal(detail, JOINED_DETAIL);
});

/**
 * Launch the task run with no summary, then round `round` under `stub`, and return the round's
 * detail. The review file carries the round, since a ledger of another round reads as unfinished.
 */
async function launchRound(f, stub, round = 1) {
  await f.launch('task', `${f.branch}_task_prompt.md`, 'do the thing\n');
  await f.setStub(stub);
  const suffix = round === 1 ? '' : `_${round}`;
  const detail = await f.launch('user_review', `${f.branch}_review${suffix}.md`, 'fix the button\n');
  assert.equal(f.record().engine, 'user_review');
  return detail;
}

test('phases.qa false: a round whose ledger and section are committed names the summary', async (t) => {
  const f = await createSummaryFixture(t, false);
  if (f === null) return;

  const detail = await launchRound(f, commitRound(1, ['## Task run', '## User-review round 1']));
  assert.ok(await f.summaryCommitted(), 'the stub did not commit the summary');
  assert.equal(detail, SUMMARY_DETAIL);
});

test('phases.qa true: a round whose section is committed joins the summary after the headless detail', async (t) => {
  const f = await createSummaryFixture(t, true);
  if (f === null) return;

  const detail = await launchRound(f, commitRound(1, ['## Task run', '## User-review round 1']));
  assert.ok(await f.summaryCommitted(), 'the stub did not commit the summary');
  assert.equal(detail, JOINED_DETAIL);
});

test('a round whose section is written but not committed does not name the summary', async (t) => {
  const f = await createSummaryFixture(t, false);
  if (f === null) return;

  const stub = [commitRound(1, ['## Task run']), writeSections(['## Task run', '## User-review round 1'])].join('\n');
  const detail = await launchRound(f, stub);
  assert.ok(await f.summaryCommitted(), "the stub did not commit the task run's section");
  assert.equal(detail, '');
  assert.ok(!f.watcherLog().includes('run summary'), 'the watcher logged a line about the summary');
});

for (const { name, round, headings } of [
  { name: "only the task run's section", round: 1, headings: ['## Task run'] },
  { name: "only an earlier round's section", round: 2, headings: ['## Task run', '## User-review round 1'] },
  { name: "only round 10's section, for round 1,", round: 1, headings: ['## Task run', '## User-review round 10'] },
]) {
  test(`a round whose summary holds ${name} does not name it`, async (t) => {
    const f = await createSummaryFixture(t, false);
    if (f === null) return;

    const detail = await launchRound(f, commitRound(round, headings), round);
    assert.ok(await f.summaryCommitted(), 'the stub did not commit the summary');
    assert.equal(detail, '');
  });
}

test('a round with no ledger does not name the summary', async (t) => {
  const f = await createSummaryFixture(t, false);
  if (f === null) return;

  const stub = [writeSections(['## Task run', '## User-review round 1']), commitPaths(SUMMARY)].join('\n');
  const detail = await launchRound(f, stub);
  assert.ok(await f.summaryCommitted(), 'the stub did not commit the summary');
  assert.equal(detail, '');
  assert.ok(!f.watcherLog().includes('run summary'), 'the watcher logged a line about the summary');
});

test("a task launch whose summary also holds a round's section names it as before", async (t) => {
  const f = await createSummaryFixture(t, false);
  if (f === null) return;
  await f.setStub([writeSections(['## Task run', '## User-review round 1']), commitPaths(SUMMARY)].join('\n'));

  const detail = await f.launch('task', `${f.branch}_task_prompt.md`, 'do the thing\n');
  assert.ok(await f.summaryCommitted(), 'the stub did not commit the summary');
  assert.equal(detail, SUMMARY_DETAIL);
});
