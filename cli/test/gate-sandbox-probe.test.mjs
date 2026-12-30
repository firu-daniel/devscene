/**
 * The run library's gate-sandbox probe — `hr_gate_sandbox_probe_var` in
 * `cli/templates/scripts/lib/harness-run-lib.sh`.
 *
 * **The rule this suite enforces: the gate sandbox follows the host kind, and any host the library
 * cannot place answers `none`.** `none` is the answer on which the gate launcher refuses, so a
 * WSL1, unsupported or unreadable host must never answer `bwrap` or `seatbelt`.
 *
 * Each case copies the library into its own throwaway directory under `os.tmpdir()`, sources it
 * from there in one `bash` process with a `uname` stub first on `PATH`, prints the status and
 * `HR_GATE_SANDBOX`, and removes the directory in process. The host's own `uname` is never
 * consulted.
 */

import assert from 'node:assert/strict';
import { chmod, copyFile, mkdir, mkdtemp, realpath, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';

import { PACKAGE_ROOT, runBash } from './helpers/fixture.mjs';

const LIB_TEMPLATE = join(PACKAGE_ROOT, 'templates', 'scripts', 'lib', 'harness-run-lib.sh');

const UNAME_STUB =
  '#!/bin/sh\n[ "${STUB_UNAME_FAIL-}" = 1 ] && exit 1\ncase "$1" in -s) echo "$STUB_UNAME_S" ;; -r) echo "$STUB_UNAME_R" ;; esac\n';

/** Source a fresh copy of the library with the `uname` stub first on `PATH`, run the probe, return its output. */
async function probe(t, env) {
  const root = await realpath(await mkdtemp(join(tmpdir(), 'gate-sandbox-probe-')));
  t.after(() => rm(root, { recursive: true, force: true }));
  const lib = join(root, 'harness-run-lib.sh');
  await copyFile(LIB_TEMPLATE, lib);
  const stubs = join(root, 'stubs');
  await mkdir(stubs);
  await writeFile(join(stubs, 'uname'), UNAME_STUB);
  await chmod(join(stubs, 'uname'), 0o755);
  return runBash(
    root,
    ['-c', '. "$1" || exit 99; PATH="$2:$PATH"; HR_GATE_SANDBOX=stale; hr_gate_sandbox_probe_var; printf "%s|%s\\n" "$?" "$HR_GATE_SANDBOX"', '_', lib, stubs],
    env,
  );
}

const CASES = [
  ['Darwin', { STUB_UNAME_S: 'Darwin', STUB_UNAME_R: '24.6.0' }, 'seatbelt'],
  ['Linux, generic kernel', { STUB_UNAME_S: 'Linux', STUB_UNAME_R: '6.8.0-45-generic' }, 'bwrap'],
  ['Linux, WSL2 kernel', { STUB_UNAME_S: 'Linux', STUB_UNAME_R: '5.15.153.1-microsoft-standard-WSL2' }, 'bwrap'],
  ['Linux, WSL1 kernel', { STUB_UNAME_S: 'Linux', STUB_UNAME_R: '4.4.0-19041-Microsoft' }, 'none'],
  ['FreeBSD', { STUB_UNAME_S: 'FreeBSD', STUB_UNAME_R: '14.1-RELEASE' }, 'none'],
  ['failing uname', { STUB_UNAME_S: 'Darwin', STUB_UNAME_R: '24.6.0', STUB_UNAME_FAIL: '1' }, 'none'],
];

for (const [label, env, expected] of CASES) {
  test(`hr_gate_sandbox_probe_var answers ${expected} on ${label}, with status 0`, async (t) => {
    const r = await probe(t, env);
    assert.equal(r.stderr, '', `${label}: ${r.stderr}`);
    assert.equal(r.stdout.trim(), `0|${expected}`, label);
  });
}
