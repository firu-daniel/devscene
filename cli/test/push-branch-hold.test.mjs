/**
 * The written `push-branch.sh`'s `--hold-workflows`, against a fixture `init` adopted and its
 * throwaway bare origin.
 *
 * **The rule these tests exist to enforce: with `--hold-workflows`, a send set that changes a path
 * under the root `.github/workflows/` is held — a hold line and one `held workflow path:` line per
 * path, nothing pushed, no push-refusal record, exit 0 — while the same call without the flag still
 * refuses and records.** A hand push clears the hold, because a pushed commit is no longer among the
 * commits to send, even when this checkout's remote-tracking ref has not seen that push. Every case
 * is graded on the bare remote's ref and the record directory, never on the exit status alone.
 *
 * Every case runs under a fake `HOME` and `XDG_CONFIG_HOME` and blanks the four token variables, so
 * the host's own credentials are never a source.
 */

import assert from 'node:assert/strict';
import { existsSync, mkdirSync, readdirSync, writeFileSync } from 'node:fs';
import { mkdtemp, realpath, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';

import { createFixture, INIT_SCRIPTS_DIR, runBash, runCli, runGit } from './helpers/fixture.mjs';

const SCRIPT = join(INIT_SCRIPTS_DIR, 'push-branch.sh');
const BRANCH = 'feat_x';
const NO_HOOKS = ['-c', 'core.hooksPath=/dev/null'];
const HOLD =
  /^push-branch\.sh: holding the push: the commits to send change a file under \.github\/workflows\/; nothing was pushed — push them by hand in a supervised session$/m;
const REFUSED = /^push-branch\.sh: refusing to push: the commits to send change a file under \.github\/workflows\//m;

/** An adopted fixture on `feat_x`, already pushed once, with a fake `HOME`. */
async function adoptedFixture(t) {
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
  await runGit(dir, ['checkout', '--quiet', '-b', BRANCH]);
  await runGit(dir, ['add', '-A']);
  await runGit(dir, ['commit', '--quiet', '--allow-empty', '-m', 'fixture: work on feat_x']);
  await runGit(dir, [...NO_HOOKS, 'push', '--quiet', '--set-upstream', 'origin', BRANCH]);

  const scratch = await realpath(await mkdtemp(join(tmpdir(), 'harness-push-hold-')));
  t.after(() => rm(scratch, { recursive: true, force: true }));
  const home = join(scratch, 'home');
  mkdirSync(home);
  const env = {
    HOME: home,
    XDG_CONFIG_HOME: join(home, '.config'),
    GH_TOKEN: '',
    GITHUB_TOKEN: '',
    HARNESS_PR_TOKEN: '',
    DEVSCENE_GIT_TOKEN: '',
    GITHUB_ACTIONS: '',
    PUSH_RETRY_DELAY_SECS: '0',
  };
  const origin = `${dir}-origin.git`;
  return {
    dir,
    push: (...flags) => runBash(dir, [join(dir, SCRIPT), ...flags, dir], env),
    async commitFiles(paths, message = `add ${paths.join(', ')}`) {
      for (const path of paths) {
        mkdirSync(join(dir, path, '..'), { recursive: true });
        writeFileSync(join(dir, path), `${path}\n`);
      }
      await runGit(dir, ['add', '--', ...paths]);
      await runGit(dir, ['commit', '--quiet', '-m', message]);
    },
    head: async () => (await runGit(dir, ['rev-parse', 'HEAD'])).stdout.trim(),
    trackingTip: async () => (await runGit(dir, ['rev-parse', `refs/remotes/origin/${BRANCH}`])).stdout.trim(),
    /** Push by hand, then set the tracking ref back: the state a hand push from a clone leaves here. */
    async pushByHandElsewhere() {
      const stale = await this.trackingTip();
      await runGit(dir, [...NO_HOOKS, 'push', '--quiet', 'origin', BRANCH]);
      await runGit(dir, ['update-ref', `refs/remotes/origin/${BRANCH}`, stale]);
      assert.equal(await this.originTip(), await this.head());
      assert.notEqual(await this.trackingTip(), await this.head());
    },
    originTip: async () =>
      (await runBash(origin, ['-c', `git rev-parse --verify --quiet refs/heads/${BRANCH}`])).stdout.trim(),
    records() {
      const d = join(dir, '.git', 'harness-push-refusals');
      return existsSync(d) ? readdirSync(d).filter((n) => !n.startsWith('.') && n !== 'handled') : [];
    },
  };
}

const output = (r) => `${r.stdout}\n${r.stderr}`;
const heldPaths = (r) =>
  r.stdout
    .split('\n')
    .filter((l) => l.startsWith('push-branch.sh: held workflow path: '))
    .map((l) => l.slice('push-branch.sh: held workflow path: '.length));

async function assertHeld(f, r, before, paths) {
  assert.equal(r.status, 0, output(r));
  assert.match(r.stdout, HOLD, output(r));
  assert.deepEqual(heldPaths(r), paths, output(r));
  assert.doesNotMatch(r.stdout, /refusing to push|pushed feat_x/, output(r));
  assert.equal(await f.originTip(), before, output(r));
  assert.deepEqual(f.records(), [], output(r));
}

test('a workflow change with --hold-workflows is held: no push, no record', async (t) => {
  const f = await adoptedFixture(t);
  const before = await f.originTip();
  await f.commitFiles(['.github/workflows/x.yml']);
  await assertHeld(f, await f.push('--hold-workflows'), before, ['.github/workflows/x.yml']);
});

test('the same change without the flag still refuses and writes the record', async (t) => {
  const f = await adoptedFixture(t);
  const before = await f.originTip();
  await f.commitFiles(['.github/workflows/x.yml']);
  const r = await f.push();
  assert.equal(r.status, 0, output(r));
  assert.match(r.stdout, REFUSED, output(r));
  assert.doesNotMatch(r.stdout, /holding the push|held workflow path/, output(r));
  assert.equal(await f.originTip(), before);
  assert.equal(f.records().length, 1, output(r));
});

test('two workflow paths in one commit are both listed', async (t) => {
  const f = await adoptedFixture(t);
  const before = await f.originTip();
  await f.commitFiles(['.github/workflows/a.yml', '.github/workflows/b.yml']);
  await assertHeld(f, await f.push('--hold-workflows'), before, [
    '.github/workflows/a.yml',
    '.github/workflows/b.yml',
  ]);
});

test('a nested docs/.github/workflows/y.yml is pushed normally under the flag', async (t) => {
  const f = await adoptedFixture(t);
  await f.commitFiles(['docs/.github/workflows/y.yml']);
  const r = await f.push('--hold-workflows');
  assert.equal(r.status, 0, output(r));
  assert.match(r.stdout, /push-branch\.sh: pushed feat_x to origin/, output(r));
  assert.doesNotMatch(r.stdout, /holding the push/, output(r));
  assert.equal(await f.originTip(), await f.head());
  assert.deepEqual(f.records(), []);
});

async function assertPushedWithoutHold(f, r) {
  assert.equal(r.status, 0, output(r));
  assert.match(r.stdout, /^push-branch\.sh: pushed feat_x to origin$/m, output(r));
  assert.doesNotMatch(r.stdout, /holding the push|held workflow path|could not refresh/, output(r));
  assert.equal(await f.originTip(), await f.head(), output(r));
  assert.equal(await f.trackingTip(), await f.originTip(), output(r));
  assert.deepEqual(f.records(), []);
}

test('a held commit pushed by hand behind a stale tracking ref is not held again', async (t) => {
  const f = await adoptedFixture(t);
  await f.commitFiles(['.github/workflows/x.yml']);
  await f.pushByHandElsewhere();
  await assertPushedWithoutHold(f, await f.push('--hold-workflows'));
});

test('behind the same stale tracking ref, one more ordinary commit lands', async (t) => {
  const f = await adoptedFixture(t);
  await f.commitFiles(['.github/workflows/x.yml']);
  await f.pushByHandElsewhere();
  await f.commitFiles(['ordinary.txt']);
  assert.notEqual(await f.originTip(), await f.head());
  await assertPushedWithoutHold(f, await f.push('--hold-workflows'));
});

test('an unreachable remote keeps the hold and says the ref was not refreshed', async (t) => {
  const f = await adoptedFixture(t);
  const before = await f.originTip();
  await f.commitFiles(['.github/workflows/x.yml']);
  await runGit(f.dir, ['remote', 'set-url', 'origin', join(f.dir, 'no-such-remote.git')]);
  const r = await f.push('--hold-workflows');
  await assertHeld(f, r, before, ['.github/workflows/x.yml']);
  assert.match(
    r.stdout,
    /^push-branch\.sh: could not refresh origin\/feat_x before judging the workflow files; using the last known state$/m,
    output(r),
  );
});

test('after a hand push of the held commit, the same call pushes the next ordinary commit', async (t) => {
  const f = await adoptedFixture(t);
  const before = await f.originTip();
  await f.commitFiles(['.github/workflows/x.yml']);
  await assertHeld(f, await f.push('--hold-workflows'), before, ['.github/workflows/x.yml']);
  await runGit(f.dir, [...NO_HOOKS, 'push', '--quiet', 'origin', BRANCH]);
  await f.commitFiles(['ordinary.txt']);
  const r = await f.push('--hold-workflows');
  assert.equal(r.status, 0, output(r));
  assert.match(r.stdout, /push-branch\.sh: pushed feat_x to origin/, output(r));
  assert.doesNotMatch(r.stdout, /holding the push/, output(r));
  assert.equal(await f.originTip(), await f.head());
  assert.deepEqual(f.records(), []);
});
