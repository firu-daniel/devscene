/**
 * The live-log window `autonomous-watcher.sh` → `open_log_terminal` opens, driven through the
 * `.command` stub it writes.
 *
 * **The rule this suite enforces: the window colours only the driver's label at the start of a line,
 * and the log file keeps its plain bytes.**
 *
 * `open` and `pgrep` are shell functions defined after the watcher is sourced, so no window opens.
 * The stub is run under a `tail` that prints the log and ends, because the real `tail -F` never
 * does. Skipped off macOS, the one platform the window exists on.
 */

import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { mkdir, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import test from 'node:test';

import { runBash } from './helpers/fixture.mjs';
import { createWatcherFixture, TICK_TIMEOUT_MS } from './helpers/watcher.mjs';

const MACOS_ONLY = { skip: process.platform === 'darwin' ? false : 'the live-log window is macOS-only' };

const LOG = Buffer.concat([
  Buffer.from('[impl-drive] [A · Task 11 · cli · iter 0] → layer-implementer\n'),
  Buffer.from('[run-drive] hand-off: next done\n'),
  Buffer.from('the agent quotes [impl-drive] mid-line\n'),
  Buffer.from('[other] a bracketed word\n'),
  // A lone continuation byte, which ends a UTF-8 sed with "illegal byte sequence".
  Buffer.from([0x62, 0x61, 0x64, 0x80, 0x0a]),
  Buffer.from('[gates-drive] after the bad byte\n'),
]);

const SHOWN = Buffer.concat([
  Buffer.from('\u001b[1;34m[impl-drive]\u001b[0m [A · Task 11 · cli · iter 0] → layer-implementer\n'),
  Buffer.from('\u001b[1;34m[run-drive]\u001b[0m hand-off: next done\n'),
  Buffer.from('the agent quotes [impl-drive] mid-line\n'),
  Buffer.from('[other] a bracketed word\n'),
  Buffer.from([0x62, 0x61, 0x64, 0x80, 0x0a]),
  Buffer.from('\u001b[1;34m[gates-drive]\u001b[0m after the bad byte\n'),
]);

test('the live-log window colours the driver label and leaves the log plain', MACOS_ONLY, async (t) => {
  const w = await createWatcherFixture(t);
  if (w === null) return;

  const rec = join(w.dir, 'watcher-test');
  const bin = join(rec, 'tail-bin');
  // A space in the path: the stub must still hand `tail` one argument.
  const logPath = join(rec, 'a run.log');
  const openedPath = join(rec, 'opened');
  const shownPath = join(rec, 'shown');
  await mkdir(bin, { recursive: true });
  await writeFile(join(bin, 'tail'), '#!/bin/sh\n[ "$1" = "-F" ] && exec cat "$2"\n', { mode: 0o755 });
  await writeFile(logPath, LOG);

  const script = [
    '. "$1" status >/dev/null',
    'open() { printf "%s" "$3" >"$OPENED"; }',
    'pgrep() { return 1; }',
    'open_log_terminal "$2" "$3"',
    'PATH="$TAIL_BIN:$PATH" LC_ALL=en_US.UTF-8 /bin/zsh -f "$(cat "$OPENED")" >"$SHOWN"',
  ].join('\n');
  const result = await runBash(
    w.dir,
    ['-c', script, '_', w.watcherPath, w.branch, logPath],
    w.watcherEnv({ AUTO_TAIL_TERMINAL: '1', OPENED: openedPath, SHOWN: shownPath, TAIL_BIN: bin }),
    { timeoutMs: TICK_TIMEOUT_MS, signal: t.signal },
  );
  assert.equal(result.status, 0, `${result.stdout}\n${result.stderr}`);

  const shown = readFileSync(shownPath);
  const banner = shown.indexOf(0x0a) + 1;
  assert.match(shown.subarray(0, banner).toString('utf8'), new RegExp(`autonomous run: ${w.branch} `));
  assert.deepEqual(shown.subarray(banner), SHOWN);
  assert.deepEqual(readFileSync(logPath), LOG, 'the log file must keep its plain bytes');
});
