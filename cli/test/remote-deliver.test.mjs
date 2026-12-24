/**
 * `remote-run.sh deliver <branch> <bundle_dir>`, the run workflow's hand-off of a completed run or round to review.
 *
 * **The rule these tests exist to enforce: a completed run or round ends with its pull request marked ready
 * and one `completed` comment on the pull request and one on its issue; any other bundle status posts
 * nothing, and a refused flip never fails the step.** Each arm is driven: an open draft (flipped with
 * `HARNESS_PR_TOKEN` when set, so the adopter's CI gets `ready_for_review`, else with the job's token, the
 * log line naming which), a refusal with `HARNESS_PR_TOKEN` (one retry with the job's token), an open
 * non-draft (with `HARNESS_PR_TOKEN`, turned back to a draft with the job's token and then flipped; a refused
 * conversion is one warning and no flip; without it, no call), a refused flip (one warning, both comments
 * still posted), no pull request open (the fallback draft create, then the flip), a round's bundle, no issue,
 * `HARNESS_PR_TOKEN` scoping the create and the flip alone, GitHub's Actions refusal (no retry, the setting named on the issue alone), any
 * other create failure (one retry without `--draft`, then the compare link on the issue alone), a bundle
 * that is not `completed` or is missing, the forge coupling off, and `phases.qa` naming the local
 * interactive-test step still owed. A task run's, a docs run's and a round's comments carry the outcome line of
 * their own section of the run summary and the file's link at origin's tip, and no other text of the file, on
 * every comment site, the create-failure arm's issue-only comment included; a section with no outcome line
 * carries the link alone. The round is the one origin's ledger names. With no summary on origin, or one holding
 * only a docs run's section, a task run's comments are as without one and one line says so; a docs run or a
 * round with no summary or no section of its own there, and a round with no user-review ledger, has its
 * comments as without one and prints no such line.
 *
 * The fixture is `remote-report.test.mjs`'s — `feat_x` on origin with its provenance line for issue 7 and
 * its ledger — plus a bundle directory whose `status.json` (schema `1`) the test writes. `gh` is a stub
 * reached through `DEVSCENE_GH_CLI`: it logs each argument vector with any `body=@` / `--body-file`
 * content and the `GH_TOKEN` it ran with, answers `pr list` from `STUB_PRS`, `pr create` with
 * `https://github.com/octo/fixture/pull/12`, `pr ready` with nothing, and fails a call starting
 * `STUB_FAIL_ON` with `STUB_FAIL_MESSAGE` up to `STUB_FAIL_TIMES` times. No case reaches the network.
 */

import assert from 'node:assert/strict';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';

import { createFixture, INIT_SCRIPTS_DIR, runBash, runCli, runGit } from './helpers/fixture.mjs';

const SCRIPT = `${INIT_SCRIPTS_DIR}/remote-run.sh`;
const STATE_DIR = 'devscene';
const REPOSITORY = 'octo/fixture';
const ISSUE_URL = `https://github.com/${REPOSITORY}/issues/7`;
const FORBIDDEN = 'GitHub Actions is not permitted to create or approve pull requests';
const JOB_TOKEN = 'job-token';
const PR_TOKEN = 'pr-token';
const SUMMARY_PATH = `${STATE_DIR}/run_summaries/feat_x.md`;
const OUTCOME = '**Outcome:** ready for review — 3 commit(s) on feat_x ahead of origin/dev, 0 not on the remote';
const SUMMARY = `# Run summary — feat_x\n\n## Task run\n\n${OUTCOME}\n\n### Phases\n`;
const NO_OUTCOME_SUMMARY = '# Run summary — feat_x\n\n## Task run\n\n### Phases\n';
const ROUND_1_OUTCOME = '**Outcome:** round 1 finished — 1 finding fixed';
const ROUND_2_OUTCOME = '**Outcome:** round 2 finished — 4 findings fixed';
const ROUND_1_SECTION = `\n## User-review round 1\n\n${ROUND_1_OUTCOME}\n\n### Phases\n`;
const ROUND_2_SECTION = `\n## User-review round 2\n\n${ROUND_2_OUTCOME}\n\n### Phases\n`;
const ROUND_2_LEDGER = '# Flow progress — feat_x   (engine: user_review, round 2)\n\n- [x] R5\n';
const TASK_LEDGER = '# Flow progress — feat_x   (engine: task)\n\n- [x] D\n';
const DOCS_OUTCOME = '**Outcome:** ready for review — 9 commit(s) on feat_x ahead of origin/dev, 3 not on the remote';
const DOCS_OWED = 'setup — two sources disagree';
const DOCS_REST = `### Results\n\n- **Documents:** 4 of 6 checklist entries written\n\n### Owed before branch merge\n\n- **Documents that need a person's review:**\n  - ${DOCS_OWED}\n`;
const DOCS_SECTION = `\n## Docs catalog run\n\n${DOCS_OUTCOME}\n\n${DOCS_REST}`;
const DOCS_ONLY_SUMMARY = `# Run summary — feat_x\n${DOCS_SECTION}`;
const NO_SUMMARY_LINE =
  'remote-run.sh: deliver: feat_x has no run summary at devscene/run_summaries/feat_x.md on origin; the completed comment carries none';

