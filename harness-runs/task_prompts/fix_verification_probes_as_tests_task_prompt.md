A plan can tell a task to prove a check by writing throwaway files ("probes") into the source tree, running the check, and deleting them before the commit. An unattended run cannot do the last step: the permission profile refuses `rm` and `git clean`. This issue moves that kind of verification to a **committed test that calls the probe**. The test then runs in the gates on every later run, and nothing needs deleting.

## Why

Seen in devscenestudio, branch `main_feat_hardened_window_and_app_protocol` (remote run, task engine). Task 1 landed ESLint import and syntax bans. Its Verification wrote seven probe files under `src/` that break each ban on purpose, ran lint, and was meant to delete them. The architecture review did not question the pattern. It only asked for the probes to be listed under the task's targets as temporary, so the plan review effectively endorsed write-then-delete. What happened:

- `rm` was refused, by relative path, by absolute path and with several paths at once. While the probes existed the whole-tree type check failed, because it also lints and the probes violate the bans by design. One probe also failed `tsc`, because it imported a module a later task adds. So the run parked.
- **Answer 1** was "a person deletes them, then resume". On a remote run the runner is discarded at park, so the resumed job started clean, redid Task 1, wrote the probes again, was refused again and parked again. That answer loops remotely. Locally it would have worked, because the run copy persists.
- **Answer 2** was "overwrite each probe with `export {};` after recording its result, never stage it, commit explicit paths only". It worked only because the runner is discarded at the end. Locally the neutralised files and their folders (`src/main/ipc/`, which belongs to a later branch) would stay in the run copy, and a later user-review cycle reuses that copy. It also cost a "do not stage these" note in 26 dispatch prompts, and the code review had to call out the untracked files.

Neither answer is a harness solution: each works in one execution mode only, and "never stage the probes" is discipline, not a guarantee. Throwaway probes also discard their evidence. The bans were proven once, and nothing proves them on the next branch.

## Decided

- **A probe that proves a check becomes a committed test that exercises it**, run by the existing test gate (owner decision, 2026-12-10). For lint bans, for example: a unit test that lints code snippets at policed paths and asserts the expected rule fires, and that the allowed cases pass. The violating code lives inside the test as data, so nothing in the tree breaks a gate, and the test is the probe's caller, which the reviewers' caller check already looks for.
- **No sanctioned delete is added for this.** That rules out a cleanup wrapper script and an `rm` allowance in the unattended profile. Neutralising probes in place, the remote workaround above, is not a pattern either.
- **Probes are not committed as raw files.** They fail lint and `tsc` by design, so keeping them means excluding them from those checks, and then they prove nothing. They would also be dead code with no caller, and sometimes they create folders that later branches own.

## Leads

_Starting points, not requirements. The planning session decides what holds._

- **Where it bites:**
  - the plan writer, which wrote "write probe, run check, delete probe" into a task's Verification;
  - the plan and architecture reviews, which accepted it once the probes were listed as temporary targets;
  - the implementer, which had no way to finish the step.

  Possibly the plan-writer instructions say that a verification step must leave nothing to delete, and that a check worth probing is worth a committed test. The reviews could then flag write-then-delete verification as a finding, rather than asking for the temp files to be listed.
- **Conventions, plus a mechanical check.** The owner's view is that this may need no new harness mechanism beyond a convention ("add a test that calls the probe") and a check that enforces it. Possibly the conventions skeleton's `## Testing bar` gets a generic line about it, so `/devscene:analyze` carries it into each project's conventions. Two checks could back the convention:
  - **A gate check that no probe is left.** A test or gate script fails if a probe file is present in the working tree, committed or not, for example by a naming convention for probes. Because the gates run on the run copy's working tree, this also catches a probe left untracked on disk, the exact case on this branch, which no diff-based review sees.
  - **A row in the branch reviewer's Pass 0 grep sweep** (`review-sweep.sh` over `.claude/review-sweep.md`) whose escape class is "a throwaway probe added to the source tree". It sees only added lines, so it covers a probe that got committed, not one left untracked. Possibly the sweep skeleton `/devscene:analyze` writes offers it as a default row.
- **Lint bans with type-aware rules.** If a project's ESLint uses `projectService`, linting a snippet under a path that has no file on disk may be refused ("not found by the project service"). Options to check: the ESLint Node API with a `filePath` under a pattern `allowDefaultProject` covers, or fixture files kept under a lint-ignored folder that the test lints at a virtual policed path. This is the open technical question, and only a real run settles it.
- **Remote and local parks behave differently.** Any answer that relies on uncommitted state is lost on a remote resume. If a planned step can fail on a refused permission, the park text could say whether its options survive a remote resume. The second park on this branch worked that out by itself.
- **Related refusals on the same run**, not this issue's work: `npx prettier --write` and a single-file `npx eslint` were refused, so implementers formatted by hand. They are recorded in that branch's `devscene/improvement_observations/` file.

## Out of scope

- Changing the unattended permission profile.
- The `prettier --write` and single-file `eslint` refusals above.
- Adding the lint-ban test to devscenestudio itself. That is the project's own follow-up.

## Done when

- The plan writer's instructions steer a task's Verification away from files it would have to delete, and towards a committed test that exercises the check.
- The plan reviews flag a write-then-delete verification step, instead of only asking for the temp files to be listed as targets.
- If the conventions skeleton changes, its `## Testing bar` carries the "probe becomes a test" line.
- Whichever check the plan settles on (gate check, sweep row, or both) catches a leftover probe, and a test proves it.

