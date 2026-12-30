/**
 * `devscene-run-report` as a shipped package: written by `init`, provisioned with the others, and run by
 * `run-summary.sh` from the fixture `init` wrote.
 *
 * **The rule this suite enforces: `init` ships `devscene-run-report` beside the other shipped packages,
 * provisioning checks and syncs it with them, and `run-summary.sh` runs it from the tree `init` writes.**
 *
 * The shipped and provisioned cases need no environment: expected bytes are read from `dist/python/`,
 * and `uv` is a stub first on `PATH` appending its argv to a log, so no case reaches the network or
 * builds an environment. The two `run-summary.sh` cases borrow this checkout's provisioned environment
 * through `walkerFixture`, as every walker suite does, and skip where it was never built or lacks
 * `devscene-run-summary` or `devscene-run-reports`; they never build one. The missing-member line is
 * spelled from `lib/harness-run-lib.sh` → `hr_flow_host_provision`'s header rather than read from it.
 */

import assert from 'node:assert/strict';
import { accessSync, constants as fsConstants, existsSync, readFileSync } from 'node:fs';
import { chmod, mkdir, rm, writeFile } from 'node:fs/promises';
import { delimiter, join } from 'node:path';
import test from 'node:test';

import { FLOW_HOST_DIRNAME, flowHostEnvDir, stagedPythonDir } from '../dist/flowHost/layout.js';
import { flowHostProvisionInvocation } from '../dist/flowHost/provision.js';
import { createFixture, INIT_SCRIPTS_DIR, runBash, runCli, WORKSPACE_ROOT } from './helpers/fixture.mjs';
import { stateDirOf, walkerFixture, walkerUnavailable } from './helpers/walker.mjs';

const PACKAGE = 'devscene-run-report';
const SHIPPED_FILES = [`${PACKAGE}/pyproject.toml`, `${PACKAGE}/src/devscene_run_report/commands/run_summary.py`];
const CLAUDE_HOME_VARIABLE = 'CLAUDE_CONFIG_DIR';
const SCRIPTS_NEEDED = ['devscene-run-summary', 'devscene-run-reports'];

/** A stub `uv` appending its argv as one line to `UV_STUB_LOG`, then exiting 0. */
const STUB_UV = `#!/usr/bin/env bash
printf '%s\\n' "$*" >> "$UV_STUB_LOG"
exit 0
`;

const output = (result) => `${result.stdout}\n${result.stderr}`;

/** A fixture `init` wired under the suite's isolated environment, probe `off`, with a stub `uv` beside its own home. */
async function shippedFixture(t) {
  const home = await createFixture({ git: false });
  t.after(home.cleanup);
  const fixture = await createFixture({
    files: {
      'package.json': {
        name: 'fixture-project',
        private: true,
        version: '0.0.0',
        scripts: { typecheck: 'echo typecheck', test: 'echo test', build: 'echo build', dev: 'echo dev' },
      },
      'README.md': '# fixture project\n',
    },
  });
  t.after(fixture.cleanup);
  const { dir } = fixture;
  const init = await runCli(dir, ['init'], { [CLAUDE_HOME_VARIABLE]: home.dir });
  assert.equal(init.status, 0, output(init));
  await writeFile(join(home.dir, 'uv'), STUB_UV);
  await chmod(join(home.dir, 'uv'), 0o755);
  const log = join(home.dir, 'uv.log');
  const workspace = join(dir, INIT_SCRIPTS_DIR, FLOW_HOST_DIRNAME);
  const provision = () =>
    runBash(dir, [join(INIT_SCRIPTS_DIR, 'flow-host-provision.sh')], {
      PATH: `${home.dir}${delimiter}${process.env.PATH ?? ''}`,
      UV_STUB_LOG: log,
    });
  const uvCalls = () => (existsSync(log) ? readFileSync(log, 'utf8').split('\n').filter((line) => line !== '') : []);
  return { dir, workspace, provision, uvCalls };
}