const STUB = `#!/usr/bin/env node
const { appendFileSync, existsSync, readFileSync, writeFileSync } = require('node:fs');
const args = process.argv.slice(2);
const at = args.findIndex((arg) => arg.startsWith('body=@'));
const fileAt = args.indexOf('--body-file');
const body = at >= 0 ? readFileSync(args[at].slice('body=@'.length), 'utf8')
  : fileAt >= 0 ? readFileSync(args[fileAt + 1], 'utf8') : null;
appendFileSync(process.env.STUB_LOG, JSON.stringify({ args, body, token: process.env.GH_TOKEN ?? null }) + '\\n');
if (process.env.STUB_FAIL_ON && args.join(' ').startsWith(process.env.STUB_FAIL_ON)) {
  const counter = process.env.STUB_LOG + '.fails';
  const failed = existsSync(counter) ? Number(readFileSync(counter, 'utf8')) : 0;
  if (failed < Number(process.env.STUB_FAIL_TIMES || '1')) {
    writeFileSync(counter, String(failed + 1));
    process.stderr.write((process.env.STUB_FAIL_MESSAGE || 'stub gh failure') + '\\n');
    process.exit(1);
  }
}
if (args[0] === 'pr' && args[1] === 'list') {
  process.stdout.write(process.env.STUB_PRS || '[]');
} else if (args[0] === 'pr' && args[1] === 'create') {
  process.stdout.write('https://github.com/octo/fixture/pull/12\\n');
} else if (args[0] === 'pr' && args[1] === 'ready') {
  process.stdout.write('');
} else if (args[0] === 'run' && args[1] === 'list') {
  process.stdout.write('[]');
} else if (args[0] === 'api' && /^repos\\/[^/]+\\/[^/]+\\/issues\\/[0-9]+\\/labels$/.test(args[1] ?? '')) {
  process.stdout.write('[]');
} else if (args[0] === 'api') {
  process.stdout.write('{}');
}
`;

/**
 * An adopted fixture on `origin` with `feat_x` pushed carrying its task prompt (with its provenance line
 * unless `issue` is false) and its ledger (none when `ledger` is null), and a bundle directory.
 *
 * @param {import('node:test').TestContext} t
 * @param {{ forge?: string | null, qa?: boolean, status?: string | null, engine?: string | null, issue?: boolean, summary?: string | null, ledger?: string | null }} [options]
 */
async function deliverFixture(
  t,
  { forge = 'github', qa = false, status = 'completed', engine = 'task', issue = true, summary = null, ledger = '# Progress\n' } = {},
) {
  const fixture = await createFixture({
    files: {
      'package.json': { name: 'fixture-project', private: true, version: '0.0.0', scripts: { test: 'echo test' } },
    },
  });
  t.after(fixture.cleanup);
  const { dir } = fixture;
  const init = await runCli(dir, ['init']);
  assert.equal(init.status, 0, `init exited ${init.status}\n${init.stdout}\n${init.stderr}`);

  const configPath = join(dir, 'devscene.config.json');
  const config = JSON.parse(readFileSync(configPath, 'utf8'));
  config.execution = { target: 'github-actions' };
  if (forge === null) delete config.forge;
  else config.forge = forge;
  config.phases = { ...config.phases, qa };
  writeFileSync(configPath, `${JSON.stringify(config, null, 2)}\n`);
  await runGit(dir, ['add', '-A']);
  await runGit(dir, ['commit', '--quiet', '--no-verify', '-m', 'fixture: adopt the harness']);
  await runGit(dir, ['push', '--quiet', '--force', '--no-verify', 'origin', `HEAD:refs/heads/${config.defaultBranch}`]);

  await runGit(dir, ['checkout', '--quiet', '-b', 'feat_x']);
  const files = [`${STATE_DIR}/task_prompts/feat_x_task_prompt.md`];
  mkdirSync(join(dir, STATE_DIR, 'task_prompts'), { recursive: true });
  const provenance = issue ? `\n---\n\nStarted from ${ISSUE_URL} by @alice, who applied the label \`devscene\`.\n` : '';
  writeFileSync(join(dir, files[0]), `# Add comments\n\nDo it.\n${provenance}`);
  if (ledger !== null) {
    const ledgerPath = `${STATE_DIR}/flow_progress/feat_x_progress.md`;
    files.push(ledgerPath);
    mkdirSync(join(dir, STATE_DIR, 'flow_progress'), { recursive: true });
    writeFileSync(join(dir, ledgerPath), ledger);
  }
  if (summary !== null) {
    files.push(SUMMARY_PATH);
    mkdirSync(join(dir, STATE_DIR, 'run_summaries'), { recursive: true });
    writeFileSync(join(dir, SUMMARY_PATH), summary);
  }
  await runGit(dir, ['add', '--force', ...files]);
  await runGit(dir, ['commit', '--quiet', '--no-verify', '-m', 'fixture: feat_x']);
  const push = await runGit(dir, ['push', '--quiet', '--no-verify', 'origin', 'HEAD:refs/heads/feat_x']);
  assert.equal(push.status, 0, push.stderr);
  await runGit(dir, ['checkout', '--quiet', config.defaultBranch]);

  const stubDir = join(dir, STATE_DIR, 'stub');
  const runnerTemp = join(stubDir, 'runner-temp');
  const bundle = join(stubDir, 'bundle');
  mkdirSync(runnerTemp, { recursive: true });
  mkdirSync(bundle, { recursive: true });
  if (status !== null) {
    const record = { schema: '1', branch: 'feat_x', status };
    if (engine !== null) record.engine = engine;
    writeFileSync(join(bundle, 'status.json'), JSON.stringify(record));
  }
  const stub = join(stubDir, 'gh');
  writeFileSync(stub, STUB, { mode: 0o755 });
  const log = join(stubDir, 'gh.log');

  const tip = (await runGit(dir, ['rev-parse', 'refs/remotes/origin/feat_x'])).stdout.trim();

  return {
    defaultBranch: config.defaultBranch,
    tip,
    /** @param {Record<string, string>} [env] */
    deliver: (env = {}) =>
      runBash(dir, [SCRIPT, 'deliver', 'feat_x', bundle], {
        DEVSCENE_GH_CLI: stub,
        STUB_LOG: log,
        GITHUB_REPOSITORY: REPOSITORY,
        GITHUB_SERVER_URL: 'https://github.com',
        GITHUB_RUN_ID: '',
        GH_TOKEN: JOB_TOKEN,
        RUNNER_TEMP: runnerTemp,
        HARNESS_PR_TOKEN: '',
        STUB_PRS: '',
        STUB_FAIL_ON: '',
        STUB_FAIL_MESSAGE: '',
        STUB_FAIL_TIMES: '',
        ...env,
      }),
    /** @returns {{ args: string[], body: string | null, token: string | null, line: string }[]} */
    calls: () =>
      existsSync(log)
        ? readFileSync(log, 'utf8')
            .split('\n')
            .filter(Boolean)
            .map((line) => {
              const { args, body, token } = JSON.parse(line);
              return { args, body, token, line: args.join(' ') };
            })
        : [],
  };
}

