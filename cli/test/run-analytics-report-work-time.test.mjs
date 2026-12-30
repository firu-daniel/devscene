/**
 * The run's wall time in `cli/templates/scripts/lib/run-analytics-report.jq`, run directly with `jq`
 * over documents each case builds.
 *
 * **The rule this suite exists to enforce: `wall_ms` is the run's working time — the union of its
 * work intervals and its sessions' spans, never a sum — and always equals `active_ms + idle_ms +
 * no_session_ms`; time between two intervals counts nowhere; and a document without
 * `work_intervals` keeps the figures its sessions alone give.** The method is that program's
 * header, `RUN TIME`.
 *
 * Hand-computed values (times are 2026-12-01, UTC; 1 min = 60 000 ms):
 *
 *   PARKS      intervals 10:00–10:45 (45 min), 11:15–12:00 (45), 12:30–13:00 (30): wall 120 min =
 *              7 200 000. One session 10:00–10:30, idle 5 min: active 25 min = 1 500 000, idle
 *              300 000, no session 120 - 30 = 90 min = 5 400 000.
 *   GATE       interval 10:00–11:30. Sessions 10:00–10:20 (idle 2 min) and 11:08–11:30 (idle 3 min),
 *              the gate round 10:20–11:08 between them: wall 90 min = 5 400 000, no session 48 min =
 *              2 880 000, idle 5 min = 300 000, active 18 + 19 = 37 min = 2 220 000.
 *   PAUSE      intervals 10:00–10:30 and 14:00–14:20, each filled by one session with no idle: wall
 *              50 min = 3 000 000, no session 0.
 *   FIX ROUND  intervals 09:00–10:00 and 18:00–18:30. Sessions 09:00–09:50 and 18:05–18:30, no idle:
 *              wall 90 min = 5 400 000, active 75 min = 4 500 000, no session 10 + 5 = 15 min =
 *              900 000.
 *   OVERLAP    interval 10:00–10:30, two sessions over 10:05–10:25, no idle: wall 30 min =
 *              1 800 000, active 20 min = 1 200 000, no session 10 min = 600 000; the summed session
 *              wall is 40 min = 2 400 000.
 *   OUTSIDE    interval 10:00–10:30 filled by one session, and a session 12:00–12:10 outside it:
 *              wall 30 + 10 = 40 min = 2 400 000, no session 0.
 *   NO KEY     sessions 10:00–10:20 and 11:00–11:10: wall, their sum, 30 min = 1 800 000. Sessions
 *              10:00–10:20 and 10:10–10:40: wall, their union, 40 min = 2 400 000. No session 0.
 *   NO SESSION one interval 10:00–10:48: wall and no session 48 min = 2 880 000.
 */

import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { test } from 'node:test';

const PROGRAM = fileURLToPath(new URL('../templates/scripts/lib/run-analytics-report.jq', import.meta.url));

function run(mode, document) {
  return execFileSync('jq', ['-r', '-f', PROGRAM, '--arg', 'mode', mode], {
    input: JSON.stringify(document),
    encoding: 'utf8',
    stdio: ['pipe', 'pipe', 'pipe'],
  });
}

const markdown = (document) => run('markdown', document);
const rollup = (document) => JSON.parse(run('rollup', document)).run;

const at = (hhmm) => `2026-12-01T${hhmm}:00.000Z`;
// The watcher writes its launch events without milliseconds.
const interval = (from, to) => ({ start_at: `2026-12-01T${from}:00Z`, end_at: `2026-12-01T${to}:00Z` });

let nextId = 0;

/** One session over [from, to] whose only idle gap is its first `idleMin` minutes. */
function session(from, to, idleMin = 0) {
  const wall = Date.parse(at(to)) - Date.parse(at(from));
  const idle = idleMin * 60000;
  nextId += 1;
  return {
    session_id: `s${nextId}`,
    kind: 'engine',
    node: null,
    first_at: at(from),
    last_at: at(to),
    complete: true,
    time: {
      wall_ms: wall,
      active_ms: wall - idle,
      idle_ms: idle,
      duration_ms: wall,
      host_suspended_ms: 0,
      idle_threshold_s: 60,
      idle_gaps: idle === 0 ? [] : [{ start_at: at(from), length_ms: idle, context: 'orchestrator', class: 'unknown' }],
    },
    cost: { total_cost_usd: 1 },
    reliability: {},
    requests: { items: [] },
    tools: { by_tool: [], slowest: [], polling: [] },
    subagents: [],
  };
}

/** A schema-4 document; `intervals` undefined leaves the key out. */
function doc(sessions, intervals) {
  const base = { schema: 4, branch: 'feat_x', sessions, rounds: [], gate_logs: [], run: {} };
  return intervals === undefined ? base : { ...base, work_intervals: intervals };
}

