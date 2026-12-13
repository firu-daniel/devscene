/**
 * The written `run-analytics.sh` over the watcher's work-interval file,
 * `<branch>.work-intervals.jsonl` beside the stream, run from the root of a fixture `init` adopted.
 *
 * **The rule these tests exist to enforce: every finished launch reaches `work_intervals` once, with
 * the file's own values, and is never rewritten; a launch lost without a stop ends at its last
 * session or is left out; a launch that left no stream file is still recorded; and nothing about the
 * interval file costs the session records.** How events pair is `lib/run-analytics.jq` → `Mode
 * work_intervals`; which file is read is `run-analytics.sh` → `WORK INTERVALS`.
 *
 * Not covered here: the watcher writing the file (`watcher-work-intervals.test.mjs`), and any run
 * time computed from the intervals, which this script does not do.
 */

import assert from 'node:assert/strict';
import { appendFileSync, chmodSync, existsSync, mkdirSync, readFileSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';

import { createFixture, INIT_SCRIPTS_DIR, readJson, runBash, runCli } from './helpers/fixture.mjs';

const BRANCH = 'feat_x';
const SCRIPT = join(INIT_SCRIPTS_DIR, 'run-analytics.sh');

/** A time as the watcher writes it, whole seconds, and as the stream does, milliseconds. */
const sec = (mmss) => `2026-01-01T00:${mmss}Z`;
const ms = (mmss) => `2026-01-01T00:${mmss}.000Z`;

const start = (mmss) => ({ event: 'start', at: sec(mmss) });
const stop = (mmss) => ({ event: 'stop', at: sec(mmss) });
const interval = (a, z) => ({ start_at: sec(a), end_at: sec(z) });

/** One complete session from `first` to `last`. */
function session(id, first, last) {
  return [
    { type: 'system', subtype: 'init', session_id: id },
    { type: 'user', timestamp: ms(first), message: { role: 'user', content: 'Go.' } },
    { type: 'result', subtype: 'success', timestamp: ms(last), duration_ms: 1000 },
  ];
}

const lines = (entries) => entries.map((e) => `${typeof e === 'string' ? e : JSON.stringify(e)}\n`).join('');

/** An adopted fixture with neither a stream nor an interval file yet. */
async function adopted(t) {
  const fixture = await createFixture({
    files: {
      'package.json': { name: 'fixture-project', private: true, version: '0.0.0', scripts: { test: 'echo test' } },
      'README.md': '# fixture project\n',
    },
  });
  t.after(fixture.cleanup);
  const { dir } = fixture;
  const init = await runCli(dir, ['init']);
  assert.equal(init.status, 0, `init exited ${init.status}\n${init.stdout}\n${init.stderr}`);
  const claudeHome = await mkdtemp(join(tmpdir(), 'run-analytics-intervals-home-'));
  t.after(() => rm(claudeHome, { recursive: true, force: true }));

  const { stateDir } = readJson(join(dir, 'devscene.config.json'));
  mkdirSync(join(dir, stateDir, 'autonomous_logs'), { recursive: true });
  const streamRel = join(stateDir, 'autonomous_logs', `${BRANCH}.stream.jsonl`);
  const streamPath = join(dir, streamRel);
  const intervalsPath = join(dir, stateDir, 'autonomous_logs', `${BRANCH}.work-intervals.jsonl`);
  const outDir = join(dir, stateDir, 'run_analytics', BRANCH);
  const jsonPath = join(outDir, 'run-analytics.json');
  return {
    dir,
    streamRel,
    streamPath,
    intervalsPath,
    outDir,
    jsonPath,
    stream: (events) => appendFileSync(streamPath, lines(events)),
    events: (entries) => appendFileSync(intervalsPath, lines(entries)),
    run: () =>
      runBash(dir, [join(dir, SCRIPT), streamRel, BRANCH], {
        RUN_ANALYTICS_SUSPEND_SOURCE: 'none',
        CLAUDE_CONFIG_DIR: claudeHome,
      }),
    doc: () => readJson(jsonPath),
    bytes: () => [jsonPath, join(outDir, 'run-analytics.md')].map((p) => readFileSync(p, 'utf8')),
  };
}

const output = (r) => `exit ${r.status}\n${r.stdout}\n${r.stderr}`;

/** One call that exits 0, prints exactly `line` and writes nothing to stderr. */
async function expectLine(f, line) {
  const r = await f.run();
  assert.equal(r.status, 0, output(r));
  assert.equal(r.stdout, `${line}\n`, output(r));
  assert.equal(r.stderr, '', output(r));
}

const recorded = (f, n) => expectLine(f, `recorded ${n} session(s) for ${BRANCH}`);

/** One call that exits 1 because the stream is not a readable file, writing no record. */
async function expectNoStream(f) {
  const r = await f.run();
  assert.equal(r.status, 1, output(r));
  assert.ok(r.stderr.includes(`'${f.streamRel}' is not a readable file`), output(r));
  assert.equal(existsSync(f.jsonPath), false);
}

test('finished launches are recorded once, verbatim, and later ones appended', async (t) => {
  const f = await adopted(t);
  f.stream(session('s1', '00:10', '00:50'));
  f.events([start('00:00'), stop('01:00'), start('05:00'), stop('06:00')]);
  await recorded(f, 1);
  const first = [interval('00:00', '01:00'), interval('05:00', '06:00')];
  assert.equal(f.doc().schema, 4);
  assert.deepEqual(f.doc().work_intervals, first);

  const before = f.bytes();
  await expectLine(f, `unchanged: no new session for ${BRANCH}`);
  assert.deepEqual(f.bytes(), before);

  f.events([start('10:00')]);
  await expectLine(f, `unchanged: no new session for ${BRANCH}`);
  assert.deepEqual(f.doc().work_intervals, first, 'an open launch was recorded');

  f.events([stop('11:00')]);
  await recorded(f, 0);
  const all = [...first, interval('10:00', '11:00')];
  assert.deepEqual(f.doc().work_intervals, all);
  assert.equal(f.doc().sessions.length, 1);

  // A later job on a fresh runner: the machine-local file is gone, the record is not.
  rmSync(f.intervalsPath);
  f.stream(session('s2', '12:00', '12:30'));
  await recorded(f, 1);
  assert.deepEqual(f.doc().work_intervals, all);
});

test('a launch lost without a stop ends at its last session, or is left out', async (t) => {
  await t.test('with sessions inside it', async (t2) => {
    const f = await adopted(t2);
    f.stream([...session('s1', '01:00', '02:00'), ...session('s2', '02:30', '03:00'), ...session('s3', '10:10', '11:00')]);
    f.events([start('00:30'), start('10:00'), stop('12:00')]);
    await recorded(f, 3);
    assert.deepEqual(f.doc().work_intervals, [
      { start_at: sec('00:30'), end_at: ms('03:00') },
      interval('10:00', '12:00'),
    ]);
  });

  await t.test('with a session recorded by an earlier call', async (t2) => {
    const f = await adopted(t2);
    f.stream(session('s1', '01:00', '02:00'));
    f.events([start('00:30')]);
    await recorded(f, 1);
    assert.deepEqual(f.doc().work_intervals, []);
    f.events([start('10:00'), stop('12:00')]);
    await recorded(f, 0);
    assert.deepEqual(f.doc().work_intervals, [
      { start_at: sec('00:30'), end_at: ms('02:00') },
      interval('10:00', '12:00'),
    ]);
  });

  await t.test('with no session inside it', async (t2) => {
    const f = await adopted(t2);
    f.stream([...session('s0', '00:00', '00:20'), ...session('s1', '10:00', '11:00')]);
    f.events([start('00:30'), start('10:00'), stop('12:00')]);
    await recorded(f, 2);
    assert.deepEqual(f.doc().work_intervals, [interval('10:00', '12:00')]);
  });
});

test('a repeated stop and unreadable lines are ignored, and a stop before its start is zero length', async (t) => {
  const f = await adopted(t);
  f.stream(session('s1', '00:10', '00:50'));
  f.events([
    stop('00:00'),
    'not json',
    start('00:05'),
    { event: 'pause', at: sec('00:20') },
    { event: 'stop', at: 'yesterday' },
    { event: 'stop' },
    '["stop"]',
    stop('01:00'),
    stop('01:05'),
    start('03:00'),
    stop('02:00'),
    '{"event":"sta',
  ]);
  await recorded(f, 1);
  assert.deepEqual(f.doc().work_intervals, [interval('00:05', '01:00'), interval('03:00', '03:00')]);
});

test('beside a stream with a session, an absent, symlinked or unreadable interval file gives an empty array', async (t) => {
  await t.test('absent', async (t2) => {
    const f = await adopted(t2);
    f.stream(session('s1', '00:10', '00:50'));
    await recorded(f, 1);
    assert.deepEqual(f.doc().work_intervals, []);
  });

  await t.test('a symlink', async (t2) => {
    const f = await adopted(t2);
    f.stream(session('s1', '00:10', '00:50'));
    const target = join(f.dir, 'elsewhere.jsonl');
    writeFileSync(target, lines([start('00:00'), stop('01:00')]));
    symlinkSync(target, f.intervalsPath);
    await recorded(f, 1);
    assert.deepEqual(f.doc().work_intervals, []);
  });

  const asRoot = process.getuid?.() === 0;
  await t.test('unreadable: one stderr line', { skip: asRoot && 'root reads a mode-000 file' }, async (t2) => {
    const f = await adopted(t2);
    f.stream(session('s1', '00:10', '00:50'));
    f.events([start('00:00'), stop('01:00')]);
    chmodSync(f.intervalsPath, 0o000);
    const r = await f.run();
    assert.equal(r.status, 0, output(r));
    assert.equal(r.stdout, `recorded 1 session(s) for ${BRANCH}\n`, output(r));
    assert.match(r.stderr, /^run-analytics: work intervals not read: [^\n]+\n$/);
    assert.deepEqual(f.doc().work_intervals, []);
  });
});

test('a launch that left no stream file is recorded, and no stream file is created', async (t) => {
  await t.test('beside a recorded document', async (t2) => {
    const f = await adopted(t2);
    f.stream(session('s1', '00:10', '00:50'));
    await recorded(f, 1);
    const { sessions } = f.doc();
    rmSync(f.streamPath);
    f.events([start('05:00'), stop('06:00')]);
    await recorded(f, 0);
    assert.deepEqual(f.doc().sessions, sessions);
    assert.deepEqual(f.doc().work_intervals, [interval('05:00', '06:00')]);
    assert.equal(existsSync(f.streamPath), false);
  });

  await t.test('with no document, which a later session extends', async (t2) => {
    const f = await adopted(t2);
    f.events([start('05:00'), stop('06:00')]);
    await recorded(f, 0);
    assert.deepEqual(f.doc().sessions, []);
    assert.deepEqual(f.doc().work_intervals, [interval('05:00', '06:00')]);
    assert.equal(existsSync(f.streamPath), false);

    f.stream(session('s1', '07:10', '07:50'));
    f.events([start('07:00'), stop('08:00')]);
    await recorded(f, 1);
    assert.deepEqual(f.doc().sessions.map((s) => s.session_id), ['s1']);
    assert.deepEqual(f.doc().work_intervals, [interval('05:00', '06:00'), interval('07:00', '08:00')]);
  });
});

test('an empty stream with no document records a finished launch, and nothing for an open one', async (t) => {
  const f = await adopted(t);
  writeFileSync(f.streamPath, '');
  f.events([start('05:00')]);
  await expectLine(f, `no session in ${f.streamRel}`);
  assert.equal(existsSync(f.outDir), false);

  f.events([stop('06:00')]);
  await recorded(f, 0);
  assert.deepEqual(f.doc().sessions, []);
  assert.deepEqual(f.doc().work_intervals, [interval('05:00', '06:00')]);
});

test('a stream path that is missing with no interval file to read, or is not a file, exits 1', async (t) => {
  await t.test('neither file', async (t2) => {
    await expectNoStream(await adopted(t2));
  });

  await t.test('no stream, a symlink in the interval file\'s place', async (t2) => {
    const f = await adopted(t2);
    const target = join(f.dir, 'elsewhere.jsonl');
    writeFileSync(target, lines([start('00:00'), stop('01:00')]));
    symlinkSync(target, f.intervalsPath);
    await expectNoStream(f);
  });

  await t.test('a directory at the stream path beside a valid interval file', async (t2) => {
    const f = await adopted(t2);
    mkdirSync(f.streamPath);
    f.events([start('00:00'), stop('01:00')]);
    await expectNoStream(f);
  });

  await t.test('a dangling symlink at the stream path beside a valid interval file', async (t2) => {
    const f = await adopted(t2);
    symlinkSync(join(f.dir, 'nowhere.jsonl'), f.streamPath);
    f.events([start('00:00'), stop('01:00')]);
    await expectNoStream(f);
  });
});

test('a document without the key is extended, and one whose key is malformed is refused', async (t) => {
  const f = await adopted(t);
  f.stream(session('s1', '00:10', '00:50'));
  await recorded(f, 1);
  const { work_intervals: _none, ...old } = f.doc();
  writeFileSync(f.jsonPath, `${JSON.stringify(old)}\n`);
  f.events([start('00:00'), stop('01:00')]);
  await recorded(f, 0);
  assert.deepEqual(f.doc().sessions, old.sessions);
  assert.deepEqual(f.doc().work_intervals, [interval('00:00', '01:00')]);

  for (const bad of [null, {}, ['x'], [{ start_at: sec('00:00') }], [{ start_at: 1, end_at: sec('01:00') }]]) {
    const text = `${JSON.stringify({ ...old, work_intervals: bad })}\n`;
    writeFileSync(f.jsonPath, text);
    const r = await f.run();
    assert.equal(r.status, 1, output(r));
    assert.ok(r.stderr.includes('run-analytics document; left untouched'), output(r));
    assert.equal(readFileSync(f.jsonPath, 'utf8'), text);
  }
});
