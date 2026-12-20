// machine-paths.mjs — find, and rewrite, the running user's home directory in committable files.
// Hand-written for this repository; `scripts/check-machine-paths.sh` runs it as `check` and
// `scripts/fix-machine-paths.sh` as `fix`, and their headers state what each one covers and exits with.
//
// The rule this module exists to enforce: the check and the fix share one definition of a covered
// file (`coveredFiles`) and one of a hit (`hitOffsets`), so the fix never leaves a hit the check
// prints without naming it, and never touches a file the check does not read.
//
// BYTES. File contents and paths are held as latin1 strings, one character per byte, so a file or a
// path that is not valid UTF-8 survives unchanged. `\s` would match the byte 0xA0 in one, which is
// half of a UTF-8 character; the patterns below spell ASCII whitespace out.
import { spawnSync } from 'node:child_process';
import { randomBytes } from 'node:crypto';
import {
  closeSync,
  fchmodSync,
  lstatSync,
  openSync,
  readFileSync,
  realpathSync,
  renameSync,
  rmSync,
  writeFileSync,
} from 'node:fs';
import { setImmediate as nextTurn } from 'node:timers/promises';

const PERMISSION_PROFILE = '.claude/settings.autonomous.json';

/** Matches where a directory name goes on, so `/Users/ann` is no hit in `/Users/anna` or `/Users/ann.bak`. */
const NAME_GOES_ON = /[A-Za-z0-9_-]|\.[A-Za-z0-9_-]/y;
/** Matches what may continue the checkout's name. The root is then written from `~`, which holds either way. */
const ROOT_NAME_MAY_GO_ON = /[+@~%#=\x80-\xff]/y;
/** Slashes, then more path. The class holds `/` so the match cannot give a slash back and succeed. */
const SLASHES_THEN_PATH = /\/+(?=[^/ \t\n\v\f\r"'`\\)\]}>,;:|])/y;
const SLASHES = /\/+/y;
/** What may stand before a path. Slashes after one of these, or at the start of a file, belong to the path. */
const PATH_OPENERS = ' \t\n\v\f\r"\'`([{<>,;=|';
/** A character that, before a path's leading slash, makes it the middle of a longer path. */
const PATH_CHARACTER = /[A-Za-z0-9_.~@+%}-]/;
/** What is made of such characters and still stands before a path: a flag as in `-I/Users/ann/x`, a lone `@`, `_` or `+`, or `~~`. */
const STANDS_BEFORE_PATH = /^(?:\+?-|[@_+]+$|~~$)/;
/** Everything up to an escape sequence or a colour code that a flag or a mark follows directly, as in `\n-I/Users/ann/x`. */
const ESCAPE_THEN_MARK =
  /^[^]*(?:\\(?:[abefnrtv0]|u[0-9A-Fa-f]{4}|x[0-9A-Fa-f]{2})|\[[0-9;]*[mK])(?=[-+@_~][A-Za-z0-9_.~@+%}-]*$)/;
/** What ends in such a character and still stands before a path: an escape sequence or a colour code. */
const ENDS_BEFORE_PATH = /(?:\\(?:[abefnrtv0]|u[0-9A-Fa-f]{4}|x[0-9A-Fa-f]{2})|\[[0-9;]*[mK])$/;

const [mode, ...extra] = process.argv.slice(2);
const NAME = `${mode}-machine-paths`;

/** A cause that stops the run before any file is looked at. */
class CannotRun extends Error {}

const toBytes = (byteString) => Buffer.from(byteString, 'latin1');
const toByteString = (text) => Buffer.from(text, 'utf8').toString('latin1');

const print = (byteString) => process.stdout.write(toBytes(`${byteString}\n`));
const complain = (byteString) => process.stderr.write(toBytes(`${NAME}: ${byteString}\n`));

function matchLength(pattern, text, at) {
  pattern.lastIndex = at;
  return pattern.exec(text)?.[0].length ?? 0;
}

function git(args, cwd) {
  const run = spawnSync('git', args, { cwd, maxBuffer: Infinity });
  if (run.error) throw new CannotRun(`cannot run git: ${run.error.message}`);
  if (run.status !== 0) {
    const detail = run.stderr.toString('utf8').trim() || `exit ${run.status ?? run.signal}`;
    throw new CannotRun(`git ${args.join(' ')} failed: ${detail}`);
  }
  return run.stdout.toString('latin1');
}

function homeDirectory() {
  const home = process.env.HOME ?? '';
  if (home === '') throw new CannotRun('$HOME is empty or unset');
  if (!home.startsWith('/')) throw new CannotRun(`$HOME is not an absolute path: ${home}`);
  // Node decodes the environment as UTF-8, so the original bytes are lost and nothing would match.
  if (home.includes('\uFFFD')) throw new CannotRun('$HOME is not valid UTF-8');
  const trimmed = home.replace(/\/+$/, '');
  if (trimmed === '') throw new CannotRun('$HOME is /');
  return toByteString(trimmed);
}

/** The checkout root as a file under `home` spells it, or null when the root is outside `home`. */
function rootAsSpelled(root, home) {
  let resolved = home;
  try {
    resolved = realpathSync(toBytes(home), { encoding: 'latin1' });
  } catch {
    // A home that does not resolve is compared as it is written.
  }
  const base = resolved === '/' ? '' : resolved;
  return root === base || root.startsWith(`${base}/`) ? home + root.slice(base.length) : null;
}

/** The `lstat` of a covered path, or null for one the contract skips. */
function regularFile(root, path) {
  try {
    for (let at = path.indexOf('/'); at !== -1; at = path.indexOf('/', at + 1)) {
      if (!lstatSync(toBytes(`${root}/${path.slice(0, at)}`)).isDirectory()) return null;
    }
    const stat = lstatSync(toBytes(`${root}/${path}`));
    return stat.isFile() ? stat : null;
  } catch (error) {
    if (error.code === 'ENOENT' || error.code === 'ENOTDIR') return null;
    throw error;
  }
}

/** Every covered path, relative to `root`, each tested just before it is yielded. */
function* coveredFiles(root, onError) {
  const listed = git(
    ['-c', 'core.fsmonitor=false', 'ls-files', '-z', '--cached', '--others', '--exclude-standard'],
    toBytes(root).toString('utf8'),
  );
  for (const path of new Set(listed.split('\0'))) {
    if (path === '' || path === PERMISSION_PROFILE) continue;
    try {
      if (regularFile(root, path) === null) continue;
    } catch (error) {
      onError(path, error);
      continue;
    }
    yield path;
  }
}

/** Whether the home directory at `at` starts a path, rather than continuing one such as `/mnt/backup/Users/ann`. */
function startsPath(text, at) {
  let start = at;
  while (start > 0 && PATH_CHARACTER.test(text[start - 1])) start -= 1;
  if (start === at) return true;
  const nearby = text.slice(Math.max(0, start - 16), at);
  const afterEscape = nearby.replace(ESCAPE_THEN_MARK, '');
  if (afterEscape !== nearby && STANDS_BEFORE_PATH.test(afterEscape)) return true;
  if (text[start - 1] !== '/' && STANDS_BEFORE_PATH.test(text.slice(start, at))) return true;
  return ENDS_BEFORE_PATH.test(text.slice(Math.max(0, at - 16), at));
}

/**
 * The offset of every hit in `text`. In a binary file what stands before the home directory is not
 * tested: the byte there may be a length or another string's end, and the file is never rewritten.
 */
function* hitOffsets(text, home, binary) {
  let at = text.indexOf(home);
  while (at !== -1) {
    const isHit = matchLength(NAME_GOES_ON, text, at + home.length) === 0 && (binary || startsPath(text, at));
    if (isHit) yield at;
    at = text.indexOf(home, at + (isHit ? home.length : 1));
  }
}

/** Every covered file holding a hit, as `{ path, text, offsets, binary }`. */
function* filesWithHits({ root, home }, onError) {
  const needle = toBytes(home);
  for (const path of coveredFiles(root, onError)) {
    let text;
    try {
      const content = readFileSync(toBytes(`${root}/${path}`));
      if (!content.includes(needle)) continue;
      text = content.toString('latin1');
    } catch (error) {
      if (error.code !== 'ENOENT') onError(path, error);
      continue;
    }
    const binary = text.includes('\0');
    const offsets = [...hitOffsets(text, home, binary)];
    if (offsets.length > 0) yield { path, text, offsets, binary };
  }
}

function rewrite(text, offsets, { home, spelledRoot }) {
  let out = '';
  let done = 0;
  for (const at of offsets) {
    // A root match can run past a later hit only where the home's own name repeats inside it.
    if (at < done) continue;
    let start = at;
    while (start > done && text[start - 1] === '/') start -= 1;
    const opensPath = start === 0 || PATH_OPENERS.includes(text[start - 1]);
    out += text.slice(done, opensPath ? start : at);
    const rootEnd = spelledRoot === null ? -1 : at + spelledRoot.length;
    const isRoot =
      rootEnd !== -1 &&
      text.startsWith(spelledRoot, at) &&
      matchLength(NAME_GOES_ON, text, rootEnd) === 0 &&
      matchLength(ROOT_NAME_MAY_GO_ON, text, rootEnd) === 0;
    if (!isRoot) {
      out += '~';
      done = at + home.length;
      continue;
    }
    const beforePath = matchLength(SLASHES_THEN_PATH, text, rootEnd);
    const slashes = matchLength(SLASHES, text, rootEnd);
    if (beforePath === 0) out += slashes > 0 ? './' : '.';
    done = rootEnd + slashes;
  }
  return out + text.slice(done);
}

/**
 * Replaces one file through a temporary file beside it. Every call is synchronous, so a signal
 * handler, which runs only between turns of the event loop, never finds the temporary file.
 */
function replaceFile(root, path, text) {
  const stat = regularFile(root, path);
  if (stat === null) throw new Error('it is no longer a regular file inside the checkout');
  const target = `${root}/${path}`;
  const suffix = randomBytes(8).toString('hex');
  const temporary = `${target.slice(0, target.lastIndexOf('/'))}/.fix-machine-paths.${suffix}.tmp`;
  const descriptor = openSync(toBytes(temporary), 'wx', 0o600);
  try {
    try {
      writeFileSync(descriptor, toBytes(text));
      fchmodSync(descriptor, stat.mode & 0o7777);
    } finally {
      closeSync(descriptor);
    }
    renameSync(toBytes(temporary), toBytes(target));
  } catch (error) {
    rmSync(toBytes(temporary), { force: true });
    throw error;
  }
}

function check(checkout, onError) {
  let found = false;
  for (const { path, text, offsets, binary } of filesWithHits(checkout, onError)) {
    found = true;
    if (binary) {
      print(`./${path}: binary file names the home directory`);
      continue;
    }
    let line = 1;
    let start = 0;
    let printed = 0;
    for (const at of offsets) {
      for (let end = text.indexOf('\n', start); end !== -1 && end < at; end = text.indexOf('\n', start)) {
        line += 1;
        start = end + 1;
      }
      if (line === printed) continue;
      const end = text.indexOf('\n', at);
      print(`./${path}:${line}:${text.slice(start, end === -1 ? text.length : end)}`);
      printed = line;
    }
  }
  return found;
}

async function fix(checkout, onError) {
  // With a handler installed a signal waits for the `nextTurn` below, between two files.
  for (const signal of ['SIGHUP', 'SIGINT', 'SIGQUIT', 'SIGTERM']) {
    process.once(signal, () => process.kill(process.pid, signal));
  }
  for (const { path, text, offsets, binary } of filesWithHits(checkout, onError)) {
    await nextTurn();
    if (binary) continue;
    try {
      replaceFile(checkout.root, path, rewrite(text, offsets, checkout));
    } catch (error) {
      onError(path, error);
      continue;
    }
    print(`fixed: ./${path}`);
  }
  await nextTurn();
  let left = false;
  for (const { path, binary } of filesWithHits(checkout, onError)) {
    left = true;
    complain(
      binary
        ? `./${path}: binary file names the home directory; left unchanged`
        : `./${path}: still names the home directory`,
    );
  }
  return left;
}

async function main() {
  if (mode !== 'check' && mode !== 'fix') throw new CannotRun('the mode must be check or fix');
  if (extra.length > 0) throw new CannotRun(`takes no argument, got: ${extra.join(' ')}`);
  const home = homeDirectory();
  const root = git(['rev-parse', '--show-toplevel']).replace(/\n$/, '');
  if (root === '') throw new CannotRun('the working directory is in no git checkout');
  const checkout = { root, home, spelledRoot: rootAsSpelled(root, home) };

  // The fix scans twice, and a file neither scan can read is named once.
  const failures = new Set();
  const onError = (path, error) => {
    const failure = `./${path}: ${toByteString(error.message)}`;
    if (!failures.has(failure)) complain(failure);
    failures.add(failure);
  };
  const found = mode === 'check' ? check(checkout, onError) : await fix(checkout, onError);
  if (failures.size > 0) return 2;
  return found ? 1 : 0;
}

// `exitCode` rather than `process.exit()`, which would drop output still queued for a pipe.
try {
  process.exitCode = await main();
} catch (error) {
  complain(toByteString(error instanceof CannotRun ? error.message : (error?.stack ?? String(error))));
  process.exitCode = 2;
}