test('init ships devscene-run-report byte for byte and lists it as a workspace member', async (t) => {
  const { workspace } = await shippedFixture(t);
  for (const relative of SHIPPED_FILES) {
    const copy = join(workspace, ...relative.split('/'));
    const staged = join(stagedPythonDir(), ...relative.split('/'));
    assert.ok(readFileSync(copy).equals(readFileSync(staged)), `${copy} differs from ${staged}`);
  }
  const root = readFileSync(join(workspace, 'pyproject.toml'), 'utf8');
  const workspaceTable = root.split(/^\[/m).find((table) => table.startsWith('tool.uv.workspace]'));
  assert.ok(workspaceTable, `no [tool.uv.workspace] table in ${root}`);
  const members = workspaceTable.match(/^members\s*=\s*\[([^\]]*)\]/m);
  assert.ok(members, `no members array in ${workspaceTable}`);
  assert.ok(
    members[1].split(',').map((entry) => entry.trim().replace(/^"|"$/g, '')).includes(PACKAGE),
    `${PACKAGE} is not among ${members[1]}`,
  );
});

test('flow-host-provision.sh syncs devscene-run-report with the others, and refuses without it', async (t) => {
  const repo = await shippedFixture(t);
  const provisioned = await repo.provision();
  assert.equal(provisioned.status, 0, output(provisioned));
  assert.ok(
    repo.uvCalls().includes(`sync --frozen --all-packages --no-dev --no-editable --project ${repo.workspace}`),
    repo.uvCalls().join('\n'),
  );

  await rm(join(repo.workspace, PACKAGE, 'pyproject.toml'));
  const refused = await repo.provision();
  assert.equal(refused.status, 1, output(refused));
  assert.ok(
    refused.stderr
      .split('\n')
      .includes(
        `flow-host: provision: failed — no flow host package ${PACKAGE} at ${join(repo.workspace, PACKAGE)}; run npx devscene init --upgrade`,
      ),
    output(refused),
  );
});

/** The reason the borrowed environment cannot run both run-report commands, or `false`. */
function unavailable() {
  const walker = walkerUnavailable();
  if (walker) return walker;
  const config = JSON.parse(readFileSync(join(WORKSPACE_ROOT, 'devscene.config.json'), 'utf8'));
  const bin = join(WORKSPACE_ROOT, flowHostEnvDir(config), 'bin');
  for (const script of SCRIPTS_NEEDED) {
    try {
      accessSync(join(bin, script), fsConstants.X_OK);
    } catch {
      return `${join(bin, script)} is not executable: run \`${flowHostProvisionInvocation(config)}\` from ${WORKSPACE_ROOT}, outside the sandbox`;
    }
  }
  return false;
}

const SKIP = unavailable();
const RUN_SUMMARY = `${INIT_SCRIPTS_DIR}/run-summary.sh`;

test('run-summary.sh write runs from the tree init writes', { skip: SKIP }, async (t) => {
  const { dir, branch, cleanup } = await walkerFixture({ parity: false, qa: false });
  t.after(cleanup);
  const result = await runBash(dir, [RUN_SUMMARY, 'write', branch]);
  assert.equal(result.status, 0, output(result));
  const summary = `${stateDirOf(dir)}/run_summaries/${branch}.md`;
  assert.equal(result.stdout.split('\n')[0], `written: ${summary}`, output(result));
  assert.ok(existsSync(join(dir, ...summary.split('/'))), `${summary} was not written`);
});

test('run-summary.sh report runs from the tree init writes', { skip: SKIP }, async (t) => {
  const { dir, branch, cleanup } = await walkerFixture({ parity: false, qa: false });
  t.after(cleanup);
  const returnFile = `${stateDirOf(dir)}/scratch/run-report-task-plan-writer.json`;
  await mkdir(join(dir, stateDirOf(dir), 'scratch'), { recursive: true });
  await writeFile(join(dir, ...returnFile.split('/')), '{"outcome":"returned","corpus_staleness":["an entry"]}');
  const result = await runBash(dir, [RUN_SUMMARY, 'report', branch, 'task-plan-writer', returnFile]);
  assert.equal(result.status, 0, output(result));
  assert.equal(result.stdout, 'recorded: task-plan-writer 1\n', output(result));
});