const openDraft = JSON.stringify([{ number: 12, isCrossRepository: false, isDraft: true }]);
const openReady = JSON.stringify([{ number: 12, isCrossRepository: false, isDraft: false }]);

const creates = (calls) => calls.filter((call) => call.args[0] === 'pr' && call.args[1] === 'create');
const readies = (calls) => calls.filter((call) => call.args[0] === 'pr' && call.args[1] === 'ready');
const commentsOn = (calls, n) =>
  calls.filter((call) => call.line.startsWith(`api --method POST repos/${REPOSITORY}/issues/${n}/comments `));
const allComments = (calls) => calls.filter((call) => /^api --method POST repos\/[^ ]+\/issues\/\d+\/comments /.test(call.line));
const labelAdds = (calls, n) =>
  calls
    .filter((call) => call.line.startsWith(`api --method POST repos/${REPOSITORY}/issues/${n}/labels `))
    .map((call) => call.args.at(-1));
const MARKER = '<!-- devscene event=completed branch=feat_x -->\n';

const FLIP_ARGS = ['pr', 'ready', '12', '--repo', REPOSITORY];
const UNDO_ARGS = [...FLIP_ARGS, '--undo'];
const warningsOf = (result) => `${result.stdout}\n${result.stderr}`.split('\n').filter((line) => line.startsWith('::warning::'));

/** Every `pr ready` call carries the job's token: the case with `HARNESS_PR_TOKEN` unset. */
function assertReadyTokens(calls) {
  for (const call of readies(calls)) assert.equal(call.token, JOB_TOKEN, call.line);
}

