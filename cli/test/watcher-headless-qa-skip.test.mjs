/**
 * The local watcher's half of the headless interactive-test skip — `autonomous-watcher.sh` →
 * `headless_qa_skipped`, read by `spawn_engine`'s launch prompt and by `classify_run_exit`'s
 * `completed` notification — driven by inbox drops through one `tick` each, outside job mode.
 *
 * **The rule this suite enforces: a local watcher launch, outside job mode, with `phases.qa` `true`
 * gives the `task` and `user_review` engine prompts the headless-run clause and gives the run's one
 * `completed` notification the headless-skip detail; the `docs` engine gets neither; with
 * `phases.qa` `false`, no engine gets either. A round's clause skips its QA run (`R4`) and still asks
 * for the UI-test plan update (`RU`).**
 *
 * Deliberately not covered: the job half (`JOB_MODE=1`) is `cli/test/watcher-remote-job.test.mjs`'s,
 * and the driver's `--remote-skipped qa` flag under `execution.scriptDrivenPlanning` is
 * `cli/test/watcher-planning-driver.test.mjs`'s. No plugin records resolve in this fixture
 * (`helpers/watcher.mjs`, choice 10), so the driver is not ready: each launch is one engine session
 * and its prompt is the stub's one recorded argument.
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

const CLAUSE =
  "This run is a headless launch by the watcher, locally or in a GitHub Actions job, whose session runs under the sandboxed autonomous profile, where the interactive-test phase cannot drive a browser: record it on the ledger's remote-skipped line, ";
const ROUND_SCOPE =
  "skip Phase QA's QA run (ledger entry R4) for this run, still update the UI-test plan (ledger entry RU), and do not start a dev server or a browser. ";
const DETAIL =
  'ready for review; interactive tests skipped (headless run): run /devscene:branch-qa-test feat_x from a terminal session';

/**
 * A watcher fixture with `phases.qa` set to `qa`, adopted and pushed to its `origin` so the
 * watcher's working-copy cut has the harness to clone.
 *
 * @param {import('node:test').TestContext} t
 * @param {boolean} qa
 */
async function createSkipFixture(t, qa) {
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
    /** Drop `name` into the inbox, run one pass, and return the launch's prompt and `completed` notifications. */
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
      return { prompt: w.prompts().at(-1), detail: completed[0].detail };
    },
  };
}

function assertSkipped(engine, { prompt, detail }) {
  assert.ok(prompt.includes(CLAUSE), `${engine}: the prompt carries no headless-run clause\n${prompt}`);
  assert.equal(detail, DETAIL, `${engine}: completed detail`);
}

function assertNotSkipped(engine, { prompt, detail }) {
  assert.ok(!prompt.includes('This run is a headless launch'), `${engine}: the prompt carries the headless-run clause`);
  assert.ok(!detail.includes('interactive tests skipped'), `${engine}: completed detail is ${detail}`);
}

for (const qa of [true, false]) {
  test(`phases.qa ${qa}: a local task launch, then a user_review launch on the same branch`, async (t) => {
    const f = await createSkipFixture(t, qa);
    if (f === null) return;
    const check = qa ? assertSkipped : assertNotSkipped;

    check('task', await f.launch(`${f.branch}_task_prompt.md`, 'do the thing\n'));
    assert.equal(f.record().engine, 'task');

    const round = await f.launch(`${f.branch}_review.md`, 'fix the button\n');
    check('user_review', round);
    assert.equal(f.record().engine, 'user_review');
    assert.equal(round.prompt.includes(`${CLAUSE}${ROUND_SCOPE}`), qa, round.prompt);
  });

  test(`phases.qa ${qa}: a local docs launch gets neither the clause nor the detail`, async (t) => {
    const f = await createSkipFixture(t, qa);
    if (f === null) return;

    assertNotSkipped('docs', await f.launch(`${f.branch}_docs.md`, '# Docs catalog — feat_x\n'));
    assert.equal(f.record().engine, 'docs');
  });
}
