/**
 * The shipped `setup-worktree.sh`'s step 6: the flow walker's environment.
 *
 * **The rule these tests exist to enforce: with no argument the bootstrap builds its own checkout's
 * `<scriptsDir>/python/.venv` from its own workspace at `<scriptsDir>/python`; with `--target <clone>`
 * it builds `<clone>/<scriptsDir>/python/.venv` from the MAIN checkout's workspace, never the
 * clone's; a missing `uv`, a missing workspace and a failed sync each fail the bootstrap with exit 1
 * naming step 6.**
 *
 * The fixture is `cli/test/setup-worktree-clone-target.test.mjs`'s: a hand-built main checkout and
 * the clone `hr_clone_create_var` makes, with `commands.depInstall` and `commands.build` unset. The
 * flow-host workspace is planted by `plantFlowHostWorkspace` and committed, so the clone carries its
 * own copy and a `--target` run reading it would show the clone's path. `uv` is a stub on `PATH`
 * appending `UV_PROJECT_ENVIRONMENT` and its argv per call, so no case reaches the network or the
 * shared `uv` cache. The `no uv` case rebuilds the
 * process's `PATH` with every entry holding a `uv` replaced by links to its other executables.
 */

import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { chmod, cp, mkdir, mkdtemp, readdir, realpath, rm, symlink, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { delimiter, join } from 'node:path';
import test from 'node:test';

import { FLOW_HOST_DIRNAME, FLOW_HOST_ENV_DIRNAME } from '../dist/flowHost/layout.js';
import { PACKAGE_ROOT, plantFlowHostWorkspace, runBash, runGit } from './helpers/fixture.mjs';

const TEMPLATE_SCRIPTS = join(PACKAGE_ROOT, 'templates', 'scripts');
const LIB = join(TEMPLATE_SCRIPTS, 'lib', 'harness-run-lib.sh');
const SCRIPTS_DIR = 'scripts';
const CONFIG = {
  version: 1,
  defaultBranch: 'trunk',
  protectedBranches: ['trunk'],
  stateDir: 'devscene/',
  scriptsDir: SCRIPTS_DIR,
  githooksDir: 'githooks',
  layers: [],
  commands: {},
};
const BRANCH = 'feat_c';

const output = (result) => `${result.stdout}\n${result.stderr}`;

/** `<root>/<scriptsDir>/python`, the workspace. */
const workspaceOf = (root) => join(root, SCRIPTS_DIR, FLOW_HOST_DIRNAME);
/** `<root>/<scriptsDir>/python/.venv`. */
const environmentOf = (root) => join(root, SCRIPTS_DIR, FLOW_HOST_DIRNAME, FLOW_HOST_ENV_DIRNAME);

/**
 * A stub `uv` appending `<UV_PROJECT_ENVIRONMENT>|<argv>\n` to `UV_STUB_LOG`, then exiting 0 for
 * `lock` and `UV_STUB_EXIT` for anything else.
 */
const STUB_UV = `#!/usr/bin/env bash
printf '%s|%s\\n' "\${UV_PROJECT_ENVIRONMENT-}" "$*" >> "$UV_STUB_LOG"
if [ "\${1-}" = lock ]; then exit 0; fi
exit "\${UV_STUB_EXIT:-0}"
`;

/** The two calls a provision makes: the lock check against `workspace`, then the sync into `environment`. */
const provisionCalls = (workspace, environment) => [
  { environment: '', argv: `lock --check --offline --project ${workspace}` },
  { environment, argv: `sync --frozen --all-packages --no-dev --no-editable --project ${workspace}` },
];

/**
 * A main checkout on `trunk` carrying the configuration, a pre-push hook, the script with its `lib/`
 * and a committed flow-host workspace, and the clone of {@link BRANCH} at `<root>/main-feat_c`.
 *
 * @param {import('node:test').TestContext} t
 */
async function fixture(t) {
  const root = await realpath(await mkdtemp(join(tmpdir(), 'setup-flow-host-')));
  t.after(() => rm(root, { recursive: true, force: true }));
  const main = join(root, 'main');
  await mkdir(join(main, 'githooks'), { recursive: true });
  await runGit(main, ['init', '--quiet', '-b', 'trunk']);
  await runGit(main, ['config', 'user.email', 'fixture@example.invalid']);
  await runGit(main, ['config', 'user.name', 'Harness Fixture']);
  await writeFile(join(main, 'devscene.config.json'), `${JSON.stringify(CONFIG)}\n`);
  await writeFile(join(main, 'githooks', 'pre-push'), '#!/usr/bin/env bash\nexit 0\n', { mode: 0o755 });
  await mkdir(join(main, SCRIPTS_DIR));
  await cp(join(TEMPLATE_SCRIPTS, 'setup-worktree.sh'), join(main, SCRIPTS_DIR, 'setup-worktree.sh'));
  await cp(join(TEMPLATE_SCRIPTS, 'lib'), join(main, SCRIPTS_DIR, 'lib'), { recursive: true });
  await plantFlowHostWorkspace(join(main, SCRIPTS_DIR));
  await runGit(main, ['add', 'devscene.config.json', 'githooks', SCRIPTS_DIR]);
  await runGit(main, ['commit', '--quiet', '-m', 'fixture: seed']);
  await mkdir(join(main, 'devscene', 'autonomous_logs'), { recursive: true });

  const created = await runBash(root, [
    '-c',
    '. "$1" || exit 99; hr_clone_create_var "$2" "$3" trunk || { printf "%s\\n" "$HR_CLONE_REFUSAL" >&2; exit 1; }',
    'hr',
    LIB,
    main,
    BRANCH,
  ]);
  assert.equal(created.status, 0, output(created));

  const bin = join(root, 'bin');
  await mkdir(bin);
  await writeFile(join(bin, 'uv'), STUB_UV);
  await chmod(join(bin, 'uv'), 0o755);
  const log = join(root, 'uv.log');
  const script = join(main, SCRIPTS_DIR, 'setup-worktree.sh');

  return {
    root,
    main,
    clone: join(root, `main-${BRANCH}`),
    log,
    /** Run the bootstrap with the stub `uv` first on `PATH`; `env` is laid over that. */
    setup: (args = [], env = {}) =>
      runBash(root, [script, ...args], {
        PATH: `${bin}${delimiter}${process.env.PATH ?? ''}`,
        UV_STUB_LOG: log,
        ...env,
      }),
    /** The stub's record, one `{ environment, argv }` per call in order, or `null` when `uv` never ran. */
    uvCalls: () => {
      if (!existsSync(log)) return null;
      return readFileSync(log, 'utf8')
        .split('\n')
        .filter((line) => line !== '')
        .map((line) => {
          const bar = line.indexOf('|');
          return { environment: line.slice(0, bar), argv: line.slice(bar + 1) };
        });
    },
  };
}

/**
 * The process's `PATH` with every entry holding a `uv` replaced by a directory of links to that
 * entry's other names, so `command -v uv` fails and every other tool still resolves.
 *
 * @param {string} root a directory the test owns.
 */
async function pathWithoutUv(root) {
  const entries = (process.env.PATH ?? '').split(delimiter).filter((entry) => entry !== '');
  const out = [];
  for (const [i, entry] of entries.entries()) {
    if (!existsSync(join(entry, 'uv'))) {
      out.push(entry);
      continue;
    }
    const shadow = join(root, `no-uv-${i}`);
    await mkdir(shadow);
    for (const name of await readdir(entry)) {
      if (name !== 'uv') await symlink(join(entry, name), join(shadow, name));
    }
    out.push(shadow);
  }
  return out.join(delimiter);
}

test('(a) With no argument, the checkout’s own workspace is synced into its own environment', async (t) => {
  const f = await fixture(t);
  const result = await f.setup();
  assert.equal(result.status, 0, output(result));
  assert.deepEqual(f.uvCalls(), provisionCalls(workspaceOf(f.main), environmentOf(f.main)));
  assert.ok(result.stdout.includes(`flow-host: provisioned ${environmentOf(f.main)}\n`), output(result));
});

test('(b) With --target <clone>, the main checkout’s workspace is synced into the clone’s environment', async (t) => {
  const f = await fixture(t);
  assert.ok(existsSync(join(workspaceOf(f.clone), 'pyproject.toml')), 'the clone carries no flow host of its own');
  const result = await f.setup(['--target', f.clone]);
  assert.equal(result.status, 0, output(result));
  assert.deepEqual(f.uvCalls(), provisionCalls(workspaceOf(f.main), environmentOf(f.clone)));
});

test('(c) No uv on PATH fails the bootstrap with exit 1, naming step 6', async (t) => {
  const f = await fixture(t);
  const result = await f.setup([], { PATH: await pathWithoutUv(f.root) });
  assert.equal(result.status, 1, output(result));
  assert.ok(
    result.stderr.includes(
      `flow-host: provision: failed — uv is not on PATH; install uv, then run bash ${join(f.main, SCRIPTS_DIR)}/flow-host-provision.sh outside the sandbox\n`,
    ),
    output(result),
  );
  assert.ok(result.stderr.includes('setup-worktree.sh: step 6 (flow-host provision) failed\n'), output(result));
  assert.equal(f.uvCalls(), null, 'the stub uv ran');
});

test('(d) No flow-host workspace fails the bootstrap with exit 1, naming step 6, with uv never run', async (t) => {
  const f = await fixture(t);
  await rm(join(f.main, SCRIPTS_DIR, FLOW_HOST_DIRNAME), { recursive: true, force: true });
  const result = await f.setup();
  assert.equal(result.status, 1, output(result));
  assert.ok(
    result.stderr.includes(
      `flow-host: provision: failed — no flow host workspace at ${workspaceOf(f.main)} (no pyproject.toml); run npx devscene init --upgrade\n`,
    ),
    output(result),
  );
  assert.ok(result.stderr.includes('setup-worktree.sh: step 6 (flow-host provision) failed\n'), output(result));
  assert.equal(f.uvCalls(), null, 'uv ran with no flow host');
});

test('(e) A failed sync fails the bootstrap with exit 1, naming step 6', async (t) => {
  const f = await fixture(t);
  const result = await f.setup([], { UV_STUB_EXIT: '3' });
  assert.equal(result.status, 1, output(result));
  assert.ok(result.stderr.includes('flow-host: provision: failed (exit 3)\n'), output(result));
  assert.ok(result.stderr.includes('setup-worktree.sh: step 6 (flow-host provision) failed\n'), output(result));
});
