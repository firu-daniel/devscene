/**
 * `launch-sandboxed-gates.sh` — the Run gates launcher, driven as the main checkout's `init`-written
 * copy against a fixture, with a recording `bwrap` stub and a recording `sandbox-exec` stub first on
 * `PATH`.
 *
 * **The rule these tests exist to enforce: the launcher's answers, its `bwrap` argument vector and its
 * Seatbelt profile are its contract.** It answers `in-session` (exit 4) with the base profile's
 * sandbox off on every host, and refuses a host with neither bubblewrap nor Seatbelt; every refusal is
 * one stderr line and exit 2 with nothing on stdout, and starts nothing past the preflight; a live
 * label is `pending` with no supervisor; a started run on either arm is `pending` and is collected by
 * the target's own `run-test-suite.sh --wait`. The Seatbelt profile is compared line by line, in
 * order, against one built here from the contract's fixed lines and the fixture's own paths and
 * profiles, each credential path predicted as the launcher's `[ -e ]` and `hr_canonical_path_nogit`
 * answer it: a path a sandbox around this suite refuses (the macOS Run gates round's own Seatbelt
 * profile denies the real home's credential paths) gets no rule, and a canonical form that cannot be
 * resolved gets none (case (sb6)). The `bwrap` vector predicts each credential path, and its canonical
 * form, as the launcher's `[ -d ]` / `[ -f ]` answer it, so a refused path is absent on that arm too; the gate runs under `sandbox-exec` with the credential names unset and a private `TMPDIR`
 * that is gone once the supervisor exits. On both arms, without `setsid`, the supervisor leads its
 * own process group, and a `TERM` to that group runs the supervisor's trap, which cleans up. No case
 * requires a process or group to be gone, and no case reads the process table. The vector, compared element by element
 * against one built here from the profile with `jq`, carries no `--share-net`, and the target's own
 * command runs only as the vector's command — the gate stub records whether `bwrap` ran it. The
 * supervisor sweeps every placeholder the stub leaves on the host, a `.git` leaf's included, and
 * nothing else under the fixture changes but the lane files. Until that sweep a `scripts/.git`
 * leftover stands, and the worker and the `--wait` collector place their root past it (F15,
 * `hr_script_root`); case (t) shows a job-mode run reaching its verdict so. A clone
 * whose `run_profile` only the sandbox probe's `sp__render` wrote is launched (case (r)), and a
 * status-less control-clone record does not refuse job mode (case (s)). A linked worktree is refused at
 * the target check, a recorded `run_profile` notwithstanding (case (u)). Case (c) hides `bwrap` by
 * shadowing its `PATH` directory, never by dropping it, because `bash` may share it (F12).
 * The launcher has no stop form: `--stop` is refused as bad usage and starts nothing (case (v)), and
 * ending a round on PAUSE is the run driver's best-effort attempt (`host/gate_round.py`).
 * A case that launches again first waits for the stub's exit marker, and on the `bwrap` arm for the
 * sweep, then removes the marker, which persists between launches (case (x), `launchClone`).
 *
 * Not covered, because no suite can show it: whether the detached supervisor outlives a sandboxed
 * Bash call on Linux. That is the GS1 row's measurement. The stub emulates bubblewrap's placeholder
 * at a `--ro-bind /dev/null <p>` mount point ({@link BWRAP_STUB}) and honours `--unsetenv` and
 * `--chdir`; it applies no namespace, mount or `--setenv`, and that emulation is not measured. Every
 * case's `PATH` puts the runner-git shim first (`helpers/runner-git-shim.mjs`), so the worker and the
 * collector meet the runner's git, which dies on either placeholder shape. No case applies a real
 * Seatbelt profile: the `sandbox-exec` stub ({@link SANDBOX_EXEC_STUB}) records the profile and runs
 * its command unconfined, so whether the profile holds is `docs/sandbox-verification.md` §11's rows,
 * by hand. Nor can a case reproduce the refused-path outcome, where `existsSync` and `[ -e ]` disagree,
 * without one: only a Run gates round under the macOS Seatbelt launcher shows it, and
 * `docs/sandbox-verification.md` §5 F18 records the measurement. The supervisor's `args` in the process-group cases are not read: only the `setsid` stub
 * records them, in case (g).
 *
 * The host answer is `hr_gate_sandbox_probe_var` redefined at the end of the fixture's installed
 * library, as `watcher-placeholder-host.test.mjs` overrides its own probe; one case leaves the real
 * probe in place under a `uname` stub. The library's `HR_TEST_RUN_STALE_SECONDS`
 * is redefined there too, as {@link STALE_BOUND_S}: the launcher's start window and `--wait`'s
 * staleness are ceilings under `helpers/timing.mjs`'s rule, and at a fixed 30 s they failed
 * launched-run cases at random under full-suite load. `HOME` and `XDG_STATE_HOME` are
 * case-owned; nothing reaches the network or starts a session. Runs the compiled `dist/cli.js`.
 */

