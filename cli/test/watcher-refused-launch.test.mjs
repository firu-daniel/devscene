/**
 * A local launch the written watcher refused because its run driver could not start, and the way back:
 * whole passes that break what the driver needs, launch, repair it and resume.
 *
 * **The rule this suite enforces: a refused launch is started again by a `RESUME` written in its run
 * copy after the refusal, and by nothing else, as the launch that was refused — a fresh launch from
 * its beginning, a park resume with its answered pair still in place, a pause resume over the ledger
 * it had — and until then no drop on its branch changes its record.** A resume before the repair is
 * refused again and can be repeated; the kill switch and the cap defer it with the marker kept; a run
 * that failed for any other reason, and a GitHub run, are never started.
 *
 * The driver is `helpers/watcher.mjs`'s stand-in (choice 11). It is broken by moving its console
 * script out of the planted environment, which `hr_flow_host_missing` then reports, except in the
 * docs case, where `phases.docs` is what is off. The stand-in shows no difference between the three
 * kinds of resume in its arguments, so one case records what `spawn_engine` is called with instead.
 *
 * Not covered here: each cause and its remedy (`watcher-planning-driver.test.mjs`), and the cleanup
 * sweep that keeps a refused run's copy (`cleanup-run-copies.test.mjs`).
 */

