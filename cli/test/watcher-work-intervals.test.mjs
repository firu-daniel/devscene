/**
 * The written watcher's work-intervals file (`autonomous-watcher.sh` → `record_work_event`, called
 * twice in `spawn_engine`'s launch subshell, around the run driver), driven by real passes of the
 * `init`-written watcher. Each launch is the stand-in driver's (`helpers/watcher.mjs`, choice 11), its
 * session the case's stub.
 *
 * **The rule this suite enforces: every launch that ends by itself appends exactly one `start` and
 * then one `stop` to `<branch>.work-intervals.jsonl`, the `stop` before the analytics step runs, so
 * a parked, paused or completed run's file ends in `stop`; and a failed append changes neither the
 * run's status nor its notifications.**
 *
 * Only the events and their order are asserted, never a duration. Not covered here: a launch the
 * watcher kills, which writes no `stop` of its own, and the driver's share of an interval, which is
 * `watcher-planning-driver.test.mjs`'s.
 */

import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { chmod, mkdir, rm, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import test from 'node:test';

import { INIT_SCRIPTS_DIR, runGit } from './helpers/fixture.mjs';
import { createWatcherFixture } from './helpers/watcher.mjs';

const STATE_DIR = 'devscene';
const INTERVALS = `${STATE_DIR}/autonomous_logs/feat_x.work-intervals.jsonl`;
const IDENTITY = ['-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid'];
const UTC_SECONDS = /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$/;
const LINE = /^\{"event":"(?:start|stop)","at":"[^"]+"\}$/;
const ONE = ['start', 'stop'];
const TWO = [...ONE, ...ONE];

const intervalsPath = (f) => join(f.dir, INTERVALS);

/** The file's lines, parsed, each first held to the compact one-object form. */
function intervals(f) {
  const text = existsSync(intervalsPath(f)) ? readFileSync(intervalsPath(f), 'utf8') : '';
  return text
    .split('\n')
    .filter(Boolean)
    .map((line) => {
      assert.match(line, LINE);
      return JSON.parse(line);
    });
}

const events = (f) => intervals(f).map((entry) => entry.event);

/**
 * A watcher fixture adopted on `origin`'s default branch, so an inbox drop launches in a clone.
 * The bootstrap commands are dropped from the configuration: no case here needs them.
 */
async function adoptedFixture(t) {
  const w = await createWatcherFixture(t, { driver: true });
  if (w === null) return null;
  const copy = `${w.dir}-${w.branch}`;
  t.after(() => rm(copy, { recursive: true, force: true }));

  const configPath = join(w.dir, 'devscene.config.json');
  const config = JSON.parse(readFileSync(configPath, 'utf8'));
  delete config.commands.depInstall;
  delete config.commands.build;
  await writeFile(configPath, `${JSON.stringify(config, null, 2)}\n`, 'utf8');
  await writeFile(join(w.dir, '.git', 'info', 'exclude'), '/watcher-test/\n', { flag: 'a' });
  await runGit(w.dir, ['add', '-A']);
  await runGit(w.dir, [...IDENTITY, 'commit', '--quiet', '--no-verify', '-m', 'fixture: adopt the harness']);
  await runGit(w.dir, ['push', '--quiet', '--force', '--no-verify', 'origin', `HEAD:refs/heads/${config.defaultBranch}`]);

  return {
    ...w,
    copy,
    drop: (name, body) => writeFile(join(w.dir, STATE_DIR, 'autonomous_inbox', name), body, 'utf8'),
    pass: () => w.tick({ PUSH_RETRY_DELAY_SECS: '0' }),
  };
}

/** A `paused` record and a RESUME, so the next pass launches one session in place. */
async function armPauseResume(f) {
  await f.seedRecord({ status: 'paused' });
  await writeFile(join(f.dir, STATE_DIR, 'RESUME'), '', 'utf8');
}

/** Launch one session that honors a pause, and check the file ends in `stop` while it is paused. */
async function pauseOnce(f) {
  await armPauseResume(f);
  await f.setStub(`: > ${STATE_DIR}/PAUSE_ACK`);
  await f.tick();
  assert.equal(f.record().status, 'paused', f.watcherLog());
  assert.equal(f.launches().length, 1, f.watcherLog());
  assert.deepEqual(events(f), ONE);
  await f.setStub(':');
}

test('a first launch leaves one start and one stop, stamped in UTC, and a review launch after it adds a second pair', async (t) => {
  const f = await adoptedFixture(t);
  if (f === null) return;
  await f.drop('feat_x_task_prompt.md', 'do it\n');
  await f.pass();

  assert.equal(f.launches().length, 1, f.watcherLog());
  assert.equal(f.record().status, 'completed', f.watcherLog());
  const first = intervals(f);
  assert.deepEqual(first.map((entry) => entry.event), ONE);
  for (const { at } of first) assert.match(at, UTC_SECONDS);

  await f.drop('feat_x_review.md', 'fix the button\n');
  await f.pass();

  assert.equal(f.launches().length, 2, f.watcherLog());
  assert.equal(f.record().engine, 'user_review', f.watcherLog());
  assert.deepEqual(events(f), TWO);
  assert.deepEqual(intervals(f).slice(0, 2), first, 'the first interval was rewritten');
});

test('a run that parks ends its interval, and the answered resume opens a second one', async (t) => {
  const f = await adoptedFixture(t);
  if (f === null) return;
  const clar = `${STATE_DIR}/clarifications/${f.branch}`;
  await f.setStub(`mkdir -p ${clar}\nprintf 'q\\n' > ${clar}/question_1.md`);
  await f.drop('feat_x_task_prompt.md', 'do it\n');
  await f.pass();
  assert.equal(f.record().status, 'parked', f.watcherLog());
  assert.deepEqual(events(f), ONE);

  await f.setStub(':');
  await f.pass();
  assert.equal(f.launches().length, 1, 'an unanswered park was resumed');
  assert.deepEqual(events(f), ONE);

  await writeFile(join(f.copy, clar, 'answer_1.md'), 'a\n', 'utf8');
  await f.pass();
  assert.equal(f.launches().length, 2, f.watcherLog());
  assert.deepEqual(events(f), TWO);
});

test('a run paused by hand ends its interval, and its RESUME opens a second one', async (t) => {
  const f = await createWatcherFixture(t, { driver: true });
  if (f === null) return;
  await pauseOnce(f);

  await writeFile(join(f.dir, STATE_DIR, 'RESUME'), '', 'utf8');
  await f.tick();
  assert.equal(f.launches().length, 2, f.watcherLog());
  assert.deepEqual(events(f), TWO);
});

test('a run paused by the usage gate ends its interval, and the resume the gate triggers opens a second one', async (t) => {
  const f = await createWatcherFixture(t, { driver: true });
  if (f === null) return;
  await pauseOnce(f);

  // The gate's own tags, with a reset time already past: its next pass drops the RESUME.
  await f.seedRecord({ status: 'paused', paused_by: 'usage', usage_resume_at: '1' });
  await f.tick({ USAGE_CHECK_ENABLED: '1', USAGE_CHECK_INTERVAL_SECS: '0' });
  assert.equal(existsSync(join(f.dir, STATE_DIR, 'RESUME')), true, f.watcherLog());
  assert.equal(f.launches().length, 1, f.watcherLog());
  assert.deepEqual(events(f), ONE);

  await f.tick();
  assert.equal(f.launches().length, 2, f.watcherLog());
  assert.deepEqual(events(f), TWO);
});

test('the stop is already written when run-analytics.sh runs', async (t) => {
  const f = await createWatcherFixture(t, { driver: true });
  if (f === null) return;
  const copied = join(f.dir, 'watcher-test', 'intervals-at-analytics.jsonl');
  const script = join(f.dir, INIT_SCRIPTS_DIR, 'run-analytics.sh');
  await writeFile(script, `#!/usr/bin/env bash\ncp "\${1%.stream.jsonl}.work-intervals.jsonl" '${copied}'\n`, 'utf8');
  await chmod(script, 0o755);

  await armPauseResume(f);
  await f.tick();

  assert.equal(f.launches().length, 1, f.watcherLog());
  assert.equal(existsSync(copied), true, f.watcherLog());
  assert.equal(readFileSync(copied, 'utf8'), readFileSync(intervalsPath(f), 'utf8'));
  assert.deepEqual(events(f), ONE);
});

test('an intervals file that cannot be appended to costs one watcher-log line per event and changes no outcome', async (t) => {
  const outcome = async (blocked) => {
    const f = await createWatcherFixture(t, { driver: true });
    if (f === null) return null;
    if (blocked) await mkdir(intervalsPath(f));
    await armPauseResume(f);
    const pass = await f.tick();
    assert.equal(f.launches().length, 1, f.watcherLog());
    return {
      result: {
        status: f.record().status,
        pauseReason: f.record().pause_reason,
        // The two fixtures live in different directories, which a detail may name.
        notifications: f.notifications().map((n) => ({ ...n, detail: n.detail.replaceAll(f.dir, '<dir>') })),
      },
      path: intervalsPath(f),
      stdout: pass.stdout,
      failures: f.watcherLog().split('\n').filter((line) => line.includes('work intervals: could not append')),
    };
  };
  const undisturbed = await outcome(false);
  if (undisturbed === null) return;
  const blocked = await outcome(true);

  assert.deepEqual(undisturbed.failures, []);
  assert.deepEqual(blocked.result, undisturbed.result);
  assert.equal(blocked.failures.length, 2, blocked.failures.join('\n'));
  for (const [at, event] of ONE.entries()) {
    assert.ok(blocked.failures[at].includes(`the '${event}' of 'feat_x' to ${blocked.path}`), blocked.failures[at]);
  }
  assert.equal(blocked.stdout.includes('work intervals:'), false, blocked.stdout);
});