test('an open draft is marked ready with HARNESS_PR_TOKEN, commented on it and on its issue, and set done', async (t) => {
  const f = await deliverFixture(t);
  const result = await f.deliver({ STUB_PRS: openDraft, HARNESS_PR_TOKEN: PR_TOKEN });
  assert.equal(result.status, 0, result.stderr);
  const calls = f.calls();
  assert.equal(creates(calls).length, 0);
  const flips = readies(calls);
  assert.equal(flips.length, 1);
  assert.deepEqual(flips[0].args, FLIP_ARGS);
  assert.equal(flips[0].token, PR_TOKEN);
  assert.match(result.stdout, /^remote-run\.sh: deliver: marked pull request #12 ready for review with DEVSCENE_GIT_TOKEN$/m);
  for (const call of calls) if (call !== flips[0]) assert.notEqual(call.token, PR_TOKEN, call.line);
  assert.equal(allComments(calls).length, 2);
  const [onPr] = commentsOn(calls, 12);
  assert.match(onPr.body, /run on `feat_x` completed, and this pull request is now marked ready for your review/);
  assert.match(onPr.body, /requests changes starts another round/);
  assert.ok(onPr.body.endsWith(MARKER), onPr.body);
  const [onIssue] = commentsOn(calls, 7);
  assert.match(onIssue.body, /#12/);
  assert.match(onIssue.body, /https:\/\/github\.com\/octo\/fixture\/pull\/12/);
  assert.ok(onIssue.body.endsWith(MARKER), onIssue.body);
  assert.doesNotMatch(onIssue.body, /branch-qa-test/);
  assert.deepEqual(labelAdds(calls, 7), ['labels[]=devscene: done']);
  assert.deepEqual(labelAdds(calls, 12), ['labels[]=devscene: done']);
});

test('with HARNESS_PR_TOKEN unset, an open draft is marked ready with the job token and the line says so', async (t) => {
  const f = await deliverFixture(t);
  const result = await f.deliver({ STUB_PRS: openDraft });
  assert.equal(result.status, 0, result.stderr);
  const flips = readies(f.calls());
  assert.equal(flips.length, 1);
  assert.deepEqual(flips[0].args, FLIP_ARGS);
  assert.equal(flips[0].token, JOB_TOKEN);
  assert.match(result.stdout, /^remote-run\.sh: deliver: marked pull request #12 ready for review with the job's token$/m);
});

test('a flip refused with HARNESS_PR_TOKEN is retried once with the job token, as one warning line', async (t) => {
  const f = await deliverFixture(t);
  const result = await f.deliver({
    STUB_PRS: openDraft, HARNESS_PR_TOKEN: PR_TOKEN, STUB_FAIL_ON: 'pr ready', STUB_FAIL_MESSAGE: 'nope', STUB_FAIL_TIMES: '1',
  });
  assert.equal(result.status, 0, result.stderr);
  const calls = f.calls();
  const flips = readies(calls);
  assert.equal(flips.length, 2);
  assert.deepEqual(flips.map((call) => [call.args, call.token]), [[FLIP_ARGS, PR_TOKEN], [FLIP_ARGS, JOB_TOKEN]]);
  const warnings = warningsOf(result);
  assert.equal(warnings.length, 1);
  assert.match(warnings[0], /DEVSCENE_GIT_TOKEN was refused: .*nope.*retrying once with the job's token/);
  assert.match(result.stdout, /^remote-run\.sh: deliver: marked pull request #12 ready for review with the job's token$/m);
  assert.match(commentsOn(calls, 12)[0].body, /now marked ready for your review/);
});

test('with HARNESS_PR_TOKEN set, an open non-draft is turned back to a draft with the job token, then flipped with HARNESS_PR_TOKEN', async (t) => {
  const f = await deliverFixture(t);
  const result = await f.deliver({ STUB_PRS: openReady, HARNESS_PR_TOKEN: PR_TOKEN });
  assert.equal(result.status, 0, result.stderr);
  const calls = f.calls();
  const ready = readies(calls);
  assert.deepEqual(ready.map((call) => [call.args, call.token]), [[UNDO_ARGS, JOB_TOKEN], [FLIP_ARGS, PR_TOKEN]]);
  assert.ok(calls.indexOf(ready[0]) < calls.indexOf(ready[1]));
  assert.match(
    result.stdout,
    /^remote-run\.sh: deliver: turned pull request #12 back to a draft so marking it ready fires ready_for_review on this tip$/m,
  );
  assert.match(result.stdout, /ready for review with DEVSCENE_GIT_TOKEN$/m);
  assert.deepEqual(warningsOf(result), []);
  assert.match(commentsOn(calls, 12)[0].body, /now marked ready for your review/);
});

test('a refused conversion back to a draft is one warning, no flip, and the not-a-draft comment', async (t) => {
  const f = await deliverFixture(t);
  const result = await f.deliver({
    STUB_PRS: openReady,
    HARNESS_PR_TOKEN: PR_TOKEN,
    STUB_FAIL_ON: UNDO_ARGS.join(' '),
    STUB_FAIL_MESSAGE: 'Draft pull requests are not supported',
    STUB_FAIL_TIMES: '5',
  });
  assert.equal(result.status, 0, result.stderr);
  const calls = f.calls();
  const ready = readies(calls);
  assert.deepEqual(ready.map((call) => call.args), [UNDO_ARGS]);
  assert.equal(ready[0].token, JOB_TOKEN);
  const warnings = warningsOf(result);
  assert.equal(warnings.length, 1);
  assert.match(warnings[0], /Draft pull requests are not supported/);
  assert.match(warnings[0], /no ready_for_review fires on this tip/);
  const [onPr] = commentsOn(calls, 12);
  assert.match(onPr.body, /This pull request is not a draft/);
  assert.match(onPr.body, /left as it is/);
});

test('with HARNESS_PR_TOKEN unset, an open non-draft gets no pr ready call of either form and the not-a-draft sentence', async (t) => {
  const f = await deliverFixture(t);
  const result = await f.deliver({ STUB_PRS: openReady });
  assert.equal(result.status, 0, result.stderr);
  const calls = f.calls();
  assert.equal(creates(calls).length, 0);
  assert.equal(readies(calls).length, 0);
  const [onPr] = commentsOn(calls, 12);
  assert.match(onPr.body, /This pull request is not a draft/);
  assert.match(onPr.body, /left as it is/);
  assert.equal(commentsOn(calls, 7).length, 1);
});

test('a refused flip is one warning line, exit 0, the refused sentence, and both comments still posted', async (t) => {
  const f = await deliverFixture(t);
  const result = await f.deliver({ STUB_PRS: openDraft, STUB_FAIL_ON: 'pr ready', STUB_FAIL_MESSAGE: 'nope', STUB_FAIL_TIMES: '5' });
  assert.equal(result.status, 0, result.stderr);
  const warnings = `${result.stdout}\n${result.stderr}`.split('\n').filter((line) => line.startsWith('::warning::'));
  assert.equal(warnings.length, 1);
  assert.match(warnings[0], /nope/);
  const calls = f.calls();
  assert.equal(readies(calls).length, 1);
  assertReadyTokens(calls);
  const [onPr] = commentsOn(calls, 12);
  assert.match(onPr.body, /Marking this draft ready for review was refused; mark it ready by hand/);
  const onIssue = commentsOn(calls, 7);
  assert.equal(onIssue.length, 1);
  assert.match(onIssue[0].body, /still a draft — marking it ready for review was refused/);
  assert.doesNotMatch(onIssue[0].body, /is ready for your review/);
  assert.deepEqual(labelAdds(calls, 12), ['labels[]=devscene: done']);
});

test('with no pull request open, the fallback draft create runs with HARNESS_PR_TOKEN and then the flip', async (t) => {
  const f = await deliverFixture(t);
  const result = await f.deliver({ HARNESS_PR_TOKEN: PR_TOKEN });
  assert.equal(result.status, 0, result.stderr);
  assert.match(result.stdout, /no open pull request at completion/);
  const calls = f.calls();
  const made = creates(calls);
  assert.equal(made.length, 1);
  assert.deepEqual(made[0].args.slice(0, 9), [
    'pr', 'create', '--repo', REPOSITORY, '--base', f.defaultBranch, '--head', 'feat_x', '--draft',
  ]);
  assert.equal(made[0].token, PR_TOKEN);
  assert.equal(made[0].args[made[0].args.indexOf('--title') + 1], 'Add comments');
  assert.match(made[0].body, /\nStarted from #7\.\n/);
  assert.doesNotMatch(made[0].body, /\b(closes|fixes|resolves) #/i);
  for (const cmd of ['@dev-scene answer <n>', '@dev-scene pause', '@dev-scene resume', '@dev-scene stop', '@dev-scene clear', '@dev-scene status']) {
    assert.ok(made[0].body.includes(`\`${cmd}\``), made[0].body);
  }
  assert.ok(made[0].body.endsWith('<!-- devscene event=pull-request branch=feat_x -->\n'), made[0].body);
  const createAt = calls.indexOf(made[0]);
  const flips = readies(calls);
  assert.equal(flips.length, 1);
  assert.ok(calls.indexOf(flips[0]) > createAt);
  assert.equal(flips[0].token, PR_TOKEN);
  for (const call of calls) if (call !== made[0] && call !== flips[0]) assert.notEqual(call.token, PR_TOKEN, call.line);
  assert.match(commentsOn(calls, 12)[0].body, /now marked ready/);
  assert.match(commentsOn(calls, 7)[0].body, /\/pull\/12/);
});

test('a round\'s bundle posts the round-finished texts', async (t) => {
  const f = await deliverFixture(t, { engine: 'user_review' });
  const result = await f.deliver({ STUB_PRS: openDraft });
  assert.equal(result.status, 0, result.stderr);
  const calls = f.calls();
  assert.equal(readies(calls).length, 1);
  assert.match(commentsOn(calls, 12)[0].body, /round on `feat_x` finished, and this pull request is marked ready for review again/);
  const [onIssue] = commentsOn(calls, 7);
  assert.match(onIssue.body, /round on `feat_x` finished\. Pull request #12 is ready for review again: https:\/\/github\.com\/octo\/fixture\/pull\/12/);
});

test('with no issue, only the pull request is commented on and labelled', async (t) => {
  const f = await deliverFixture(t, { issue: false });
  const result = await f.deliver({ STUB_PRS: openDraft });
  assert.equal(result.status, 0, result.stderr);
  const calls = f.calls();
  assert.equal(allComments(calls).length, 1);
  assert.equal(commentsOn(calls, 12).length, 1);
  assert.deepEqual(labelAdds(calls, 12), ['labels[]=devscene: done']);
  assert.deepEqual(labelAdds(calls, 7), []);
});

for (const [label, status] of [['a parked bundle', 'parked'], ['no status.json', null]]) {
  test(`${label} calls no gh at all and exits 0`, async (t) => {
    const f = await deliverFixture(t, { status });
    const result = await f.deliver();
    assert.equal(result.status, 0, result.stderr);
    assert.deepEqual(f.calls(), []);
  });
}

test('the Actions refusal is not retried, and the issue alone names the setting and DEVSCENE_GIT_TOKEN', async (t) => {
  const f = await deliverFixture(t);
  const result = await f.deliver({
    STUB_FAIL_ON: 'pr create',
    STUB_FAIL_MESSAGE: `pull request create failed: GraphQL: ${FORBIDDEN} (createPullRequest)`,
    STUB_FAIL_TIMES: '5',
  });
  assert.equal(result.status, 0, result.stderr);
  const calls = f.calls();
  assert.equal(creates(calls).length, 1);
  assert.equal(readies(calls).length, 0);
  const [posted] = commentsOn(calls, 7);
  assert.match(posted.body, /Allow GitHub Actions to create and approve pull requests/);
  assert.match(posted.body, /DEVSCENE_GIT_TOKEN/);
  assert.equal(allComments(calls).length, 1);
  assert.deepEqual(labelAdds(calls, 7), ['labels[]=devscene: done']);
});

test('another create failure is retried once without --draft, and the not-a-draft result is not flipped', async (t) => {
  const f = await deliverFixture(t);
  const result = await f.deliver({ STUB_FAIL_ON: 'pr create', STUB_FAIL_TIMES: '1' });
  assert.equal(result.status, 0, result.stderr);
  const calls = f.calls();
  const made = creates(calls);
  assert.equal(made.length, 2);
  assert.ok(made[0].args.includes('--draft'));
  assert.ok(!made[1].args.includes('--draft'));
  assert.equal(readies(calls).length, 0);
  assert.match(commentsOn(calls, 12)[0].body, /not a draft/);
  assert.match(commentsOn(calls, 7)[0].body, /\/pull\/12/);
});

test('a second create failure names gh\'s error and the branch to open it from, on the issue alone', async (t) => {
  const f = await deliverFixture(t);
  const result = await f.deliver({ STUB_FAIL_ON: 'pr create', STUB_FAIL_TIMES: '5', STUB_FAIL_MESSAGE: 'boom' });
  assert.equal(result.status, 0, result.stderr);
  const calls = f.calls();
  assert.equal(creates(calls).length, 2);
  assert.equal(allComments(calls).length, 1);
  const [posted] = commentsOn(calls, 7);
  assert.match(posted.body, /boom/);
  assert.match(posted.body, /compare\/[^ ]+\.\.\.feat_x/);
});

test('with the forge coupling off, deliver calls no gh at all', async (t) => {
  const f = await deliverFixture(t, { forge: null });
  const result = await f.deliver();
  assert.equal(result.status, 0, result.stderr);
  assert.deepEqual(f.calls(), []);
  assert.match(result.stdout, /forge coupling is off/);
});

test('with phases.qa true each comment names the local branch-qa-test still owed', async (t) => {
  const f = await deliverFixture(t, { qa: true });
  const result = await f.deliver({ STUB_PRS: openDraft });
  assert.equal(result.status, 0, result.stderr);
  const calls = f.calls();
  assert.match(commentsOn(calls, 7)[0].body, /\/devscene:branch-qa-test feat_x/);
  assert.match(commentsOn(calls, 12)[0].body, /\/devscene:branch-qa-test feat_x/);
});

const summaryLink = (tip) => `Run summary: https://github.com/octo/fixture/blob/${tip}/devscene/run_summaries/feat_x.md`;

test('a task run\'s comments carry the summary\'s outcome line and its link before the marker', async (t) => {
  const f = await deliverFixture(t, { summary: SUMMARY });
  assert.match(f.tip, /^[0-9a-f]{40}$/);
  const result = await f.deliver({ STUB_PRS: openDraft });
  assert.equal(result.status, 0, result.stderr);
  assert.ok(!result.stdout.includes(NO_SUMMARY_LINE), result.stdout);
  const calls = f.calls();
  const bodies = [commentsOn(calls, 12)[0].body, commentsOn(calls, 7)[0].body];
  for (const body of bodies) {
    assert.ok(body.includes(`\n\n${OUTCOME}\n${summaryLink(f.tip)}\n`), body);
    assert.ok(body.indexOf(summaryLink(f.tip)) < body.indexOf(MARKER), body);
    assert.ok(body.endsWith(MARKER), body);
    assert.doesNotMatch(body, /### Phases/);
  }
});

test('a task run with no summary on origin posts no link and prints the no-summary line', async (t) => {
  const f = await deliverFixture(t);
  const result = await f.deliver({ STUB_PRS: openDraft });
  assert.equal(result.status, 0, result.stderr);
  assert.ok(result.stdout.split('\n').includes(NO_SUMMARY_LINE), result.stdout);
  assert.deepEqual(warningsOf(result), []);
  const calls = f.calls();
  assert.equal(allComments(calls).length, 2);
  for (const call of allComments(calls)) assert.ok(!call.body.includes('Run summary:'), call.body);
});

test('a round\'s comments carry no summary when the file holds no round\'s section and the ledger names no round, and print no no-summary line', async (t) => {
  const f = await deliverFixture(t, { engine: 'user_review', summary: SUMMARY });
  const result = await f.deliver({ STUB_PRS: openDraft });
  assert.equal(result.status, 0, result.stderr);
  assert.ok(!result.stdout.includes('has no run summary'), result.stdout);
  const calls = f.calls();
  assert.equal(allComments(calls).length, 2);
  for (const call of allComments(calls)) assert.ok(!call.body.includes('Run summary:'), call.body);
});

test('a summary with no outcome line gives the comments the link alone', async (t) => {
  const f = await deliverFixture(t, { summary: NO_OUTCOME_SUMMARY });
  const result = await f.deliver({ STUB_PRS: openDraft });
  assert.equal(result.status, 0, result.stderr);
  const calls = f.calls();
  assert.equal(allComments(calls).length, 2);
  for (const call of allComments(calls)) {
    assert.ok(call.body.includes(`requests changes starts another round.\n\n${summaryLink(f.tip)}\n`), call.body);
    assert.ok(!call.body.includes('**Outcome:**'), call.body);
  }
});

test('with no pull request opened, the issue-only comment carries the summary block', async (t) => {
  const f = await deliverFixture(t, { summary: SUMMARY });
  const result = await f.deliver({ STUB_FAIL_ON: 'pr create', STUB_FAIL_TIMES: '5', STUB_FAIL_MESSAGE: 'boom' });
  assert.equal(result.status, 0, result.stderr);
  const calls = f.calls();
  assert.equal(allComments(calls).length, 1);
  const [posted] = commentsOn(calls, 7);
  assert.match(posted.body, /boom/);
  assert.ok(posted.body.includes(`\n\n${OUTCOME}\n${summaryLink(f.tip)}\n`), posted.body);
  assert.ok(posted.body.endsWith(MARKER), posted.body);
});

test('a round\'s comments carry its own section\'s outcome line and the link, and nothing else of the file', async (t) => {
  const f = await deliverFixture(t, {
    engine: 'user_review',
    ledger: ROUND_2_LEDGER,
    summary: `${SUMMARY}${ROUND_1_SECTION}${ROUND_2_SECTION}`,
  });
  const result = await f.deliver({ STUB_PRS: openDraft });
  assert.equal(result.status, 0, result.stderr);
  assert.ok(!result.stdout.includes('has no run summary'), result.stdout);
  const calls = f.calls();
  assert.equal(allComments(calls).length, 2);
  for (const { body } of [commentsOn(calls, 12)[0], commentsOn(calls, 7)[0]]) {
    assert.ok(body.includes(`\n\n${ROUND_2_OUTCOME}\n${summaryLink(f.tip)}\n`), body);
    assert.equal(body.split('**Outcome:**').length, 2, body);
    assert.doesNotMatch(body, /### Phases|## User-review round|## Task run/);
    assert.ok(body.endsWith(MARKER), body);
  }
});

test('with no pull request opened, a round\'s issue-only comment carries its outcome line and the link', async (t) => {
  const f = await deliverFixture(t, { engine: 'user_review', ledger: ROUND_2_LEDGER, summary: `${SUMMARY}${ROUND_2_SECTION}` });
  const result = await f.deliver({ STUB_FAIL_ON: 'pr create', STUB_FAIL_TIMES: '5', STUB_FAIL_MESSAGE: 'boom' });
  assert.equal(result.status, 0, result.stderr);
  const calls = f.calls();
  assert.equal(allComments(calls).length, 1);
  const [posted] = commentsOn(calls, 7);
  assert.match(posted.body, /boom/);
  assert.ok(posted.body.includes(`\n\n${ROUND_2_OUTCOME}\n${summaryLink(f.tip)}\n`), posted.body);
  assert.ok(posted.body.endsWith(MARKER), posted.body);
});

for (const [label, ledger, summary] of [
  ['the file holds only the task run\'s section', ROUND_2_LEDGER, SUMMARY],
  ['its heading is only the start of a longer line', ROUND_2_LEDGER, `${SUMMARY}\n## User-review round 21\n\n${ROUND_1_OUTCOME}\n`],
  ['no summary is on origin', ROUND_2_LEDGER, null],
  ['there is no ledger', null, `${SUMMARY}${ROUND_2_SECTION}`],
  ['the ledger is a task run\'s', TASK_LEDGER, `${SUMMARY}${ROUND_2_SECTION}`],
]) {
  test(`a round's comments carry no summary and nothing is printed when ${label}`, async (t) => {
    const f = await deliverFixture(t, { engine: 'user_review', ledger, summary });
    const result = await f.deliver({ STUB_PRS: openDraft });
    assert.equal(result.status, 0, result.stderr);
    assert.doesNotMatch(`${result.stdout}\n${result.stderr}`, /run summary/);
    const calls = f.calls();
    assert.equal(allComments(calls).length, 2);
    for (const { body } of allComments(calls)) assert.doesNotMatch(body, /Run summary:|\*\*Outcome:\*\*/);
  });
}

test('a round\'s section with no outcome line gives the comments the link alone', async (t) => {
  const f = await deliverFixture(t, {
    engine: 'user_review',
    ledger: ROUND_2_LEDGER,
    summary: `${SUMMARY}\n## User-review round 2\n\n### Phases\n${ROUND_1_SECTION}`,
  });
  const result = await f.deliver({ STUB_PRS: openDraft });
  assert.equal(result.status, 0, result.stderr);
  const calls = f.calls();
  assert.equal(allComments(calls).length, 2);
  for (const { body } of allComments(calls)) {
    assert.ok(body.includes(`requests changes starts another round.\n\n${summaryLink(f.tip)}\n`), body);
    assert.ok(!body.includes('**Outcome:**'), body);
  }
});

test('a task run\'s comments quote its own section when the file also holds a round\'s', async (t) => {
  const f = await deliverFixture(t, { ledger: TASK_LEDGER, summary: `${SUMMARY}${ROUND_1_SECTION}` });
  const result = await f.deliver({ STUB_PRS: openDraft });
  assert.equal(result.status, 0, result.stderr);
  const calls = f.calls();
  assert.equal(allComments(calls).length, 2);
  for (const { body } of allComments(calls)) {
    assert.ok(body.includes(`\n\n${OUTCOME}\n${summaryLink(f.tip)}\n`), body);
    assert.ok(!body.includes(ROUND_1_OUTCOME), body);
  }
});

/** @param {string} body */
function assertNoHeadingOrOwedItem(body) {
  assert.doesNotMatch(body, /^#{1,6} /m);
  assert.ok(!body.includes(DOCS_OWED), body);
}

test('a docs run\'s comments carry its own section\'s outcome line and the link, and nothing else of the file', async (t) => {
  const f = await deliverFixture(t, {
    engine: 'docs',
    ledger: null,
    summary: `${SUMMARY}${DOCS_SECTION}${ROUND_1_SECTION}`,
  });
  const result = await f.deliver({ STUB_PRS: openDraft });
  assert.equal(result.status, 0, result.stderr);
  assert.ok(!result.stdout.includes('has no run summary'), result.stdout);
  const calls = f.calls();
  assert.equal(allComments(calls).length, 2);
  for (const { body } of [commentsOn(calls, 12)[0], commentsOn(calls, 7)[0]]) {
    assert.ok(body.includes(`\n\n${DOCS_OUTCOME}\n${summaryLink(f.tip)}\n`), body);
    assert.equal(body.split('**Outcome:**').length, 2, body);
    assertNoHeadingOrOwedItem(body);
    assert.ok(body.endsWith(MARKER), body);
  }
});

test('with no pull request opened, a docs run\'s issue-only comment carries its outcome line and the link', async (t) => {
  const f = await deliverFixture(t, { engine: 'docs', ledger: null, summary: DOCS_ONLY_SUMMARY });
  const result = await f.deliver({ STUB_FAIL_ON: 'pr create', STUB_FAIL_TIMES: '5', STUB_FAIL_MESSAGE: 'boom' });
  assert.equal(result.status, 0, result.stderr);
  const calls = f.calls();
  assert.equal(allComments(calls).length, 1);
  const [posted] = commentsOn(calls, 7);
  assert.match(posted.body, /boom/);
  assert.ok(posted.body.includes(`\n\n${DOCS_OUTCOME}\n${summaryLink(f.tip)}\n`), posted.body);
  assertNoHeadingOrOwedItem(posted.body);
  assert.ok(posted.body.endsWith(MARKER), posted.body);
});

test('a docs run\'s section with no outcome line gives the comments the link alone', async (t) => {
  const f = await deliverFixture(t, {
    engine: 'docs',
    ledger: null,
    summary: `${SUMMARY}\n## Docs catalog run\n\n${DOCS_REST}${ROUND_1_SECTION}`,
  });
  const result = await f.deliver({ STUB_PRS: openDraft });
  assert.equal(result.status, 0, result.stderr);
  const calls = f.calls();
  assert.equal(allComments(calls).length, 2);
  for (const { body } of allComments(calls)) {
    assert.ok(body.includes(`requests changes starts another round.\n\n${summaryLink(f.tip)}\n`), body);
    assert.ok(!body.includes('**Outcome:**'), body);
    assertNoHeadingOrOwedItem(body);
  }
});

for (const [label, summary] of [
  ['the file holds no docs section', `${SUMMARY}${ROUND_1_SECTION}`],
  ['its heading is only the start of a longer line', `${SUMMARY}\n## Docs catalog run 2\n\n${DOCS_OUTCOME}\n`],
  ['no summary is on origin', null],
]) {
  test(`a docs run's comments carry no summary and nothing is printed when ${label}`, async (t) => {
    const f = await deliverFixture(t, { engine: 'docs', ledger: null, summary });
    const result = await f.deliver({ STUB_PRS: openDraft });
    assert.equal(result.status, 0, result.stderr);
    assert.doesNotMatch(`${result.stdout}\n${result.stderr}`, /run summary/);
    const calls = f.calls();
    assert.equal(allComments(calls).length, 2);
    for (const { body } of allComments(calls)) {
      assert.ok(body.endsWith(`requests changes starts another round.\n\n${MARKER}`), body);
    }
  });
}

for (const [label, summary] of [
  ['only a docs run\'s section', DOCS_ONLY_SUMMARY],
  ['only a docs run\'s section, with CRLF line ends', DOCS_ONLY_SUMMARY.replaceAll('\n', '\r\n')],
]) {
  test(`a task run posts no link and prints the no-summary line when the file holds ${label}`, async (t) => {
    const f = await deliverFixture(t, { ledger: TASK_LEDGER, summary });
    const result = await f.deliver({ STUB_PRS: openDraft });
    assert.equal(result.status, 0, result.stderr);
    assert.ok(result.stdout.split('\n').includes(NO_SUMMARY_LINE), result.stdout);
    assert.deepEqual(warningsOf(result), []);
    const calls = f.calls();
    assert.equal(allComments(calls).length, 2);
    for (const { body } of allComments(calls)) {
      assert.doesNotMatch(body, /Run summary:|\*\*Outcome:\*\*/);
      assertNoHeadingOrOwedItem(body);
    }
  });
}

for (const [label, engine, ledger, outcome] of [
  ['a task run', 'task', TASK_LEDGER, OUTCOME],
  ['a round', 'user_review', ROUND_2_LEDGER, ROUND_2_OUTCOME],
]) {
  test(`${label}'s comments quote its own section when the file also holds a docs run's`, async (t) => {
    const summary = `${DOCS_ONLY_SUMMARY}\n## Task run\n\n${OUTCOME}\n${ROUND_2_SECTION}`;
    const f = await deliverFixture(t, { engine, ledger, summary });
    const result = await f.deliver({ STUB_PRS: openDraft });
    assert.equal(result.status, 0, result.stderr);
    const calls = f.calls();
    assert.equal(allComments(calls).length, 2);
    for (const { body } of allComments(calls)) {
      assert.ok(body.includes(`\n\n${outcome}\n${summaryLink(f.tip)}\n`), body);
      assert.equal(body.split('**Outcome:**').length, 2, body);
      assertNoHeadingOrOwedItem(body);
    }
  });
}
