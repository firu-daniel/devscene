/**
 * The local watcher's half of the headless interactive-test skip — `autonomous-watcher.sh` →
 * `headless_qa_skipped`, read for the run driver's arguments and by `classify_run_exit`'s
 * `completed` notification — driven by inbox drops through one `tick` each, outside job mode.
 *
 * **The rule this suite enforces: a local watcher launch, outside job mode, with `phases.qa` `true`
 * passes the driver `--remote-skipped qa` for the `task` and `user_review` engines and gives the
 * run's one `completed` notification the headless-skip detail; the `docs` engine gets neither; with
 * `phases.qa` `false`, no engine gets either.**
 *
 * Deliberately not covered: the job half (`JOB_MODE=1`) is `cli/test/watcher-remote-job.test.mjs`'s,
 * and what the driver does with the flag is the flow host's own suite's. Each launch is the stand-in
 * driver's (`helpers/watcher.mjs`, choice 11), which records the arguments it was called with.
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

const SKIP_FLAG = '--remote-skipped';
const DETAIL =
  'ready for review; interactive tests skipped (headless run): run /devscene:branch-qa-test feat_x from a terminal session';

/**
 * A watcher fixture with `phases.qa` set to `qa` and `phases.docs` to `docs`, adopted and pushed to
 * its `origin` so the watcher's working-copy cut has the harness to clone. The main checkout and the
 * run copy both have the configuration: a docs launch takes the driver only with `phases.docs` on.
 *
 * @param {import('node:test').TestContext} t
 * @param {boolean} qa
 * @param {{ docs?: boolean }} [options]
 */
async function createSkipFixture(t, qa, { docs = false } = {}) {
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
    /**
     * Drop `name` into the inbox, run one pass that launches `engine`, and return the driver's own
     * arguments, before the `--` that opens the agent CLI's, and the `completed` detail.
     */
    async launch(engine, name, body) {
      const launches = w.launches().length;
      const notifications = w.notifications().length;
      await writeFile(join(w.dir, INBOX, name), body, 'utf8');
      await w.tick();
      const log = `${JSON.stringify(w.notifications())}\n${w.watcherLog()}`;
      assert.equal(w.launches().length, launches + 1, `${name} was not launched once\n${log}`);
      const launch = w.launches().at(-1);
      assert.equal(launch.engine, engine, log);
      assert.equal(w.record().engine, engine, log);
      assert.equal(w.record().status, 'completed', log);
      const completed = w.notifications().slice(notifications).filter((n) => n.event === 'completed');
      assert.equal(completed.length, 1, `${name}: not one completed notification\n${log}`);
      const end = launch.argv.indexOf('--');
      assert.notEqual(end, -1, `${engine}: no \`--\` in the driver's arguments: ${launch.argv.join(' ')}`);
      return { args: launch.argv.slice(0, end), detail: completed[0].detail };
    },
  };
}

function assertSkipped(engine, { args, detail }) {
  const at = args.indexOf(SKIP_FLAG);
  assert.notEqual(at, -1, `${engine}: the driver was not passed ${SKIP_FLAG}: ${args.join(' ')}`);
  assert.equal(args[at + 1], 'qa', `${engine}: ${SKIP_FLAG}'s value`);
  assert.equal(detail, DETAIL, `${engine}: completed detail`);
}

function assertNotSkipped(engine, { args, detail }) {
  assert.ok(!args.includes(SKIP_FLAG), `${engine}: the driver was passed ${SKIP_FLAG}: ${args.join(' ')}`);
  assert.ok(!detail.includes('interactive tests skipped'), `${engine}: completed detail is ${detail}`);
}

for (const qa of [true, false]) {
  test(`phases.qa ${qa}: a local task launch, then a user_review launch on the same branch`, async (t) => {
    const f = await createSkipFixture(t, qa);
    if (f === null) return;
    const check = qa ? assertSkipped : assertNotSkipped;

    check('task', await f.launch('task', `${f.branch}_task_prompt.md`, 'do the thing\n'));
    check('user_review', await f.launch('user_review', `${f.branch}_review.md`, 'fix the button\n'));
  });

  test(`phases.qa ${qa}: a local docs launch gets neither the flag nor the detail`, async (t) => {
    const f = await createSkipFixture(t, qa, { docs: true });
    if (f === null) return;

    assertNotSkipped('docs', await f.launch('docs', `${f.branch}_docs.md`, '# Docs catalog — feat_x\n'));
  });
}
