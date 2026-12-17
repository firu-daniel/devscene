/**
 * The run summary clause on the local watcher's `completed` notification — `autonomous-watcher.sh`
 * → `classify_run_exit`, its zero-exit `completed` arm — driven by inbox drops through one `tick`
 * each, outside job mode.
 *
 * **The rule this suite enforces: a `task` run's `completed` detail names
 * `devscene/run_summaries/<branch>.md` only when that file is committed at the run copy's `HEAD` —
 * alone, or after `; ` following the headless interactive-test detail — and every other `completed`
 * detail is today's: no file, a file left uncommitted, a `user_review` run and a `docs` run.**
 *
 * Deliberately not covered: job mode, whose `job_report` withholds the detail, and the GitHub
 * job's comment, which is `remote-run.sh deliver`'s. The stub stands in for the run-complete step;
 * the summary it writes takes the producer's shape (`devscene-run-report` →
 * `render/run_summary.py` → `SUMMARY_HEADER`, `render/summary_templates/task_run.md`).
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

/**
 * A watcher fixture with `phases.qa` set to `qa`, adopted and pushed to its `origin` so the
 * watcher's working-copy cut has the harness to clone — `watcher-headless-qa-skip.test.mjs` →
 * `createSkipFixture`'s shape.
 *
 * @param {import('node:test').TestContext} t
 * @param {boolean} qa
 */
async function createSummaryFixture(t, qa) {
  const w = await createWatcherFixture(t);
  if (w === null) return null;
  t.after(() => rm(`${w.dir}-${w.branch}`, { recursive: true, force: true }));

  const configPath = join(w.dir, 'devscene.config.json');
  const config = JSON.parse(readFileSync(configPath, 'utf8'));
  delete config.commands.depInstall;
  delete config.commands.build;
  config.phases = { ...config.phases, qa };
  await writeFile(configPath, `${JSON.stringify(config, null, 2)}\n`, 'utf8');

  await runGit(w.dir, ['add', '-A']);
  await runGit(w.dir, ['commit', '--quiet', '--no-verify', '-m', 'fixture: adopt the harness']);
  await runGit(w.dir, ['push', '--quiet', '--force', '--no-verify', 'origin', `HEAD:refs/heads/${config.defaultBranch}`]);

  return {
    ...w,
    /** Drop `name` into the inbox, run one pass, and return the launch's one `completed` detail. */
    async launch(name, body) {
      const prompts = w.prompts().length;
      const notifications = w.notifications().length;
      await writeFile(join(w.dir, INBOX, name), body, 'utf8');
      await w.tick();
      const log = `${JSON.stringify(w.notifications())}\n${w.watcherLog()}`;
      assert.equal(w.prompts().length, prompts + 1, `${name} was not launched once\n${log}`);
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

  const detail = await f.launch(`${f.branch}_task_prompt.md`, 'do the thing\n');
  assert.ok(await f.summaryCommitted(), 'the stub did not commit the summary');
  assert.equal(detail, SUMMARY_DETAIL);
});

test('phases.qa false: a task launch with no summary keeps the detail empty', async (t) => {
  const f = await createSummaryFixture(t, false);
  if (f === null) return;

  const detail = await f.launch(`${f.branch}_task_prompt.md`, 'do the thing\n');
  assert.equal(detail, '');
  assert.ok(!f.watcherLog().includes('run summary'), 'the watcher logged a line about the summary');
});

test('a task launch whose summary is written but not committed does not name it', async (t) => {
  const f = await createSummaryFixture(t, false);
  if (f === null) return;
  await f.setStub(WRITE_SUMMARY);

  const detail = await f.launch(`${f.branch}_task_prompt.md`, 'do the thing\n');
  assert.ok(!(await f.summaryCommitted()), 'the summary is committed');
  assert.equal(detail, '');
});

test('a user_review launch on a branch whose summary is committed does not name it', async (t) => {
  const f = await createSummaryFixture(t, false);
  if (f === null) return;
  await f.setStub(COMMIT_SUMMARY);

  assert.equal(await f.launch(`${f.branch}_task_prompt.md`, 'do the thing\n'), SUMMARY_DETAIL);

  const review = await f.launch(`${f.branch}_review.md`, 'fix the button\n');
  assert.equal(f.record().engine, 'user_review');
  assert.ok(await f.summaryCommitted(), 'user_review: the summary is not committed');
  assert.ok(!review.includes('run summary'), `user_review: completed detail is ${review}`);
});

// A docs launch cuts its own working copy, so it cannot follow the task launch above in one
// fixture; its stub commits the summary in that copy instead.
test('a docs launch on a branch whose summary is committed does not name it', async (t) => {
  const f = await createSummaryFixture(t, false);
  if (f === null) return;
  await f.setStub(COMMIT_SUMMARY);

  const docs = await f.launch(`${f.branch}_docs.md`, '# Docs catalog — feat_x\n');
  assert.equal(f.record().engine, 'docs');
  assert.ok(await f.summaryCommitted(), 'docs: the summary is not committed');
  assert.ok(!docs.includes('run summary'), `docs: completed detail is ${docs}`);
});

test('phases.qa true: a task launch that commits the summary joins it after the headless detail', async (t) => {
  const f = await createSummaryFixture(t, true);
  if (f === null) return;
  await f.setStub(COMMIT_SUMMARY);

  const detail = await f.launch(`${f.branch}_task_prompt.md`, 'do the thing\n');
  assert.ok(await f.summaryCommitted(), 'the stub did not commit the summary');
  assert.ok(detail.startsWith(HEADLESS_DETAIL), detail);
  assert.equal(detail, JOINED_DETAIL);
});