import assert from 'node:assert/strict';
import { accessSync, constants, existsSync, lstatSync, readFileSync, realpathSync, statSync } from 'node:fs';
import { appendFile, chmod, mkdir, mkdtemp, readdir, realpath, rm, symlink, utimes, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { delimiter, join } from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';
import test from 'node:test';

import { createFixture, PACKAGE_ROOT, runBash, runCli, runGit, snapshotTree, WORKSPACE_ROOT } from './helpers/fixture.mjs';
import { installRunnerGitShim } from './helpers/runner-git-shim.mjs';
import { scaleBound } from './helpers/timing.mjs';

/** The sandbox probe's own libraries, from this checkout: case (r) writes a clone record through `sp__render`. */
const PROBE_LIB = join(WORKSPACE_ROOT, 'scripts', 'lib', 'sandbox-probe');
const RENDER_STUB = join(PACKAGE_ROOT, 'test', 'fixtures', 'sandbox-probe', 'render-watcher-stub.sh');

const STATE_DIR = 'devscene';
const SCRIPTS = 'scripts';
const LAUNCHER = `${SCRIPTS}/launch-sandboxed-gates.sh`;
const RUNNER = `${SCRIPTS}/run-test-suite.sh`;
const LIB = `${SCRIPTS}/lib/harness-run-lib.sh`;
const BASE_PROFILE = '.claude/settings.autonomous.json';
const BRANCH = 'feat_gates';
const LABEL = 'gates_round_1';
const LANE = `${STATE_DIR}/test_run_logs/${BRANCH}`;
const CLONE_BRANCH = 'feat_clone';

const RUN_TIMEOUT_MS = scaleBound(90_000);
const POLL_LIMIT = scaleBound(600);
/** The library's `HR_TEST_RUN_STALE_SECONDS` (30), scaled by the same multiplier as {@link RUN_TIMEOUT_MS} so it stays a third of it. */
const STALE_BOUND_S = scaleBound(30);

/**
 * `commands.test`: records whether `bwrap` or `sandbox-exec` ran it, what it saw of the worker
 * marker, its `TMPDIR`, and `<name>=<value or unset>` for each name in `STUB_ENV_NAMES`, under
 * `$STUB_OUT`. With `STUB_GATE_HOLD` set it writes `gate-held` and blocks until that path exists.
 */
const GATE_STUB = [
  '#!/usr/bin/env bash',
  'printf "ran\\n" >> "$STUB_OUT/gate-runs.txt"',
  'printf "%s\\n" "${STUB_IN_BWRAP-outside}" >> "$STUB_OUT/gate-in-bwrap.txt"',
  'printf "%s\\n" "${STUB_IN_SBX-outside}" >> "$STUB_OUT/gate-in-sbx.txt"',
  'printf "%s\\n" "${TMPDIR-unset}" >> "$STUB_OUT/gate-tmpdir.txt"',
  'for n in ${STUB_ENV_NAMES-}; do printf "%s=%s\\n" "$n" "$(printenv "$n" || echo unset)"; done >> "$STUB_OUT/gate-env.txt"',
  'printf "%s\\n" "${RUN_TEST_SUITE_WORKER-unset}" >> "$STUB_OUT/gate-worker.txt"',
  'if [ -n "${STUB_GATE_HOLD-}" ]; then',
  '  : > "$STUB_OUT/gate-held"',
  '  while [ ! -e "$STUB_GATE_HOLD" ]; do sleep 0.1; done',
  'fi',
  'exit "${STUB_EXIT:-0}"',
  '',
].join('\n');

/**
 * The `bwrap` stub. The preflight (last word `true`, no `--`) answers `STUB_BWRAP_PREFLIGHT_RC` with
 * `STUB_BWRAP_PREFLIGHT_ERR` on stderr; `STUB_BWRAP_BOOM` exits 1 at once with that line. Otherwise
 * it records its argv, honours `--unsetenv` and `--chdir`, and runs the words after `--`. Each absent
 * `--ro-bind /dev/null <p>` is a link to `/dev/null` while the command runs — the device the
 * sandbox shows there, on which the runner's git dies (round 14) — and the 0-byte 0444 file
 * bubblewrap leaves on the host once it exits, a `.git` leaf included. That leftover stays until the
 * supervisor's sweep; the unsandboxed `--wait` collector places its root past it (F15,
 * `hr_script_root`). A `TERM` is deferred until the command returns, then leaves the same 0444
 * files and exits 143, as bubblewrap's mount points stay on the host when it is stopped. Each call
 * appends `bwrap preflight` or `bwrap run` to `calls.txt`; a run writes `$PPID`, the supervisor, to
 * `supervisor-pid`.
 */
const BWRAP_STUB = [
  '#!/usr/bin/env bash',
  'termed=',
  "trap 'termed=1' TERM",
  'args=("$@")',
  'n=${#args[@]}',
  'has_sep=0; for a in "${args[@]}"; do [ "$a" = -- ] && has_sep=1; done',
  'if [ "$has_sep" = 0 ] && [ "${args[n-1]-}" = true ]; then',
  '  printf "bwrap preflight\\n" >> "$STUB_OUT/calls.txt"',
  '  [ -z "${STUB_BWRAP_PREFLIGHT_ERR-}" ] || printf "%s\\n" "$STUB_BWRAP_PREFLIGHT_ERR" >&2',
  '  exit "${STUB_BWRAP_PREFLIGHT_RC:-0}"',
  'fi',
  'if [ -n "${STUB_BWRAP_BOOM-}" ]; then printf "%s\\n" "$STUB_BWRAP_BOOM" >&2; exit 1; fi',
  'printf "bwrap run\\n" >> "$STUB_OUT/calls.txt"',
  'printf "%s\\n" "$PPID" > "$STUB_OUT/supervisor-pid"',
  'printf "%s\\n" "$@" >> "$STUB_RECORD"',
  'made=()',
  'i=0',
  'while [ "$i" -lt "$n" ]; do',
  '  case "${args[i]}" in',
  '    --) i=$((i + 1)); break ;;',
  '    --ro-bind)',
  '      if [ "${args[i+1]}" = /dev/null ] && [ ! -e "${args[i+2]}" ] && [ ! -L "${args[i+2]}" ]; then',
  '        ln -s /dev/null "${args[i+2]}" && made+=("${args[i+2]}") && printf "%s\\n" "${args[i+2]}" >> "$STUB_PLACEHOLDERS"',
  '      fi',
  '      i=$((i + 3)) ;;',
  '    --bind | --setenv) i=$((i + 3)) ;;',
  '    --unsetenv) unset "${args[i+1]}"; i=$((i + 2)) ;;',
  '    --chdir) cd "${args[i+1]}" || exit 97; i=$((i + 2)) ;;',
  '    --dev | --proc | --tmpfs) i=$((i + 2)) ;;',
  '    *) i=$((i + 1)) ;;',
  '  esac',
  'done',
  'STUB_IN_BWRAP=1 "${args[@]:i}"',
  'status=$?',
  'for p in ${made[@]+"${made[@]}"}; do rm -f "$p"; : > "$p"; chmod 444 "$p"; done',
  ': > "$STUB_OUT/bwrap-exited"',
  '[ -z "$termed" ] || exit 143',
  'exit "$status"',
  '',
].join('\n');

/**
 * The `sandbox-exec` stub. The preflight (`-p <profile> /usr/bin/true`) appends `sandbox-exec
 * preflight` to `calls.txt` and answers `STUB_SBX_PREFLIGHT_RC` with `STUB_SBX_PREFLIGHT_ERR` on
 * stderr. Otherwise it appends `sandbox-exec run`, writes the profile to `sbx-profile.txt`, its argv —
 * the profile as `<profile>` — to `$STUB_RECORD`, its working directory to `sbx-cwd.txt` and `$PPID`,
 * the supervisor, to `supervisor-pid`, then runs the words after the profile with `STUB_IN_SBX=1`,
 * applying no profile. A `TERM` is deferred until they return, then it exits 143.
 */
const SANDBOX_EXEC_STUB = [
  '#!/usr/bin/env bash',
  'termed=',
  "trap 'termed=1' TERM",
  'if [ "$#" = 3 ] && [ "$1" = -p ] && [ "$3" = /usr/bin/true ]; then',
  '  printf "sandbox-exec preflight\\n" >> "$STUB_OUT/calls.txt"',
  '  [ -z "${STUB_SBX_PREFLIGHT_ERR-}" ] || printf "%s\\n" "$STUB_SBX_PREFLIGHT_ERR" >&2',
  '  exit "${STUB_SBX_PREFLIGHT_RC:-0}"',
  'fi',
  '[ "${1-}" = -p ] && [ "$#" -ge 3 ] || { printf "sandbox-exec stub: unexpected argv\\n" >&2; exit 96; }',
  'printf "sandbox-exec run\\n" >> "$STUB_OUT/calls.txt"',
  'printf "%s\\n" "$2" > "$STUB_OUT/sbx-profile.txt"',
  'printf "%s\\n" "$1" "<profile>" "${@:3}" >> "$STUB_RECORD"',
  'printf "%s\\n" "$PWD" > "$STUB_OUT/sbx-cwd.txt"',
  'printf "%s\\n" "$PPID" > "$STUB_OUT/supervisor-pid"',
  'shift 2',
  'STUB_IN_SBX=1 "$@"',
  'status=$?',
  ': > "$STUB_OUT/sbx-exited"',
  '[ -z "$termed" ] || exit 143',
  'exit "$status"',
  '',
].join('\n');

/** `uname` answering a Darwin host, so the library's real gate-sandbox probe answers `seatbelt`. */
const DARWIN_UNAME_STUB = '#!/bin/sh\ncase "$1" in -r) echo 24.6.0 ;; *) echo Darwin ;; esac\n';

/** The Seatbelt profile's device-node line, restated from the contract, never read off the launcher. */
const SBX_DEVICE_LINE =
  '(allow file-write* (literal "/dev/null") (literal "/dev/zero") (literal "/dev/tty") (literal "/dev/dtracehelper") (literal "/dev/stdout") (literal "/dev/stderr") (subpath "/dev/fd"))';

/** `setsid`: records its argv, then runs it in place. */
const SETSID_STUB = '#!/usr/bin/env bash\nprintf "%s\\n" "$*" >> "$STUB_OUT/setsid.txt"\nexec "$@"\n';

const output = (r) => `status ${r.status}\n--stdout--\n${r.stdout}\n--stderr--\n${r.stderr}`;

/** True when `path` exists or is a symbolic link. */
function present(path) {
  try {
    lstatSync(path);
    return true;
  } catch {
    return false;
  }
}

const lines = (path) => (existsSync(path) ? readFileSync(path, 'utf8').split('\n').filter((l) => l !== '') : []);

/** True when `dir` holds an executable `name`. */
function executableIn(dir, name) {
  try {
    accessSync(join(dir, name), constants.X_OK);
    return true;
  } catch {
    return false;
  }
}

/**
 * `path` with each directory holding an executable one of `names` replaced, at its position, by a
 * shadow under `scratch` linking every other entry of it: `bash` may share that directory (F12).
 */
async function pathHiding(path, scratch, names) {
  const dirs = path.split(delimiter);
  for (const [i, dir] of dirs.entries()) {
    if (dir === '' || !names.some((name) => executableIn(dir, name))) continue;
    const shadow = join(scratch, `path-${i}`);
    await mkdir(shadow, { recursive: true });
    for (const entry of await readdir(dir)) {
      if (!names.includes(entry)) await symlink(join(dir, entry), join(shadow, entry));
    }
    dirs[i] = shadow;
  }
  return dirs.join(delimiter);
}

/**
 * An adopted fixture on {@link BRANCH}, committed, its library's gate-sandbox probe answering `arm`
 * — or, with `probe: false`, left as shipped; and a case root beside it holding `home/` (with
 * `.ssh/config` and `.netrc`), `state/`, `bin/` (the runner-git shim, the `bwrap` and `sandbox-exec`
 * stubs, with `setsid` its stub and with `darwin` the {@link DARWIN_UNAME_STUB}) and `out/` (every
 * record). Each name in `hide` is shadowed out of the host `PATH`, as `bwrap` is without `bwrap` and
 * `sandbox-exec` without `sandboxExec`.
 *
 * @param {import('node:test').TestContext} t
 * @param {{ arm?: 'bwrap' | 'seatbelt' | 'none', probe?: boolean, bwrap?: boolean, sandboxExec?: boolean,
 *   setsid?: boolean, darwin?: boolean, hide?: string[] }} [options]
 */
async function launcherFixture(
  t,
  { arm = 'bwrap', probe = true, bwrap = true, sandboxExec = true, setsid = false, darwin = false, hide = [] } = {},
) {
  const fixture = await createFixture({
    files: {
      'package.json': { name: 'fixture-project', private: true, version: '0.0.0' },
      'devscene.config.json': {
        version: 1,
        defaultBranch: 'main',
        stateDir: STATE_DIR,
        scriptsDir: SCRIPTS,
        layers: [{ name: 'general', path: '.', conventions: '.claude/context/conventions.md' }],
        commands: { typecheck: '<none>', test: 'bash stub.sh' },
      },
      'stub.sh': GATE_STUB,
    },
  });
  const { dir } = fixture;
  const root = await realpath(await mkdtemp(join(tmpdir(), 'launch-gates-')));
  const home = join(root, 'home');
  const bin = join(root, 'bin');
  const out = join(root, 'out');
  const state = join(root, 'state');
  const clones = [];
  t.after(async () => {
    // A supervisor still running (a failed case) writes into the fixture: release a held gate
    // (`STUB_GATE_HOLD`) and let it finish first.
    await writeFile(join(out, 'release'), '');
    for (const lane of [join(dir, LANE), ...clones.map((c) => join(c, STATE_DIR, 'test_run_logs', CLONE_BRANCH))]) {
      for (let i = 0; i < POLL_LIMIT && present(join(lane, `${LABEL}.running`)); i += 1) await delay(100);
    }
    await delay(300);
    for (const clone of clones) await rm(clone, { recursive: true, force: true });
    await rm(root, { recursive: true, force: true });
    await fixture.cleanup();
  });

  await mkdir(join(home, '.ssh'), { recursive: true });
  await writeFile(join(home, '.ssh', 'config'), 'Host fixture\n');
  await writeFile(join(home, '.netrc'), 'machine fixture.invalid\n');
  await mkdir(bin);
  await mkdir(out);
  await mkdir(state);
  await installRunnerGitShim(bin);
  if (bwrap) await writeFile(join(bin, 'bwrap'), BWRAP_STUB, { mode: 0o755 });
  if (sandboxExec) await writeFile(join(bin, 'sandbox-exec'), SANDBOX_EXEC_STUB, { mode: 0o755 });
  if (setsid) await writeFile(join(bin, 'setsid'), SETSID_STUB, { mode: 0o755 });
  if (darwin) await writeFile(join(bin, 'uname'), DARWIN_UNAME_STUB, { mode: 0o755 });

  const init = await runCli(dir, ['init']);
  assert.equal(init.status, 0, output(init));
  await runGit(dir, ['checkout', '--quiet', '-b', BRANCH]);
  await runGit(dir, ['add', '-A']);
  await runGit(dir, ['commit', '--quiet', '--no-verify', '--allow-empty', '-m', 'fixture: adopt the harness']);
  /** Redefine the gate-sandbox probe at the end of the installed library: the last definition wins. */
  const setArm = (answer) => appendFile(join(dir, LIB), `\nhr_gate_sandbox_probe_var() {\n  HR_GATE_SANDBOX=${answer}\n  return 0\n}\n`);
  if (probe) await setArm(arm);
  await appendFile(join(dir, LIB), `\nHR_TEST_RUN_STALE_SECONDS=${STALE_BOUND_S}\n`);

  const hostPath = process.env.PATH ?? '';
  const hidden = [...(bwrap ? [] : ['bwrap']), ...(sandboxExec ? [] : ['sandbox-exec']), ...hide];
  const path = `${bin}${delimiter}${hidden.length === 0 ? hostPath : await pathHiding(hostPath, join(root, 'path'), hidden)}`;
  const env = (extra = {}) => ({
    HOME: home,
    XDG_STATE_HOME: state,
    PATH: path,
    STUB_OUT: out,
    STUB_RECORD: join(out, 'argv.txt'),
    STUB_PLACEHOLDERS: join(out, 'placeholders.txt'),
    RUN_TEST_SUITE_WORKER: LABEL,
    ...extra,
  });
  const bounded = { timeoutMs: RUN_TIMEOUT_MS, signal: t.signal };

  return {
    dir,
    root,
    home,
    out,
    state,
    clones,
    env,
    setArm,
    record: join(out, 'argv.txt'),
    /** The marker the arm's stub writes once its command has returned. */
    exited: join(out, (probe ? arm === 'seatbelt' : darwin) ? 'sbx-exited' : 'bwrap-exited'),
    placeholders: () => lines(join(out, 'placeholders.txt')),
    gateRuns: () => lines(join(out, 'gate-runs.txt')),
    /** Every call either sandbox stub took, in order: `<stub> preflight` or `<stub> run`. */
    calls: () => lines(join(out, 'calls.txt')),
    /** The main checkout's launcher, issued from the case root. */
    launch: (args, extra = {}) => runBash(root, [join(dir, LAUNCHER), ...args], env(extra), bounded),
    /** `bash <target>/<scriptsDir>/run-test-suite.sh --wait <label>`, repeated while it prints `pending`. */
    async collect(target, label = LABEL) {
      for (let i = 0; i < POLL_LIMIT; i += 1) {
        const r = await runBash(target, [join(target, RUNNER), '--wait', label], env({ RUN_TEST_SUITE_WAIT_SLICE: '1' }), bounded);
        if (r.stdout !== 'pending\n') return r;
      }
      assert.fail('--wait never left pending');
    },
    /** Wait until `pred` holds — the supervisor's sweep runs after `bwrap` exits. */
    async until(pred, what) {
      for (let i = 0; i < POLL_LIMIT; i += 1) {
        if (pred()) return;
        await delay(100);
      }
      assert.fail(`timed out waiting for ${what}`);
    },
    /** Read `jq`'s answer for `filter` over `file`, one value per line. */
    async jq(filter, file) {
      const r = await runBash(root, ['-c', 'jq -r "$1" "$2"', '_', filter, file], {}, bounded);
      assert.equal(r.status, 0, output(r));
      return r.stdout.split('\n').filter((l) => l !== '');
    },
    async lib(fn, ...args) {
      return this.libWith({}, fn, ...args);
    },
    /** {@link lib} under `env(extra)`. */
    async libWith(extra, fn, ...args) {
      const r = await runBash(root, ['-c', `. "$1"; shift; ${fn}`, '_', join(dir, LIB), ...args], env(extra), bounded);
      assert.equal(r.status, 0, output(r));
      return r.stdout.trim();
    },
    /** Write `.runs[<branch>].run_profile` in the main checkout's run registry. */
    async recordProfile(branch, value) {
      await this.lib('hr_registry_set "$1" "$2" run_profile "$3"', join(dir, STATE_DIR, 'autonomous_logs', 'registry.json'), branch, value);
    },
  };
}

/**
 * The passwd home the launcher also masks, as it reads it: `getent`'s sixth field, else — with `dscl`
 * set — the value after `NFSHomeDirectory: ` in `dscl . -read /Users/<id -un> NFSHomeDirectory`.
 * Empty where `getent` does not answer, or, with `dscl` set, where neither answers.
 */
async function passwdHome(f, { dscl = false } = {}) {
  const bounded = { timeoutMs: RUN_TIMEOUT_MS };
  const r = await runBash(f.root, ['-c', 'getent passwd "$(id -u)" 2>/dev/null | cut -d: -f6'], {}, bounded);
  const fromGetent = r.stdout.trim();
  if (fromGetent !== '' || !dscl) return fromGetent;
  const d = await runBash(f.root, ['-c', 'dscl . -read /Users/"$(id -un)" NFSHomeDirectory 2>/dev/null'], {}, bounded);
  if (d.status !== 0) return '';
  return d.stdout.replace(/^NFSHomeDirectory:\s*/, '').split('\n')[0].trim();
}

/** What bash's `[ -e p ]` answers: `stat(2)`, following links, succeeds; any error, a refusal included, is false. */
function statable(p) {
  try {
    statSync(p);
    return true;
  } catch {
    return false;
  }
}

/** True when `p` is a directory, following links; false where it cannot be stated. */
function isDir(p) {
  try {
    return statSync(p).isDirectory();
  } catch {
    return false;
  }
}

/** True when `p` is a regular file, following links; false where it cannot be stated. */
function isFile(p) {
  try {
    return statSync(p).isFile();
  } catch {
    return false;
  }
}

/** What `cd -P -- dir && pwd -P` prints: `dir` resolved, or `null` where it cannot be searched or resolved. */
function resolvedDir(dir) {
  try {
    accessSync(dir, constants.X_OK);
    return realpathSync(dir);
  } catch {
    return null;
  }
}

/**
 * An absolute path made canonical without requiring it to exist — its canonical form as
 * `hr_canonical_path_nogit` prints it, or `null` where that function returns 1: a directory resolves
 * whole; any other path is normalized, and its deepest existing directory ancestor resolved under the rest.
 */
function canonicalAnyway(p) {
  if (isDir(p)) return resolvedDir(p);
  const segs = [];
  for (const seg of p.split('/')) {
    if (seg === '' || seg === '.') continue;
    if (seg === '..') segs.pop();
    else segs.push(seg);
  }
  let head = `/${segs.join('/')}`;
  let tail = '';
  while (!isDir(head)) {
    const cut = head.lastIndexOf('/');
    tail = `${head.slice(cut)}${tail}`;
    head = head.slice(0, cut) || '/';
  }
  head = resolvedDir(head);
  if (head === null) return null;
  return `${head === '/' ? '' : head}${tail}` || '/';
}

/**
 * The Seatbelt profile the launcher must hand `sandbox-exec` for `target`, one rule per element, in
 * the contract's order: the fixed lines and {@link SBX_DEVICE_LINE} as literals; `<tmpdir>`; each
 * exact `profile` denyWrite entry under the target, canonical parent and literal leaf; the built-in
 * protected paths, `.claude` and `.git`; and each base-profile credential path for which `[ -e ]`
 * holds now (a path a sandbox around this suite refuses is absent, as it is to the launcher), then its
 * canonical form where it can be resolved and differs — a `~/` entry under `home`, then under the passwd home
 * ({@link passwdHome} with `dscl`) where that is absolute, not `/`, and differs.
 */
async function expectedSeatbeltProfile(f, target, profile, tmpdir, { home = f.home } = {}) {
  const base = join(f.dir, BASE_PROFILE);
  const v = ['(version 1)', '(allow default)', '(deny network*)', '(allow network* (local ip "localhost:*"))',
    '(allow network* (remote ip "localhost:*"))', '(deny file-write*)', `(allow file-write* (subpath "${target}"))`,
    `(allow file-write* (subpath "${tmpdir}"))`, SBX_DEVICE_LINE];
  const denyWrite = (p) => `(deny file-write* (subpath "${p}"))`;
  for (let p of await f.jq('.sandbox.filesystem.denyWrite[] | strings', profile)) {
    if (!p.startsWith('/') || p.includes('*')) continue;
    while (p !== '/' && p.endsWith('/')) p = p.slice(0, -1);
    const leaf = p.slice(p.lastIndexOf('/') + 1);
    let c;
    if (['', '.', '..'].includes(leaf)) c = canonicalAnyway(p);
    else {
      const parent = canonicalAnyway(`${p.slice(0, p.lastIndexOf('/'))}/`);
      c = parent === null ? null : `${parent.replace(/\/$/, '')}/${leaf}`;
    }
    if (c === null) continue;
    if (c.startsWith(`${target}/`) && c.length > target.length + 1) v.push(denyWrite(c));
  }
  for (const rel of ['.bash_profile', '.bashrc', '.gitconfig', '.gitmodules', '.idea', '.profile', '.ripgreprc', '.vscode',
    '.zprofile', '.zshrc', '.claude', '.git']) {
    v.push(denyWrite(join(target, rel)));
  }
  const homes = [];
  const first = home.endsWith('/') ? home.slice(0, -1) : home;
  if (first.startsWith('/') && first.length > 0) homes.push(first);
  const other = (await passwdHome(f, { dscl: true })).replace(/\/$/, '');
  if (other.startsWith('/') && other.length > 0 && other !== first) homes.push(other);
  for (const p of await f.jq('.sandbox.credentials.files[]? | objects | .path | strings', base)) {
    const paths = p.startsWith('~/') && p.length > 2 ? homes.map((h) => `${h}/${p.slice(2)}`) : p.startsWith('/') ? [p] : [];
    for (const q of paths) {
      if (!statable(q)) continue;
      v.push(`(deny file-read* (subpath "${q}"))`);
      const c = canonicalAnyway(q);
      if (c !== null && c !== q) v.push(`(deny file-read* (subpath "${c}"))`);
    }
  }
  v.push('(deny mach-lookup (global-name "com.apple.dnssd.service"))',
    '(deny mach-lookup (global-name "com.apple.coreservices.launchservicesd") (global-name "com.apple.lsd.mapdb") (global-name "com.apple.lsd.modifydb"))',
    '(deny appleevent-send)',
    '(deny mach-lookup (global-name "com.apple.coreservices.appleevents"))');
  return v;
}

/** The profile the `sandbox-exec` stub last recorded, one rule per element. */
const recordedProfile = (f) => readFileSync(join(f.out, 'sbx-profile.txt'), 'utf8').replace(/\n$/, '').split('\n');

/** The `TMPDIR` the gate last saw. */
const gateTmpdir = (f) => lines(join(f.out, 'gate-tmpdir.txt')).at(-1);

/**
 * The vector the launcher must hand `bwrap` for `target`, built from `profile`'s exact denyWrite
 * entries and the base profile's credential lists — read with `jq` — and the files as they stand now;
 * a credential path's `~/` is read under `home`, the `HOME` the launch is given, then under the passwd
 * home ({@link passwdHome} with `dscl`) where that is absolute, not `/`, and differs from `home`.
 * Each credential path and its canonical form ({@link canonicalAnyway}, where it resolves and differs)
 * is masked as `lsg_mask_one`'s `[ -d ]` / `[ -f ]` answer it: a path a sandbox around this suite
 * refuses is neither, so it is absent here as it is to the launcher.
 */
async function expectedVector(f, target, profile, { home = f.home, label = LABEL } = {}) {
  const base = join(f.dir, BASE_PROFILE);
  const v = ['--new-session', '--unshare-all', '--die-with-parent', '--ro-bind', '/', '/', '--dev', '/dev', '--proc', '/proc',
    '--tmpfs', '/tmp', '--bind', target, target];
  for (let p of await f.jq('.sandbox.filesystem.denyWrite[] | strings', profile)) {
    if (!p.startsWith('/') || p.includes('*')) continue;
    while (p !== '/' && p.endsWith('/')) p = p.slice(0, -1);
    if (!p.startsWith(`${target}/`)) continue;
    if (present(p)) v.push('--ro-bind', p, p);
    else v.push('--ro-bind', '/dev/null', p);
  }
  for (const rel of ['.bash_profile', '.bashrc', '.gitconfig', '.gitmodules', '.idea', '.profile', '.ripgreprc', '.vscode', '.zprofile', '.zshrc']) {
    const p = join(target, rel);
    if (present(p)) v.push('--ro-bind', p, p);
    else v.push('--ro-bind', '/dev/null', p);
  }
  const claude = join(target, '.claude');
  if (present(claude)) v.push('--ro-bind', claude, claude);
  else v.push('--ro-bind', '/dev/null', claude);
  if (present(join(target, '.git'))) v.push('--ro-bind', join(target, '.git'), join(target, '.git'));
  const homes = [home];
  const other = (await passwdHome(f, { dscl: true })).replace(/\/$/, '');
  if (other.startsWith('/') && other.length > 1 && other !== home) homes.push(other);
  const mask = (p) => {
    if (isDir(p)) v.push('--tmpfs', p);
    else if (isFile(p)) v.push('--ro-bind', '/dev/null', p);
  };
  for (const p of await f.jq('.sandbox.credentials.files[]? | objects | .path | strings', base)) {
    const paths = p.startsWith('~/') && p.length > 2 ? homes.map((h) => `${h}/${p.slice(2)}`) : p.startsWith('/') ? [p] : [];
    for (const q of paths) {
      mask(q);
      const c = canonicalAnyway(q);
      if (c !== null && c !== q) mask(c);
    }
  }
  for (const name of await f.jq('.sandbox.credentials.envVars[]? | objects | .name | strings', base)) v.push('--unsetenv', name);
  v.push('--unsetenv', 'RUN_TEST_SUITE_WORKER', '--setenv', 'TMPDIR', '/tmp', '--chdir', target, '--', 'bash',
    join(target, RUNNER), '--no-detach', label);
  return v;
}

/** A refusal: exit 2, nothing on stdout, one stderr line naming the launcher. */
function assertRefusal(r, fragment) {
  assert.equal(r.status, 2, output(r));
  assert.equal(r.stdout, '', output(r));
  const err = r.stderr.split('\n').filter((l) => l !== '');
  assert.equal(err.length, 1, output(r));
  assert.ok(err[0].startsWith('launch-sandboxed-gates.sh: '), output(r));
  assert.ok(err[0].includes(fragment), `stderr lacks ${JSON.stringify(fragment)}\n${output(r)}`);
}

// ---------------------------------------------------------------------------------------------
// Answers before anything starts.
// ---------------------------------------------------------------------------------------------

test('(a) a host with neither bubblewrap nor Seatbelt: the refusal, neither stub called', async (t) => {
  const f = await launcherFixture(t, { arm: 'none' });
  const r = await f.launch([f.dir, LABEL]);
  assertRefusal(r, 'this host has neither bubblewrap nor Seatbelt');
  assert.ok(r.stderr.startsWith('launch-sandboxed-gates.sh: this host has neither bubblewrap nor Seatbelt'), output(r));
  assert.deepEqual(f.calls(), []);
  assert.equal(existsSync(f.record), false);
  assert.deepEqual(f.gateRuns(), []);
});

test('(b) the base profile sandbox off: in-session, exit 4, on every arm, no stub called', async (t) => {
  const f = await launcherFixture(t);
  const base = join(f.dir, BASE_PROFILE);
  const profile = JSON.parse(readFileSync(base, 'utf8'));
  profile.sandbox.enabled = false;
  await writeFile(base, `${JSON.stringify(profile, null, 2)}\n`);
  for (const arm of ['bwrap', 'seatbelt', 'none']) {
    await f.setArm(arm);
    const r = await f.launch([f.dir, LABEL]);
    assert.deepEqual([r.status, r.stdout], [4, 'in-session\n'], `${arm}\n${output(r)}`);
    assert.deepEqual(f.calls(), [], arm);
    assert.equal(existsSync(f.record), false, arm);
    assert.deepEqual(f.gateRuns(), [], arm);
  }
});

test('(b2) the shipped probe on a Darwin host takes the Seatbelt arm', async (t) => {
  const f = await launcherFixture(t, { probe: false, darwin: true });
  const r = await f.launch([f.dir, LABEL]);
  assert.deepEqual([r.status, r.stdout, r.stderr], [3, 'pending\n', ''], output(r));
  const verdict = await f.collect(f.dir);
  assert.deepEqual([verdict.status, verdict.stdout], [0, 'pass\n'], output(verdict));
  await f.until(() => existsSync(f.exited), 'the sandbox-exec stub to exit');
  assert.deepEqual(f.calls(), ['sandbox-exec preflight', 'sandbox-exec run']);
  assert.ok(existsSync(join(f.out, 'sbx-profile.txt')));
  assert.deepEqual(lines(join(f.out, 'gate-in-sbx.txt')), ['1']);
  assert.deepEqual(lines(join(f.out, 'gate-in-bwrap.txt')), ['outside']);
});

test('(c) no bwrap on PATH: the refusal, nothing recorded', async (t) => {
  const f = await launcherFixture(t, { bwrap: false });
  const r = await f.launch([f.dir, LABEL]);
  assertRefusal(r, 'bwrap is not on PATH');
  assert.equal(existsSync(f.record), false);
  assert.deepEqual(f.gateRuns(), []);
});

test('(c2) F12: the no-bwrap PATH hides only bwrap where bwrap and bash share a directory', async (t) => {
  const root = await realpath(await mkdtemp(join(tmpdir(), 'launch-gates-path-')));
  t.after(() => rm(root, { recursive: true, force: true }));
  const bashDir = (process.env.PATH ?? '').split(delimiter).find((d) => d !== '' && executableIn(d, 'bash'));
  assert.ok(bashDir, 'no bash on this process PATH');
  const shared = join(root, 'shared');
  await mkdir(shared);
  await writeFile(join(shared, 'bwrap'), '#!/bin/sh\nexit 0\n', { mode: 0o755 });
  await symlink(realpathSync(join(bashDir, 'bash')), join(shared, 'bash'));
  const path = await pathHiding(shared, join(root, 'scratch'), ['bwrap']);
  assert.notEqual(path, shared);
  const bounded = { timeoutMs: RUN_TIMEOUT_MS, signal: t.signal };
  const bwrap = await runBash(root, ['-c', 'command -v bwrap'], { PATH: path }, bounded);
  assert.notEqual(bwrap.status, 0, output(bwrap));
  const bash = await runBash(root, ['-c', 'command -v bash'], { PATH: path }, bounded);
  assert.equal(bash.status, 0, output(bash));
});

test('(d) a preflight bwrap cannot pass: the refusal quotes it and names the AppArmor sysctl', async (t) => {
  const f = await launcherFixture(t);
  const line = 'bwrap: setting up uid map: Permission denied';
  const r = await f.launch([f.dir, LABEL], { STUB_BWRAP_PREFLIGHT_RC: '1', STUB_BWRAP_PREFLIGHT_ERR: line });
  assertRefusal(r, `bwrap cannot start a sandbox here: ${line}`);
  assert.ok(r.stderr.includes('kernel.apparmor_restrict_unprivileged_userns'), output(r));
  assert.equal(existsSync(f.record), false);
  assert.deepEqual(f.gateRuns(), []);
});

test('(e) a bad label, a missing argument and an unlisted repository are refused before bwrap', async (t) => {
  const f = await launcherFixture(t);
  assertRefusal(await f.launch([f.dir, '-bad']), "label '-bad' does not match");
  assertRefusal(await f.launch([f.dir]), 'usage: launch-sandboxed-gates.sh');
  const plain = join(f.root, 'plain');
  await mkdir(plain);
  await runGit(plain, ['init', '--quiet']);
  assertRefusal(await f.launch([plain, LABEL]), 'is neither the main checkout');
  assert.equal(existsSync(f.record), false);
  assert.deepEqual(f.gateRuns(), []);
});

test('(f) a live .running is pending, exit 3, and no supervisor starts', async (t) => {
  const f = await launcherFixture(t);
  await mkdir(join(f.dir, LANE), { recursive: true });
  await writeFile(join(f.dir, LANE, `${LABEL}.running`), '99999\n');
  const r = await f.launch([f.dir, LABEL]);
  assert.deepEqual([r.status, r.stdout], [3, 'pending\n'], output(r));
  await delay(1000);
  assert.equal(existsSync(f.record), false);
  assert.deepEqual(f.gateRuns(), []);
  await rm(join(f.dir, LANE, `${LABEL}.running`));
});

// ---------------------------------------------------------------------------------------------
// The run.
// ---------------------------------------------------------------------------------------------

test('(g)(h) a started run is pending, collected by --wait, under the expected vector, and its placeholders swept', async (t) => {
  const f = await launcherFixture(t, { setsid: true });
  const expected = await expectedVector(f, f.dir, join(f.dir, BASE_PROFILE));
  const before = await snapshotTree(f.dir);

  const r = await f.launch([f.dir, LABEL]);
  assert.deepEqual([r.status, r.stdout, r.stderr], [3, 'pending\n', ''], output(r));
  const verdict = await f.collect(f.dir);
  assert.deepEqual([verdict.status, verdict.stdout], [0, 'pass\n'], output(verdict));

  const argv = lines(f.record);
  assert.deepEqual(argv, expected);
  assert.ok(!argv.includes('--share-net'), argv.join('\n'));
  assert.deepEqual(argv.slice(-2), ['--no-detach', LABEL]);
  assert.ok(expected.includes(join(f.home, '.ssh')) && expected.includes(join(f.home, '.netrc')), expected.join('\n'));
  assert.deepEqual(f.gateRuns(), ['ran']);
  assert.deepEqual(lines(join(f.out, 'gate-in-bwrap.txt')), ['1']);
  assert.deepEqual(lines(join(f.out, 'gate-worker.txt')), ['unset']);
  assert.deepEqual(lines(join(f.out, 'setsid.txt')), [`bash ${join(f.dir, LAUNCHER)} --supervise ${f.dir} ${LABEL}`]);

  // (h)
  await f.until(() => existsSync(join(f.out, 'bwrap-exited')), 'the bwrap stub to exit');
  const placeholders = f.placeholders();
  assert.ok(placeholders.length > 0, 'the stub mounted no placeholder: the fixture has no absent protected path');
  await f.until(() => placeholders.every((p) => !present(p)), `the sweep of ${placeholders.join(', ')}`);
  const after = await snapshotTree(f.dir);
  const changed = [...new Set([...Object.keys(before), ...Object.keys(after)])].filter((k) => before[k] !== after[k]);
  const outside = changed.filter((k) => !`${k}/`.startsWith(`${STATE_DIR}/test_run_logs/`));
  assert.deepEqual(outside, [], changed.join('\n'));
});

test('(i) a bwrap that exits at once: did not start, quoting its line', async (t) => {
  const f = await launcherFixture(t);
  const r = await f.launch([f.dir, LABEL], { STUB_BWRAP_BOOM: 'bwrap: boom' });
  assertRefusal(r, `the sandboxed gate run of ${LABEL} did not start: bwrap: boom`);
  assert.equal(existsSync(f.record), false);
  assert.deepEqual(f.gateRuns(), []);
});

test('(j) a protected path whose parent is absent: cannot protect, bwrap never called past its preflight', async (t) => {
  const f = await launcherFixture(t);
  const profile = join(f.dir, BASE_PROFILE);
  const entries = (await f.jq('.sandbox.filesystem.denyWrite[] | strings', profile)).filter(
    (p) => p.startsWith(`${f.dir}/`) && !p.includes('*'),
  );
  // An absent entry whose parent directory holds nothing the launcher reads before the vector.
  const pick = entries.find((p) => {
    const parent = p.slice(0, p.lastIndexOf('/'));
    const rel = parent.slice(f.dir.length + 1);
    const needed = [BASE_PROFILE, LAUNCHER, '.git/HEAD', `${STATE_DIR}/x`].some((n) => n.startsWith(`${rel}/`));
    return !present(p) && parent !== f.dir && !needed && statSync(parent, { throwIfNoEntry: false })?.isDirectory();
  });
  assert.ok(pick, `no absent protected entry with a removable parent:\n${entries.join('\n')}`);
  await rm(pick.slice(0, pick.lastIndexOf('/')), { recursive: true, force: true });
  const r = await f.launch([f.dir, LABEL]);
  assertRefusal(r, 'in the gate sandbox: its parent directory is absent');
  assert.ok(r.stderr.includes('cannot protect '), output(r));
  assert.equal(existsSync(f.record), false);
  assert.deepEqual(f.gateRuns(), []);
});

// ---------------------------------------------------------------------------------------------
// The clone arm.
// ---------------------------------------------------------------------------------------------

/** A clone of the fixture registered as {@link CLONE_BRANCH}, holding `protected.txt`, with no `run_profile`. */
async function bareClone(t, f) {
  await mkdir(join(f.dir, STATE_DIR, 'autonomous_logs'), { recursive: true });
  const created = await runBash(f.root, [
    '-c',
    '. "$1" || exit 99; hr_clone_create_var "$2" "$3" "$4" || { printf "%s\\n" "$HR_CLONE_REFUSAL" >&2; exit 1; }; printf "%s\\n" "$HR_CLONE_DIR"',
    '_',
    join(f.dir, LIB),
    f.dir,
    CLONE_BRANCH,
    BRANCH,
  ], f.env(), { timeoutMs: RUN_TIMEOUT_MS, signal: t.signal });
  assert.equal(created.status, 0, output(created));
  const clone = realpathSync(created.stdout.trim());
  f.clones.push(clone);

  const protectedPath = join(clone, 'protected.txt');
  await writeFile(protectedPath, 'kept\n');
  return { clone, protectedPath };
}

/**
 * {@link bareClone}, its per-run profile written where the watcher renders it — under the case's own
 * `XDG_STATE_HOME` — protecting `protected.txt` and recorded as the branch's `run_profile`.
 */
async function registeredClone(t, f) {
  const { clone, protectedPath } = await bareClone(t, f);
  const profileFile = await f.lib('hr_run_profile_file "$(hr_repo_slug "$1")" "$2"', f.dir, CLONE_BRANCH);
  assert.ok(profileFile.startsWith(`${f.state}/`), profileFile);
  await mkdir(profileFile.slice(0, profileFile.lastIndexOf('/')), { recursive: true });
  await writeFile(profileFile, `${JSON.stringify({ sandbox: { filesystem: { denyWrite: [protectedPath] } } })}\n`);
  await f.recordProfile(CLONE_BRANCH, profileFile);
  return { clone, protectedPath, profileFile };
}

/**
 * Launch `clone` for `label` under `extra`, collect its pass, wait for the run to end and its
 * placeholders to be swept, and return the argv the arm's stub recorded. Without the sweep wait a
 * later {@link expectedVector} on the same clone can predict a leftover placeholder as present.
 */
async function launchClone(f, clone, label, extra = {}) {
  await rm(f.record, { force: true });
  await rm(f.exited, { force: true });
  const r = await f.launch([clone, label], extra);
  assert.deepEqual([r.status, r.stdout], [3, 'pending\n'], output(r));
  const verdict = await f.collect(clone, label);
  assert.deepEqual([verdict.status, verdict.stdout], [0, 'pass\n'], output(verdict));
  await f.until(() => existsSync(f.exited), 'the sandbox stub to exit');
  await f.until(() => !present(join(clone, STATE_DIR, 'test_run_logs', CLONE_BRANCH, `${label}.running`)), 'the clone run to end');
  const placeholders = f.placeholders();
  await f.until(() => placeholders.every((p) => !present(p)), `the sweep of ${placeholders.join(', ')}`);
  return lines(f.record);
}

test('(k) a registered clone takes its protected paths from the recorded per-run profile, and refuses without one', async (t) => {
  const f = await launcherFixture(t);
  const { clone, protectedPath, profileFile } = await registeredClone(t, f);
  const expected = await expectedVector(f, clone, profileFile);

  const argv = await launchClone(f, clone, LABEL);
  assert.deepEqual(argv, expected);
  const at = argv.indexOf(protectedPath);
  assert.deepEqual(argv.slice(at - 1, at + 2), ['--ro-bind', protectedPath, protectedPath]);

  await f.recordProfile(CLONE_BRANCH, '');
  assertRefusal(await f.launch([clone, 'gates_round_2']), `the run registry records no per-run profile for '${CLONE_BRANCH}'`);

  await f.recordProfile(CLONE_BRANCH, profileFile);
  await rm(profileFile);
  const refused = await f.launch([clone, 'gates_round_2']);
  assertRefusal(refused, `no per-run profile for '${CLONE_BRANCH}' at ${profileFile}`);
});

test('(r) a clone whose record only the sandbox probe\'s sp__render wrote is launched, and refused before it', async (t) => {
  const f = await launcherFixture(t);
  const { clone, protectedPath } = await bareClone(t, f);

  // The state the probe was in before sp__render recorded the field.
  assertRefusal(await f.launch([clone, LABEL]), `the run registry records no per-run profile for '${CLONE_BRANCH}'`);

  const stubScripts = join(f.root, 'stub-scripts');
  await mkdir(stubScripts);
  await writeFile(join(stubScripts, 'autonomous-watcher.sh'), readFileSync(RENDER_STUB, 'utf8'));
  const profileFile = join(f.root, 'probe-rendered.json');
  const rendered = await runBash(f.root, [
    '-c',
    'for lib in "$1" "$2" "$3"; do . "$lib"; done; SP_SCRIPTS="$4"; SP_REGISTRY="$5"; sp__render "$6" "$7" || { printf "%s\\n" "$SP__RENDER_REFUSAL" >&2; exit 1; }; printf "%s\\n" "$SP__RENDERED"',
    '_',
    // The template run library, the copy `init` ships: not this checkout's self-adopted one.
    join(WORKSPACE_ROOT, 'cli', 'templates', 'scripts', 'lib', 'harness-run-lib.sh'),
    join(PROBE_LIB, 'core.sh'),
    join(PROBE_LIB, 'session.sh'),
    stubScripts,
    join(f.dir, STATE_DIR, 'autonomous_logs', 'registry.json'),
    CLONE_BRANCH,
    clone,
  ], f.env({
    RENDER_STUB_PROFILE: profileFile,
    RENDER_STUB_JSON: JSON.stringify({ sandbox: { filesystem: { denyWrite: [protectedPath] } } }),
    SP_VERSION: '',
    SP_CURRENT_LEG: '',
  }), { timeoutMs: RUN_TIMEOUT_MS, signal: t.signal });
  assert.deepEqual([rendered.status, rendered.stdout], [0, `${profileFile}\n`], output(rendered));

  const expected = await expectedVector(f, clone, profileFile);
  const argv = await launchClone(f, clone, LABEL);
  assert.deepEqual(argv, expected);
  const at = argv.indexOf(protectedPath);
  assert.deepEqual(argv.slice(at - 1, at + 2), ['--ro-bind', protectedPath, protectedPath]);
});

// ---------------------------------------------------------------------------------------------
// The main checkout as the target: job mode only, told from the main checkout's run registry.
// ---------------------------------------------------------------------------------------------

/** Write the main checkout's run registry as `runs`, or as the raw string `runs`. */
async function writeRegistry(f, runs) {
  const dir = join(f.dir, STATE_DIR, 'autonomous_logs');
  await mkdir(dir, { recursive: true });
  await writeFile(join(dir, 'registry.json'), typeof runs === 'string' ? runs : `${JSON.stringify({ runs })}\n`);
}

test('(p) local mode: a live record naming a run copy refuses the main checkout as the target, and an unreadable registry refuses', async (t) => {
  const f = await launcherFixture(t);
  const copy = join(f.root, 'copy');
  await mkdir(copy);
  for (const status of ['running', 'parked']) {
    await writeRegistry(f, { [BRANCH]: { branch: BRANCH, worktree: copy, status } });
    assertRefusal(await f.launch([f.dir, LABEL]), 'accepted only in job mode');
  }
  await writeRegistry(f, 'not json\n');
  assertRefusal(await f.launch([f.dir, LABEL]), 'cannot read the run registry');
  assert.equal(existsSync(f.record), false);
  assert.deepEqual(f.gateRuns(), []);
  assert.ok(!present(join(f.dir, LANE, `${LABEL}.running`)) && !present(join(f.dir, LANE, `${LABEL}.verdict`)));
});

test('(q) job mode: the registry run_job leaves accepts the main checkout, a finished record elsewhere notwithstanding', async (t) => {
  const f = await launcherFixture(t);
  const elsewhere = join(f.root, 'finished');
  await mkdir(elsewhere);
  await writeRegistry(f, {
    [BRANCH]: { branch: BRANCH, worktree: f.dir, status: 'running' },
    feat_done: { branch: 'feat_done', worktree: elsewhere, status: 'completed' },
  });
  const expected = await expectedVector(f, f.dir, join(f.dir, BASE_PROFILE));
  const r = await f.launch([f.dir, LABEL]);
  assert.deepEqual([r.status, r.stdout], [3, 'pending\n'], output(r));
  const verdict = await f.collect(f.dir);
  assert.deepEqual([verdict.status, verdict.stdout], [0, 'pass\n'], output(verdict));
  assert.deepEqual(lines(f.record), expected);
  await f.until(() => existsSync(join(f.out, 'bwrap-exited')), 'the bwrap stub to exit');
});

test('(s) job mode: the wrappers leg\'s control-clone record, which carries no status, does not refuse the main checkout', async (t) => {
  const f = await launcherFixture(t);
  const ctl = join(f.root, 'ctl-clone');
  await mkdir(ctl);
  const ctlBranch = `${BRANCH}_ctl`;
  await writeRegistry(f, {
    [BRANCH]: { branch: BRANCH, worktree: f.dir, status: 'running' },
    [ctlBranch]: { branch: ctlBranch, worktree: ctl, copy_kind: 'clone', run_profile: join(f.root, 'ctl-profile.json') },
  });
  const r = await f.launch([f.dir, LABEL]);
  assert.deepEqual([r.status, r.stdout], [3, 'pending\n'], output(r));
  const verdict = await f.collect(f.dir);
  assert.deepEqual([verdict.status, verdict.stdout], [0, 'pass\n'], output(verdict));
  await f.until(() => existsSync(join(f.out, 'bwrap-exited')), 'the bwrap stub to exit');
});

test('(t) F15: job mode with <main>/scripts/.git protected and absent reaches its verdict past the placeholder', async (t) => {
  const f = await launcherFixture(t);
  await writeRegistry(f, { [BRANCH]: { branch: BRANCH, worktree: f.dir, status: 'running' } });
  const base = join(f.dir, BASE_PROFILE);
  const scriptsGit = join(f.dir, SCRIPTS, '.git');
  assert.ok((await f.jq('.sandbox.filesystem.denyWrite[] | strings', base)).includes(scriptsGit), `the base profile does not protect ${scriptsGit}`);
  assert.equal(present(scriptsGit), false);
  const expected = await expectedVector(f, f.dir, base);
  const before = await snapshotTree(f.dir);

  const r = await f.launch([f.dir, LABEL]);
  assert.deepEqual([r.status, r.stdout, r.stderr], [3, 'pending\n', ''], output(r));
  const verdict = await f.collect(f.dir);
  assert.deepEqual([verdict.status, verdict.stdout], [0, 'pass\n'], output(verdict));

  const argv = lines(f.record);
  assert.deepEqual(argv, expected);
  const at = argv.indexOf(scriptsGit);
  assert.deepEqual(argv.slice(at - 2, at + 1), ['--ro-bind', '/dev/null', scriptsGit], argv.join('\n'));
  assert.deepEqual(argv.slice(argv.indexOf('--') + 1), ['bash', join(f.dir, RUNNER), '--no-detach', LABEL]);
  assert.deepEqual(f.gateRuns(), ['ran']);
  assert.deepEqual(lines(join(f.out, 'gate-in-bwrap.txt')), ['1']);

  await f.until(() => existsSync(join(f.out, 'bwrap-exited')), 'the bwrap stub to exit');
  const placeholders = f.placeholders();
  assert.ok(placeholders.includes(scriptsGit), placeholders.join('\n'));
  // The sweep runs in vector order, scripts/.git before the root dotfiles: waiting on it alone races the snapshot.
  await f.until(() => placeholders.every((p) => !present(p)), `the sweep of ${placeholders.join(', ')}`);
  await f.until(() => !present(join(f.dir, LANE, `${LABEL}.running`)), 'the run to end');
  const after = await snapshotTree(f.dir);
  const changed = [...new Set([...Object.keys(before), ...Object.keys(after)])].filter((k) => before[k] !== after[k]);
  const outside = changed.filter((k) => !`${k}/`.startsWith(`${STATE_DIR}/test_run_logs/`));
  assert.deepEqual(outside, [], changed.join('\n'));
});

test('(n) a redirected XDG_STATE_HOME or HOME does not choose the clone\'s profile', async (t) => {
  const f = await launcherFixture(t);
  const { clone, protectedPath, profileFile } = await registeredClone(t, f);
  const altState = join(f.root, 'alt-state');
  const altHome = join(f.root, 'alt-home');
  await mkdir(altState);
  await mkdir(altHome);
  const crafted = `${JSON.stringify({ sandbox: { filesystem: { denyWrite: [] } } })}\n`;
  const legs = [
    { name: 'XDG_STATE_HOME', extra: { XDG_STATE_HOME: altState }, home: f.home, under: altState },
    { name: 'HOME', extra: { HOME: altHome, XDG_STATE_HOME: '' }, home: altHome, under: altHome },
  ];

  for (const [i, leg] of legs.entries()) {
    const placed = await f.libWith(leg.extra, 'hr_run_profile_file "$(hr_repo_slug "$1")" "$2"', f.dir, CLONE_BRANCH);
    assert.ok(placed.startsWith(`${leg.under}/`), `${leg.name}: ${placed}`);
    await mkdir(placed.slice(0, placed.lastIndexOf('/')), { recursive: true });
    await writeFile(placed, crafted);

    const label = `gates_round_${i + 1}`;
    const expected = await expectedVector(f, clone, profileFile, { home: leg.home, label });
    const argv = await launchClone(f, clone, label, leg.extra);
    assert.deepEqual(argv, expected, leg.name);
    const at = argv.indexOf(protectedPath);
    assert.deepEqual(argv.slice(at - 1, at + 2), ['--ro-bind', protectedPath, protectedPath], leg.name);
  }
});

test('(o) an unusable run_profile field is a refusal, bwrap never called past its preflight', async (t) => {
  const f = await launcherFixture(t);
  const { clone, profileFile } = await registeredClone(t, f);
  const link = join(f.root, 'profile-link.json');
  await symlink(profileFile, link);

  await f.recordProfile(CLONE_BRANCH, 'profile.json');
  assertRefusal(await f.launch([clone, LABEL]), `the run registry records no per-run profile for '${CLONE_BRANCH}'`);
  await f.recordProfile(CLONE_BRANCH, `${profileFile}\n${profileFile}`);
  assertRefusal(await f.launch([clone, LABEL]), `the run registry records no per-run profile for '${CLONE_BRANCH}'`);
  await f.recordProfile(CLONE_BRANCH, link);
  assertRefusal(await f.launch([clone, LABEL]), `no per-run profile for '${CLONE_BRANCH}' at ${link}`);

  assert.equal(existsSync(f.record), false);
  assert.deepEqual(f.gateRuns(), []);
});

test('(u) a linked worktree is refused at the target check, its recorded run_profile notwithstanding', async (t) => {
  const f = await launcherFixture(t);
  const wtBranch = 'feat_wt';
  const wt = join(f.root, 'wt');
  await runGit(f.dir, ['worktree', 'add', '--quiet', '-b', wtBranch, wt]);
  const scratch = join(f.root, 'u-scratch');
  await mkdir(scratch);
  const profileFile = join(scratch, 'wt-profile.json');
  await writeFile(profileFile, readFileSync(join(f.dir, BASE_PROFILE), 'utf8'));
  await mkdir(join(f.dir, STATE_DIR, 'autonomous_logs'), { recursive: true });
  await f.recordProfile(wtBranch, profileFile);

  assertRefusal(await f.launch([wt, LABEL]), 'is a linked worktree');
  assert.equal(existsSync(f.record), false);
  assert.deepEqual(f.gateRuns(), []);
  assert.equal(present(join(wt, STATE_DIR, 'test_run_logs', wtBranch)), false);
});

test('(l) the vector binds the target\'s .git read-only after every denyWrite entry, closing the omit trio', async (t) => {
  const f = await launcherFixture(t);
  const r = await f.launch([f.dir, LABEL]);
  assert.deepEqual([r.status, r.stdout], [3, 'pending\n'], output(r));
  const verdict = await f.collect(f.dir);
  assert.deepEqual([verdict.status, verdict.stdout], [0, 'pass\n'], output(verdict));
  const argv = lines(f.record);
  const git = join(f.dir, '.git');
  const at = argv.lastIndexOf(git);
  assert.deepEqual(argv.slice(at - 2, at + 1), ['--ro-bind', git, git], argv.join('\n'));
  const after = argv.slice(at + 1);
  const pinnedAfter = after.filter((a, i) => after[i - 1] === '/dev/null' && a.startsWith(`${f.dir}/`));
  assert.deepEqual(pinnedAfter, [], `a denyWrite placeholder follows the .git bind:\n${argv.join('\n')}`);
  for (const p of ['commondir', 'config.worktree', 'objects/info/http-alternates']) {
    assert.ok(!argv.includes(join(git, p)), `${p} is pinned path by path, which F9 forbids:\n${argv.join('\n')}`);
  }
  await f.until(() => existsSync(join(f.out, 'bwrap-exited')), 'the bwrap stub to exit');
});

test('(m) the vector pins Claude Code\'s built-in protected paths at the target\'s root, .claude read-only after every denyWrite entry', async (t) => {
  const f = await launcherFixture(t);
  const r = await f.launch([f.dir, LABEL]);
  assert.deepEqual([r.status, r.stdout], [3, 'pending\n'], output(r));
  const verdict = await f.collect(f.dir);
  assert.deepEqual([verdict.status, verdict.stdout], [0, 'pass\n'], output(verdict));
  const argv = lines(f.record);
  const claude = join(f.dir, '.claude');
  const at = argv.lastIndexOf(claude);
  assert.deepEqual(argv.slice(at - 2, at + 1), ['--ro-bind', claude, claude], argv.join('\n'));
  const after = argv.slice(at + 1, argv.indexOf('--'));
  const underClaude = after.filter((a) => a.startsWith(`${claude}/`));
  assert.deepEqual(underClaude, [], `a bind under .claude follows the .claude bind:\n${argv.join('\n')}`);
  for (const rel of ['.bashrc', '.gitmodules', '.vscode']) {
    const p = join(f.dir, rel);
    const i = argv.indexOf(p);
    const pinned = (i > 0 && argv[i - 1] === '--ro-bind' && argv[i + 1] === p)
      || (i > 1 && argv[i - 2] === '--ro-bind' && argv[i - 1] === '/dev/null');
    assert.ok(pinned, `${rel} is not pinned:\n${argv.join('\n')}`);
  }
  await f.until(() => existsSync(join(f.out, 'bwrap-exited')), 'the bwrap stub to exit');
});

// ---------------------------------------------------------------------------------------------
// No stop form: ending a round on PAUSE is the run driver's best-effort attempt.
// ---------------------------------------------------------------------------------------------

test('(v) the --stop form is gone: it is refused as bad usage and starts nothing', async (t) => {
  const f = await launcherFixture(t);
  assertRefusal(await f.launch(['--stop', f.dir, LABEL]), 'usage: launch-sandboxed-gates.sh');
  assert.equal(existsSync(f.record), false);
});

// ---------------------------------------------------------------------------------------------
// The Seatbelt arm.
// ---------------------------------------------------------------------------------------------

/** Assert the recorded profile is `expected`, and carries no network or write allow beyond it. */
function assertProfile(f, expected) {
  const got = recordedProfile(f);
  assert.deepEqual(got, expected);
  const allows = got.filter((l) => l.startsWith('(allow network') || l.startsWith('(allow file-write'));
  assert.deepEqual(allows, expected.filter((l) => l.startsWith('(allow network') || l.startsWith('(allow file-write')));
}

test('(sb1) a Seatbelt run is pending, collected by --wait, under the expected profile, with a private TMPDIR it removes', async (t) => {
  const f = await launcherFixture(t, { arm: 'seatbelt' });
  const base = join(f.dir, BASE_PROFILE);
  const names = await f.jq('.sandbox.credentials.envVars[]? | objects | .name | strings', base);
  assert.ok(names.length > 0, 'the base profile names no credential variable');
  const secrets = Object.fromEntries(names.map((n) => [n, 'stub-secret']));
  const before = await snapshotTree(f.dir);

  const r = await f.launch([f.dir, LABEL], { ...secrets, STUB_ENV_NAMES: names.join(' ') });
  assert.deepEqual([r.status, r.stdout, r.stderr], [3, 'pending\n', ''], output(r));
  const verdict = await f.collect(f.dir);
  assert.deepEqual([verdict.status, verdict.stdout], [0, 'pass\n'], output(verdict));
  await f.until(() => existsSync(f.exited), 'the sandbox-exec stub to exit');
  const tmp = gateTmpdir(f);
  await f.until(() => !present(tmp), `the supervisor's removal of TMPDIR ${tmp}`);

  assert.deepEqual(f.calls(), ['sandbox-exec preflight', 'sandbox-exec run']);
  assert.deepEqual(f.gateRuns(), ['ran']);
  assert.deepEqual(lines(join(f.out, 'gate-in-sbx.txt')), ['1']);
  assert.deepEqual(lines(join(f.out, 'gate-worker.txt')), ['unset']);
  assert.deepEqual(lines(join(f.out, 'gate-env.txt')), names.map((n) => `${n}=unset`));
  assert.deepEqual(lines(join(f.out, 'sbx-cwd.txt')), [f.dir]);

  assert.ok(tmp?.startsWith('/'), `TMPDIR ${tmp}`);
  assert.ok(tmp !== f.dir && !tmp.startsWith(`${f.dir}/`), `TMPDIR ${tmp} lies in the target`);
  const parent = tmp.slice(0, tmp.lastIndexOf('/'));
  assert.equal(realpathSync(parent), parent, `TMPDIR ${tmp} is not canonical`);
  assert.equal(present(tmp), false, `TMPDIR ${tmp} outlived the supervisor`);

  const argv = lines(f.record);
  assert.deepEqual(argv, ['-p', '<profile>', 'env', ...names.flatMap((n) => ['-u', n]), '-u', 'RUN_TEST_SUITE_WORKER',
    `TMPDIR=${tmp}`, 'bash', join(f.dir, RUNNER), '--no-detach', LABEL]);

  const expected = await expectedSeatbeltProfile(f, f.dir, base, tmp);
  assert.ok(expected.includes(`(deny file-read* (subpath "${join(f.home, '.ssh')}"))`)
    && expected.includes(`(deny file-read* (subpath "${join(f.home, '.netrc')}"))`), expected.join('\n'));
  assertProfile(f, expected);

  assert.deepEqual(f.placeholders(), []);
  const after = await snapshotTree(f.dir);
  const changed = [...new Set([...Object.keys(before), ...Object.keys(after)])].filter((k) => before[k] !== after[k]);
  const outside = changed.filter((k) => !`${k}/`.startsWith(`${STATE_DIR}/test_run_logs/`));
  assert.deepEqual(outside, [], changed.join('\n'));
});

test('(sb2) no sandbox-exec on PATH: the refusal, nothing recorded', async (t) => {
  const f = await launcherFixture(t, { arm: 'seatbelt', sandboxExec: false });
  const r = await f.launch([f.dir, LABEL]);
  assertRefusal(r, 'sandbox-exec is not on PATH');
  assert.ok(r.stderr.startsWith('launch-sandboxed-gates.sh: sandbox-exec is not on PATH'), output(r));
  assert.deepEqual(f.calls(), []);
  assert.equal(existsSync(f.record), false);
  assert.deepEqual(f.gateRuns(), []);
});

test('(sb3) a preflight sandbox-exec cannot pass: the refusal quotes it, nothing run past it', async (t) => {
  const f = await launcherFixture(t, { arm: 'seatbelt' });
  const line = 'sandbox-exec: sandbox_apply: Operation not permitted';
  const r = await f.launch([f.dir, LABEL], { STUB_SBX_PREFLIGHT_RC: '1', STUB_SBX_PREFLIGHT_ERR: line });
  assertRefusal(r, `sandbox-exec cannot start a sandbox here: ${line}`);
  assert.deepEqual(f.calls(), ['sandbox-exec preflight']);
  assert.equal(existsSync(f.record), false);
  assert.deepEqual(f.gateRuns(), []);
});

test('(sb4) a protected path carrying a double quote: cannot express it, nothing run past the preflight', async (t) => {
  const f = await launcherFixture(t, { arm: 'seatbelt' });
  const base = join(f.dir, BASE_PROFILE);
  const profile = JSON.parse(readFileSync(base, 'utf8'));
  const quoted = join(f.dir, 'bad"leaf');
  profile.sandbox.filesystem.denyWrite.push(quoted);
  await writeFile(base, `${JSON.stringify(profile, null, 2)}\n`);
  const r = await f.launch([f.dir, LABEL]);
  assertRefusal(r, `cannot express '${quoted}' in the gate's Seatbelt profile`);
  assert.deepEqual(f.calls(), ['sandbox-exec preflight']);
  assert.equal(existsSync(join(f.out, 'sbx-profile.txt')), false);
  assert.equal(existsSync(f.record), false);
  assert.deepEqual(f.gateRuns(), []);
});

test('(sb5) Seatbelt: a registered clone takes its protected paths from the recorded per-run profile, and refuses without one', async (t) => {
  const f = await launcherFixture(t, { arm: 'seatbelt' });
  const { clone, protectedPath, profileFile } = await registeredClone(t, f);

  await launchClone(f, clone, LABEL);
  const expected = await expectedSeatbeltProfile(f, clone, profileFile, gateTmpdir(f));
  assertProfile(f, expected);
  assert.ok(recordedProfile(f).includes(`(deny file-write* (subpath "${protectedPath}"))`), recordedProfile(f).join('\n'));

  await f.recordProfile(CLONE_BRANCH, '');
  assertRefusal(await f.launch([clone, 'gates_round_2']), `the run registry records no per-run profile for '${CLONE_BRANCH}'`);

  await f.recordProfile(CLONE_BRANCH, profileFile);
  await rm(profileFile);
  assertRefusal(await f.launch([clone, 'gates_round_2']), `no per-run profile for '${CLONE_BRANCH}' at ${profileFile}`);
});

test('(sb6) Seatbelt: a credential path whose canonical form cannot be resolved gets its literal deny alone, and one that can gets both', async (t) => {
  if (process.getuid?.() === 0) {
    t.skip('mode 000 binds no root process, so `cd -P` into the directory would not fail');
    return;
  }
  const f = await launcherFixture(t, { arm: 'seatbelt' });
  const base = join(f.dir, BASE_PROFILE);
  const link = join(f.root, 'home-link');
  await symlink(f.home, link);
  const ssh = join(f.home, '.ssh');
  await chmod(ssh, 0o000);
  try {
    const r = await f.launch([f.dir, LABEL], { HOME: link });
    assert.deepEqual([r.status, r.stdout, r.stderr], [3, 'pending\n', ''], output(r));
    const verdict = await f.collect(f.dir);
    assert.deepEqual([verdict.status, verdict.stdout], [0, 'pass\n'], output(verdict));
    await f.until(() => existsSync(f.exited), 'the sandbox-exec stub to exit');

    const expected = await expectedSeatbeltProfile(f, f.dir, base, gateTmpdir(f), { home: link });
    const rule = (p) => `(deny file-read* (subpath "${p}"))`;
    assert.ok(expected.includes(rule(`${link}/.ssh`)), `no literal rule for ${link}/.ssh\n${expected.join('\n')}`);
    assert.ok(!expected.includes(rule(`${f.home}/.ssh`)), `a canonical rule for the unsearchable ${f.home}/.ssh\n${expected.join('\n')}`);
    assert.ok(expected.includes(rule(`${link}/.netrc`)) && expected.includes(rule(`${f.home}/.netrc`)),
      `.netrc lacks its literal or its canonical rule\n${expected.join('\n')}`);
    assertProfile(f, expected);
  } finally {
    await chmod(ssh, 0o700);
  }
});

// ---------------------------------------------------------------------------------------------
// The process group, and the launcher's part of ending a round, which is the run driver's
// best-effort attempt: its TERM to the supervisor's group runs the supervisor's trap.
// ---------------------------------------------------------------------------------------------

for (const arm of ['bwrap', 'seatbelt']) {
  test(`(w) ${arm}, no setsid: the supervisor leads its own group, and a TERM to it runs the supervisor's trap`, async (t) => {
    const f = await launcherFixture(t, { arm, hide: ['setsid'] });
    const release = join(f.out, 'release');
    const r = await f.launch([f.dir, LABEL], { STUB_GATE_HOLD: release });
    assert.deepEqual([r.status, r.stdout], [3, 'pending\n'], output(r));
    await f.until(() => existsSync(join(f.out, 'gate-held')), 'the gate to hold');
    assert.equal(existsSync(join(f.out, 'setsid.txt')), false);

    const pid = Number(readFileSync(join(f.out, 'supervisor-pid'), 'utf8'));
    assert.ok(Number.isInteger(pid) && pid > 1, `supervisor pid ${pid}`);
    assert.doesNotThrow(() => process.kill(-pid, 0), `the supervisor ${pid} leads no process group`);
    const placeholders = f.placeholders();
    if (arm === 'bwrap') assert.ok(placeholders.length > 0 && placeholders.every(present), placeholders.join('\n'));
    const tmp = arm === 'seatbelt' ? gateTmpdir(f) : undefined;
    if (arm === 'seatbelt') assert.ok(tmp && present(tmp), `TMPDIR ${tmp}`);

    process.kill(-pid, 'SIGTERM');
    await f.until(() => existsSync(f.exited), 'the sandbox stub to exit');
    if (arm === 'seatbelt') await f.until(() => !present(tmp), `the trap's removal of TMPDIR ${tmp}`);
    else await f.until(() => placeholders.every((p) => !present(p)), `the trap's sweep of ${placeholders.join(', ')}`);
    assert.deepEqual(f.gateRuns(), ['ran']);
    if (arm === 'seatbelt') assert.equal(present(tmp), false, `TMPDIR ${tmp} outlived the supervisor`);
    else assert.deepEqual(placeholders.filter(present), [], 'placeholders left unswept');
    assert.equal(present(join(f.dir, LANE, `${LABEL}.verdict`)), false);
  });
}

// ---------------------------------------------------------------------------------------------
// A label launched again: the reuse, and the run it replaces.
// ---------------------------------------------------------------------------------------------

for (const arm of ['bwrap', 'seatbelt']) {
  test(`(x) ${arm}: a state-directory commit reuses the finished verdict, and a commit outside it runs again and keeps the replaced run`, async (t) => {
    const f = await launcherFixture(t, { arm });
    const lane = (name) => join(f.dir, LANE, name);
    const head = async () => (await runGit(f.dir, ['rev-parse', 'HEAD'])).stdout.trim();
    const commitFile = async (rel) => {
      await writeFile(join(f.dir, rel), 'added\n');
      await runGit(f.dir, ['add', '--', rel]);
      await runGit(f.dir, ['commit', '--quiet', '--no-verify', '-m', `fixture: add ${rel}`]);
    };
    /** Launch, collect the verdict, and wait until the stub has exited and its placeholders are swept. */
    const round = async (extra = {}) => {
      await rm(f.exited, { force: true });
      const r = await f.launch([f.dir, LABEL], extra);
      assert.deepEqual([r.status, r.stdout, r.stderr], [3, 'pending\n', ''], output(r));
      const verdict = await f.collect(f.dir);
      await f.until(() => existsSync(f.exited), 'the sandbox stub to exit');
      const placeholders = f.placeholders();
      if (arm === 'bwrap') assert.ok(placeholders.length > 0, 'the stub mounted no placeholder');
      await f.until(() => placeholders.every((p) => !present(p)), `the sweep of ${placeholders.join(', ')}`);
      return [verdict.status, verdict.stdout];
    };
    // The fixture's own edits to the installed library would read as a dirty tree.
    await runGit(f.dir, ['commit', '--quiet', '--no-verify', '-a', '-m', 'fixture: override the probe']);

    const failed = [1, `fail ${LANE}/${LABEL}.log\n`];
    assert.deepEqual(await round({ STUB_EXIT: '1' }), failed);
    const first = await head();
    assert.equal(readFileSync(lane(`${LABEL}.commit`), 'utf8'), `${first}\n`);
    const log = readFileSync(lane(`${LABEL}.log`), 'utf8');
    const verdictLine = readFileSync(lane(`${LABEL}.verdict`), 'utf8');

    // The gate would pass now, so a `fail` here is the first run's.
    await commitFile(`${STATE_DIR}/notes.md`);
    assert.deepEqual(await round(), failed);
    assert.deepEqual(f.gateRuns(), ['ran']);
    assert.equal(present(lane('replaced')), false);

    await commitFile('outside.txt');
    // The launcher compares whole seconds: a verdict restamped in this one would read as the new run's.
    const past = new Date(Date.now() - 60_000);
    await utimes(lane(`${LABEL}.verdict`), past, past);
    assert.deepEqual(await round(), [0, 'pass\n']);
    assert.deepEqual(f.gateRuns(), ['ran', 'ran']);
    assert.equal(readFileSync(lane(`replaced/${LABEL}.1.log`), 'utf8'), log);
    assert.equal(readFileSync(lane(`replaced/${LABEL}.1.verdict`), 'utf8'), verdictLine);
    assert.equal(readFileSync(lane(`replaced/${LABEL}.1.commit`), 'utf8'), `${first}\n`);
    assert.equal(readFileSync(lane(`${LABEL}.commit`), 'utf8'), `${await head()}\n`);
  });
}