/** The four figures, after checking that they add up. */
function figures(document) {
  const { wall_ms, active_ms, idle_ms, no_session_ms } = rollup(document);
  assert.equal(wall_ms, active_ms + idle_ms + no_session_ms, 'the breakdown does not add up');
  return { wall_ms, active_ms, idle_ms, no_session_ms };
}

const PARKS = doc(
  [session('10:00', '10:30', 5)],
  [interval('10:00', '10:45'), interval('11:15', '12:00'), interval('12:30', '13:00')],
);
const GATE = doc([session('10:00', '10:20', 2), session('11:08', '11:30', 3)], [interval('10:00', '11:30')]);

test('two 30-minute parks are left out of the wall time', () => {
  assert.deepEqual(figures(PARKS), { wall_ms: 7200000, active_ms: 1500000, idle_ms: 300000, no_session_ms: 5400000 });
  assert.match(markdown(PARKS), /^\| Wall \| 2h00m \|$/m);
  assert.match(markdown(PARKS), /^\| Span \| 30m 00s \|$/m);
  assert.match(markdown(PARKS), /so Wall can exceed it/);
});

test('a gate round between two sessions is wall time with no session open, not idle time', () => {
  assert.deepEqual(figures(GATE), { wall_ms: 5400000, active_ms: 2220000, idle_ms: 300000, no_session_ms: 2880000 });
});

test('time between two intervals counts nowhere: a pause, and a completed run before a fix round', () => {
  const pause = doc(
    [session('10:00', '10:30'), session('14:00', '14:20')],
    [interval('10:00', '10:30'), interval('14:00', '14:20')],
  );
  assert.deepEqual(figures(pause), { wall_ms: 3000000, active_ms: 3000000, idle_ms: 0, no_session_ms: 0 });
  const fixRound = doc(
    [session('09:00', '09:50'), session('18:05', '18:30')],
    [interval('09:00', '10:00'), interval('18:00', '18:30')],
  );
  assert.deepEqual(figures(fixRound), { wall_ms: 5400000, active_ms: 4500000, idle_ms: 0, no_session_ms: 900000 });
});

test('two sessions over the same twenty minutes count once', () => {
  const overlap = doc([session('10:05', '10:25'), session('10:05', '10:25')], [interval('10:00', '10:30')]);
  assert.deepEqual(figures(overlap), { wall_ms: 1800000, active_ms: 1200000, idle_ms: 0, no_session_ms: 600000 });
  assert.equal(rollup(overlap).session_wall_sum_ms, 2400000);
});

test('a session outside every interval adds its own span', () => {
  const outside = doc([session('10:00', '10:30'), session('12:00', '12:10')], [interval('10:00', '10:30')]);
  assert.deepEqual(figures(outside), { wall_ms: 2400000, active_ms: 2400000, idle_ms: 0, no_session_ms: 0 });
});

test('without work_intervals the wall is the sessions’ sum, or their union where they overlap', () => {
  const apart = [session('10:00', '10:20'), session('11:00', '11:10')];
  assert.deepEqual(figures(doc(apart)), { wall_ms: 1800000, active_ms: 1800000, idle_ms: 0, no_session_ms: 0 });
  assert.deepEqual(rollup(doc(apart, [])), rollup(doc(apart)));
  const overlapping = doc([session('10:00', '10:20'), session('10:10', '10:40')]);
  assert.deepEqual(figures(overlapping), { wall_ms: 2400000, active_ms: 2400000, idle_ms: 0, no_session_ms: 0 });
});

test('the Markdown shows the rolled-up figures and explains what Wall leaves out', () => {
  const text = markdown(GATE);
  assert.match(text, /^\| Wall \| 1h30m \|$/m);
  assert.match(text, /^\| Idle \| 5m 00s \|\n\| No session open \| 48m 00s \|$/m);
  assert.match(text, /less the time it was parked or paused/);
  assert.match(text, /Wall is Active plus Idle plus No session open/);
});

test('intervals without a session give the wall time; neither gives null', () => {
  const launchOnly = doc([], [interval('10:00', '10:48')]);
  const { wall_ms, no_session_ms, active_ms, idle_ms } = rollup(launchOnly);
  assert.deepEqual({ wall_ms, no_session_ms, active_ms, idle_ms }, { wall_ms: 2880000, no_session_ms: 2880000, active_ms: null, idle_ms: null });
  const text = markdown(launchOnly);
  assert.match(text, /^\| Wall \| 48m 00s \|$/m);
  assert.match(text, /^\| Active \| — \|$/m);

  for (const empty of [doc([]), doc([], [])]) {
    const none = rollup(empty);
    assert.equal(none.wall_ms, null);
    assert.equal(none.no_session_ms, null);
  }
});

test('a work_intervals that is not an array is refused in both modes', () => {
  for (const bad of [null, {}, 'x']) {
    for (const mode of ['rollup', 'markdown']) {
      assert.throws(
        () => run(mode, doc([], bad)),
        (err) => /\.work_intervals is not an array/.test(String(err.stderr)),
      );
    }
  }
});
