/**
 * The slowest sub-agent of `cli/templates/scripts/lib/run-analytics-report.jq`, run directly with
 * `jq` over documents each case builds.
 *
 * **The rule this suite exists to enforce: the slowest sub-agent is the longest agent the run used,
 * whether the run driver started it or a session dispatched it, and never the engine session.**
 *
 * Every case checks both `.run.slowest_subagent` and the Markdown row. Each run is one
 * `execFileSync` with a fixed argument vector, the document on stdin.
 */

import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { test } from 'node:test';

const PROGRAM = fileURLToPath(new URL('../templates/scripts/lib/run-analytics-report.jq', import.meta.url));
const DRIVER_STARTED = 'agent started by the run driver';

function run(mode, doc) {
  return execFileSync('jq', ['-r', '-f', PROGRAM, '--arg', 'mode', mode], {
    input: JSON.stringify(doc),
    encoding: 'utf8',
    stdio: ['pipe', 'pipe', 'pipe'],
  });
}

function session(wallMs, extra = {}) {
  return {
    session_id: 's',
    first_at: null,
    last_at: null,
    complete: true,
    time: { wall_ms: wallMs, idle_threshold_s: 60 },
    cost: {},
    reliability: {},
    requests: { items: [] },
    tools: { by_tool: [], slowest: [], polling: [] },
    subagents: [],
    ...extra,
  };
}

const engine = (wallMs, subagents = []) => session(wallMs, { kind: 'engine', node: null, subagents });
const node = (name, wallMs, extra = {}) => session(wallMs, { kind: 'planning_node', node: name, ...extra });
const agent = (type, description, durationMs) => ({ type, description, duration_ms: durationMs });

function check(sessions, expected, cell) {
  const doc = {
    schema: 4,
    branch: 'feat_x',
    sessions: sessions.map((s, i) => ({ ...s, session_id: `s${i + 1}` })),
    rounds: [],
    gate_logs: [],
    run: {},
  };
  assert.deepEqual(JSON.parse(run('rollup', doc)).run.slowest_subagent, expected);
  const rows = run('markdown', doc).split('\n').filter((l) => l.startsWith('| Slowest sub-agent |'));
  assert.deepEqual(rows, [`| Slowest sub-agent | ${cell} |`]);
}

test('a driver-started agent longer than every dispatched one is named by its node', () => {
  check(
    [engine(60000, [agent('devscene:layer-reviewer', 'Review task 1', 37800)]), node('18-implement', 580636)],
    { type: '18-implement', description: DRIVER_STARTED, duration_ms: 580636, session: 2 },
    '18-implement — agent started by the run driver — 9m 40s (session 2)',
  );
});

test('a dispatched agent longer than every driver-started one keeps its own type and description', () => {
  check(
    [node('18-implement', 580636), engine(60000, [agent('devscene:layer-reviewer', 'Review task 1', 600000)])],
    { type: 'devscene:layer-reviewer', description: 'Review task 1', duration_ms: 600000, session: 2 },
    'devscene:layer-reviewer — Review task 1 — 10m 00s (session 2)',
  );
});

test('neither an engine session nor a session without a kind is named, however long', () => {
  check(
    [engine(9000000), session(8000000), node('3-review', 120000)],
    { type: '3-review', description: DRIVER_STARTED, duration_ms: 120000, session: 3 },
    '3-review — agent started by the run driver — 2m 00s (session 3)',
  );
});

test('an agent dispatched inside a driver-started session is a candidate', () => {
  check(
    [node('4-plan', 60000, { subagents: [agent('Explore', 'Read the tree', 90000)] })],
    { type: 'Explore', description: 'Read the tree', duration_ms: 90000, session: 1 },
    'Explore — Read the tree — 1m 30s (session 1)',
  );
});

test('a tie goes to the first candidate, a session before the agents it dispatched', () => {
  check(
    [
      node('4-plan', 60000, { subagents: [agent('Explore', 'Read the tree', 60000)] }),
      node('5-review', 60000),
    ],
    { type: '4-plan', description: DRIVER_STARTED, duration_ms: 60000, session: 1 },
    '4-plan — agent started by the run driver — 1m 00s (session 1)',
  );
});

test('an incomplete driver-started agent is a candidate, and one without a length is not', () => {
  check(
    [node('6-implement', 60000), node('7-implement', 120000, { complete: false }), node('8-implement', null)],
    { type: '7-implement', description: DRIVER_STARTED, duration_ms: 120000, session: 2 },
    '7-implement — agent started by the run driver — 2m 00s (session 2)',
  );
});

test('a run with an engine session and no agent names none', () => {
  check([engine(9000000)], null, '—');
});