import assert from 'node:assert/strict';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { mkdir, rename, rm, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import test from 'node:test';

import { INIT_SCRIPTS_DIR, runBash, runGit } from './helpers/fixture.mjs';
import { createWatcherFixture } from './helpers/watcher.mjs';

const STATE_DIR = 'devscene';
const BRANCH = 'feat_x';
const INBOX = `${STATE_DIR}/autonomous_inbox`;
const LEDGER = `${STATE_DIR}/flow_progress/${BRANCH}_progress.md`;
const RESUME_HINT = `; once that is done, run /devscene:branch-resume ${BRANCH}`;
const AUTHOR = ['-c', 'user.name=Harness Fixture', '-c', 'user.email=fixture@example.invalid'];

/** A task ledger whose planning is finished and whose later entries are open. */
const OPEN_LEDGER = [
  `# Flow progress — ${BRANCH}   (engine: task)`,
  '',
  '## Run mode',
  '- skipped: none',
  '',
  ...['P1', 'P2', 'P3'].map((id) => `- [x] ${`${id}.`.padEnd(8)} label for ${id}`),
  ...['A', 'A1.5g', 'A1.5f', 'A2g', 'A2f', 'Bg', 'Bm', 'C', 'C2g', 'C2m', 'C2f', 'E', 'G', 'Dd', 'Ds', 'Do', 'Dc', 'D'].map(
    (id) => `- [ ] ${`${id}.`.padEnd(8)} label for ${id}`,
  ),
  '',
].join('\n');

/**
 * A watcher fixture on the stand-in driver, whose record names the main checkout as its run copy
 * until a drop cuts a clone. `adopt` commits the harness and pushes it to `origin`'s default branch,
 * so that a drop can be given a clone of it.
 *
 * @param {import('node:test').TestContext} t
 * @param {{ adopt?: boolean }} [options]
 */
async function refusedFixture(t, { adopt = false } = {}) {
  const w = await createWatcherFixture(t, { branch: BRANCH, driver: true });
  if (w === null) return null;
  t.after(() => rm(`${w.dir}-${BRANCH}`, { recursive: true, force: true }));

  if (adopt) {
    const configPath = join(w.dir, 'devscene.config.json');
    const config = JSON.parse(readFileSync(configPath, 'utf8'));
    delete config.commands.depInstall;
    delete config.commands.build;
    config.phases = { ...config.phases, qa: false, docs: false };
    await writeFile(configPath, `${JSON.stringify(config, null, 2)}\n`, 'utf8');
    await runGit(w.dir, ['add', '-A']);
    await runGit(w.dir, ['commit', '--quiet', '--no-verify', '-m', 'fixture: adopt the harness']);
    await runGit(w.dir, ['push', '--quiet', '--force', '--no-verify', 'origin', `HEAD:refs/heads/${config.defaultBranch}`]);
  }

  const environment = join(w.dir, INIT_SCRIPTS_DIR, 'python', '.venv');
  const script = join(environment, 'bin', 'devscene-run-driver');
  const resumePath = () => join(w.record().worktree, STATE_DIR, 'RESUME');
  return {
    ...w,
    /** The reason owed while the driver's console script is missing. */
    missing: `the flow host cannot run devscene-run-driver (${environment} has no devscene-run-driver): run bash ${w.dir}/${INIT_SCRIPTS_DIR}/flow-host-provision.sh outside the sandbox`,
    breakDriver: () => rename(script, `${script}.away`),
    repairDriver: () => rename(`${script}.away`, script),
    drop: (name, body) => writeFile(join(w.dir, INBOX, name), body, 'utf8'),
    resume: () => writeFile(resumePath(), '', 'utf8'),
    resumePending: () => existsSync(resumePath()),
    /** The subjects of the run branch's commits, newest first, read in the run copy. */
    subjects: async () => (await runGit(w.record().worktree, ['log', '--format=%s'])).stdout.trimEnd().split('\n'),
    events: (event) => w.notifications().filter((n) => n.event === event && n.branch === BRANCH),
    show: () => `${JSON.stringify(w.notifications(), null, 1)}\n${JSON.stringify(w.record())}\n${w.watcherLog()}`,
  };
}

/** The `count`th refusal is the last thing that happened: `reason` recorded and notified, no RESUME left. */
function assertRefused(f, reason, { count = 1, launches = 0 } = {}) {
  assert.equal(f.launches().length, launches, f.show());
  const record = f.record();
  assert.equal(record.status, 'failed', f.show());
  assert.equal(record.pid, '', f.show());
  assert.equal(record.launch_refused, reason, f.show());
  const failed = f.events('failed');
  assert.equal(failed.length, count, f.show());
  assert.equal(failed.at(-1).detail, `not launched: ${reason}${RESUME_HINT}`);
  assert.equal(f.resumePending(), false, f.show());
}

/** A resume that started the run: one more launch, of `engine`, and nothing left of the refusal. */
function assertStarted(f, engine, { launches = 1 } = {}) {
  assert.equal(f.launches().length, launches, f.show());
  assert.equal(f.launches().at(-1).engine, engine, f.show());
  assert.equal(f.record().launch_refused, '', f.show());
  assert.equal(f.resumePending(), false, f.show());
  assert.equal(f.events('resumed').at(-1)?.detail, 'after a refused launch', f.show());
}

test('a fresh task drop: refused, then started from its beginning by a RESUME after the repair', async (t) => {
  const f = await refusedFixture(t, { adopt: true });
  if (f === null) return;
  await f.breakDriver();
  await f.drop(`${BRANCH}_task_prompt.md`, 'do the thing\n');
  await f.tick();
  assertRefused(f, f.missing);
  assert.notEqual(f.record().worktree, f.dir, f.show());
  assert.equal(f.record().resume_kind, '', f.show());
  const subjects = await f.subjects();
  assert.deepEqual(subjects.slice(0, 2), [`chore: add task prompt for ${BRANCH}`, 'fixture: adopt the harness']);

  // The repair alone starts nothing.
  await f.repairDriver();
  await f.tick();
  assertRefused(f, f.missing);

  await f.resume();
  await f.tick();
  assertStarted(f, 'task');
  // With no ledger, a zero exit is `completed` only for a first launch.
  assert.equal(f.record().status, 'completed', f.show());
  assert.deepEqual(await f.subjects(), subjects, 'the resume or the refusal added a commit');
});

test('a fresh review drop: refused with no commit, then started from its beginning', async (t) => {
  const f = await refusedFixture(t, { adopt: true });
  if (f === null) return;
  await f.drop(`${BRANCH}_task_prompt.md`, 'do the thing\n');
  await f.tick();
  assert.equal(f.record().status, 'completed', f.show());
  const subjects = await f.subjects();

  await f.breakDriver();
  await f.drop(`${BRANCH}_review.md`, 'fix the button\n');
  await f.tick();
  assertRefused(f, f.missing, { launches: 1 });
  assert.deepEqual(await f.subjects(), subjects, 'the refused launch added a commit');

  await f.repairDriver();
  await f.resume();
  await f.tick();
  assertStarted(f, 'user_review', { launches: 2 });
  assert.equal(f.record().status, 'completed', f.show());
  assert.equal(readFileSync(join(f.record().worktree, STATE_DIR, 'user_reviews', `${BRANCH}_review.md`), 'utf8'), 'fix the button\n');
});

test('a fresh docs drop with phases.docs off on the default branch: refused until both files have it on', async (t) => {
  const f = await refusedFixture(t, { adopt: true });
  if (f === null) return;
  const mainConfig = join(f.dir, 'devscene.config.json');
  const seenMain = join(f.dir, 'watcher-test', 'seen-main.json');
  const seenCopy = join(f.dir, 'watcher-test', 'seen-copy.json');
  await f.setStub(`cp '${mainConfig}' '${seenMain}'\ncp devscene.config.json '${seenCopy}'`);
  const docsOn = (path) => JSON.parse(readFileSync(path, 'utf8')).phases.docs;
  const turnOn = async (path) => {
    const config = JSON.parse(readFileSync(path, 'utf8'));
    config.phases.docs = true;
    await writeFile(path, `${JSON.stringify(config, null, 2)}\n`, 'utf8');
  };

  await f.drop(`${BRANCH}_docs.md`, `# Docs catalog — ${BRANCH}\n`);
  await f.tick();
  const copy = f.record().worktree;
  const copyConfig = join(copy, 'devscene.config.json');
  assertRefused(
    f,
    `phases.docs is not true in '${mainConfig}' or in '${copyConfig}': set it to true in both, and commit the second change on the run's branch '${BRANCH}'`,
  );

  await turnOn(mainConfig);
  await f.resume();
  await f.tick();
  assertRefused(
    f,
    `phases.docs is not true in '${copyConfig}': set it to true there and commit the change on the run's branch '${BRANCH}'`,
    { count: 2 },
  );

  await turnOn(copyConfig);
  await runGit(copy, [...AUTHOR, 'commit', '--quiet', '--no-verify', '-m', 'turn docs on', '--', 'devscene.config.json']);
  await f.resume();
  await f.tick();
  assertStarted(f, 'docs');
  assert.equal(docsOn(seenMain), true, 'phases.docs was off in the main checkout when the driver ran');
  assert.equal(docsOn(seenCopy), true, 'phases.docs was off in the run copy when the driver ran');
  assert.equal(f.record().status, 'completed', f.show());
});

test('an answered park: the pair waits at the top level, is archived after the run, and a new question is progress', async (t) => {
  const f = await refusedFixture(t);
  if (f === null) return;
  await f.writeQuestion(1, '## Q1\n');
  await f.writeAnswer(1, 'a1\n');
  await f.seedRecord({ park_loop_cycles: '1' });
  // From before the refusal, so it must not start the run in the same pass.
  await f.resume();
  await f.breakDriver();
  const tip = await f.subjects();
  await f.tick();
  assertRefused(f, f.missing);
  assert.deepEqual(await f.topLevel(), ['answer_1.md', 'question_1.md']);
  assert.deepEqual(await f.archived(), []);
  assert.equal(f.record().resume_kind, 'answer', f.show());
  assert.equal(f.record().resumed_for_index, '1', f.show());
  assert.deepEqual(await f.subjects(), tip, 'the refused launch added a commit');

  await f.setStub('printf "## Q2\\n" > "$CLAR/question_2.md"');
  await f.repairDriver();
  await f.resume();
  await f.tick();
  assertStarted(f, 'task');
  assert.deepEqual(f.launches()[0].topLevel, ['answer_1.md', 'question_1.md']);
  assert.deepEqual(await f.archived(), ['answer_1.md', 'question_1.md']);
  assert.deepEqual(await f.topLevel(), ['question_2.md']);
  assert.equal(f.record().status, 'parked', f.show());
  assert.equal(String(f.record().park_loop_cycles), '0', f.show());
});

test('a paused run: resumed as a pause resume over the ledger it had', async (t) => {
  const f = await refusedFixture(t);
  if (f === null) return;
  await mkdir(join(f.dir, STATE_DIR, 'flow_progress'), { recursive: true });
  await writeFile(join(f.dir, LEDGER), OPEN_LEDGER, 'utf8');
  const seen = join(f.dir, 'watcher-test', 'seen-ledger.md');
  await f.setStub(`cp '${LEDGER}' '${seen}'`);
  await f.seedRecord({ status: 'paused', pause_reason: 'unfinished', pause_note_stale: '1' });
  await f.breakDriver();
  await f.resume();
  const tip = await f.subjects();
  await f.tick();
  assertRefused(f, f.missing);
  assert.equal(f.record().resume_kind, 'pause', f.show());
  assert.equal(f.record().pause_note_stale, '1', f.show());
  assert.deepEqual(await f.subjects(), tip, 'the refused launch added a commit');

  await f.repairDriver();
  for (const name of ['PAUSE', 'PAUSE_ACK']) await writeFile(join(f.dir, STATE_DIR, name), '', 'utf8');
  await f.resume();
  await f.tick();
  assertStarted(f, 'task');
  assert.equal(readFileSync(seen, 'utf8'), OPEN_LEDGER);
  assert.equal(readFileSync(join(f.dir, LEDGER), 'utf8'), OPEN_LEDGER);
  for (const name of ['PAUSE', 'PAUSE_ACK']) assert.equal(existsSync(join(f.dir, STATE_DIR, name)), false, name);
  assert.equal(f.record().pause_reason, 'unfinished', f.show());
});

for (const [kind, fields, expected] of [
  ['answer', { resume_kind: 'answer', resumed_for_index: '1 2' }, ['1 2', '']],
  ['pause', { resume_kind: 'pause', resumed_for_index: '1' }, ['', '1']],
  ['fresh', { resume_kind: '' }, ['', '']],
]) {
  test(`a refused ${kind} launch: spawn_engine is given that launch's arguments, and resume_kind is kept`, async (t) => {
    const f = await refusedFixture(t);
    if (f === null) return;
    await f.seedRecord({ status: 'failed', launch_refused: 'the driver could not start', ...fields });
    await f.resume();
    const seen = join(f.dir, 'watcher-test', 'spawn-args');
    const script = `. "$1" status >/dev/null\nseen="$2"\nspawn_engine() { printf '%s\\n' "\${4-}" "\${5-}" > "$seen"; }\nresume_paused_runs`;
    const result = await runBash(f.dir, ['-c', script, '_', f.watcherPath, seen], f.watcherEnv(), { signal: t.signal });
    assert.equal(result.status, 0, `${result.stdout}\n${result.stderr}`);
    assert.equal(readFileSync(seen, 'utf8'), `${expected.join('\n')}\n`, f.show());
    assert.equal(f.record().resume_kind, fields.resume_kind);
    assert.equal(f.record().status, 'running');
  });
}

test('a resume before the repair: refused once more with the same message, and still resumable', async (t) => {
  const f = await refusedFixture(t);
  if (f === null) return;
  await f.seedRecord({ status: 'failed', launch_refused: f.missing, resume_kind: 'pause' });
  await f.breakDriver();
  await f.resume();
  await f.tick();
  assertRefused(f, f.missing);
  await f.resume();
  await f.tick();
  assertRefused(f, f.missing, { count: 2 });
  assert.equal(f.events('failed')[0].detail, f.events('failed')[1].detail);
  assert.equal(f.record().resume_kind, 'pause', f.show());

  await f.repairDriver();
  await f.resume();
  await f.tick();
  assertStarted(f, 'task');
});

test('the kill switch and the cap: the resume waits and the marker stays', async (t) => {
  const f = await refusedFixture(t);
  if (f === null) return;
  await f.seedRecord({ status: 'failed', launch_refused: f.missing, resume_kind: '' });
  await f.resume();
  const before = f.record();
  const stop = join(f.dir, STATE_DIR, 'AUTONOMOUS_STOP');

  await writeFile(stop, '', 'utf8');
  await f.tick();
  await rm(stop);
  assert.deepEqual(f.record(), before, f.show());
  assert.equal(f.resumePending(), true);

  await f.tick({ MAX_PARALLEL_RUNS: '0' });
  assert.deepEqual(f.record(), before, f.show());
  assert.equal(f.resumePending(), true);
  assert.deepEqual(f.launches(), []);

  await f.tick();
  assertStarted(f, 'task');
});

for (const [name, fields] of [
  ['a failed record without launch_refused', {}],
  ['a failed record whose launch_refused is empty', { launch_refused: '' }],
  ['a GitHub record', { launch_refused: 'the driver could not start', execution: 'github-actions' }],
]) {
  test(`${name}, with a RESUME in its copy: nothing starts`, async (t) => {
    const f = await refusedFixture(t);
    if (f === null) return;
    await f.seedRecord({ status: 'failed', ...fields });
    await f.resume();
    const before = f.record();
    await f.tick();
    assert.deepEqual(f.launches(), [], f.show());
    assert.deepEqual(f.record(), before, f.show());
    assert.deepEqual(f.notifications(), [], f.show());
  });
}

for (const name of [`${BRANCH}_task_prompt.md`, `${BRANCH}_review.md`, `${BRANCH}_docs.md`]) {
  test(`a drop of ${name} on a refused run: rejected, the record unchanged`, async (t) => {
    const f = await refusedFixture(t);
    if (f === null) return;
    await f.seedRecord({ status: 'failed', launch_refused: f.missing, resume_kind: 'answer', resumed_for_index: '1' });
    const before = f.record();
    await f.drop(name, 'another drop\n');
    await f.tick();
    assert.deepEqual(f.launches(), [], f.show());
    assert.deepEqual(f.record(), before, f.show());
    const failed = f.events('failed');
    assert.equal(failed.length, 1, f.show());
    assert.ok(failed[0].detail.includes(f.missing), failed[0].detail);
    assert.ok(failed[0].detail.includes(`/devscene:branch-resume ${BRANCH}`), failed[0].detail);
    const archived = readdirSync(join(f.dir, INBOX, '.processed')).filter((n) => n.startsWith('rejected_') && n.endsWith(name));
    assert.equal(archived.length, 1, f.show());
    assert.equal(existsSync(join(f.dir, INBOX, name)), false);
  });
}
