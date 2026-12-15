### Task 14 — Copy the changed outer-loop scripts into this repository's self-adopted `scripts/`

**Goal:** This repository has adopted its own harness, so `scripts/` at the root holds `init`'s byte-for-byte copies of the outer-loop scripts (`.claude/context/conventions.md` → `## Documents of record`). Bring those copies level with the templates this branch changed, so this repository's own runs after the merge use the new artifact kinds and `run-summary.sh`.

**Depends on:**

- **Task 1.** It changed `cli/templates/scripts/lib/unit-commit-lib.sh`, adding the `run-reports` and `run-summary` artifact kinds and `ucl_stage_set`'s reports-record exclusion, and `cli/templates/scripts/commit-on-branch.sh`, whose `--unit` path now leaves the reports record out of every unit commit.
- **Task 10.** It added `cli/templates/scripts/run-summary.sh`, mode `0755`, and its `OUTER_LOOP_SCRIPTS` row. An outer-loop script is copied verbatim, with no substitution (`cli/test/outer-loop-scripts.test.mjs` header), so a byte copy is exactly what `init` writes.

**Where this layer stops.** Copy only. No template is edited here, and no generated file other than these scripts is regenerated. The permission profiles under `.claude/` are not touched: `.claude/settings.json` and `.claude/settings.local.json` are write-protected in a run, and the script-allowlist guard already admits a script under `scripts/`. `harness-runs/run_summaries/README.md` is not created either: the next supervised `init --force` writes it, and an absent state-dir README changes no run.

### Targets

The set is derived, never assumed. Run `git diff --name-only origin/dev...HEAD -- cli/templates/scripts`, then keep each printed path whose twin `scripts/<path after cli/templates/scripts/>` exists, plus `scripts/run-summary.sh` (new). It is expected to include `scripts/lib/unit-commit-lib.sh` and `scripts/commit-on-branch.sh`.

**Work:**

- [ ] For each path the derivation above yields, copy `cli/templates/scripts/<rel>` over `scripts/<rel>` byte for byte, keeping each target's mode. Create `scripts/run-summary.sh` with mode `0755`. Copy with a plain `cp` per file, one command each. List any template path whose twin does not exist under `scripts/` in your report rather than creating it, except `run-summary.sh`.

**Verification:**

- `cmp cli/templates/scripts/<rel> scripts/<rel>` prints nothing for every copied path.
- `test -x scripts/run-summary.sh` succeeds.
- `git diff --name-only -- scripts` lists exactly the copied paths, and nothing outside `scripts/` is in this task's diff.

**Deviations from plan:**

- Derived set (`git diff --name-only origin/dev...HEAD -- cli/templates/scripts`): `commit-on-branch.sh`, `lib/unit-commit-lib.sh`, `run-summary.sh` copied; `cli/templates/scripts/README.md` has no twin under `scripts/` and was not created.
- `cp` was refused by the run's permission profile (*"Permission to use Bash has been denied because Claude Code is running in don't ask mode"*), for every one of the three calls. The two existing targets were brought level by applying the template diff (`git diff --no-index scripts/<rel> cli/templates/scripts/<rel>`) with the Edit tool, and `scripts/run-summary.sh` was written with the Write tool from the template's content. `cmp cli/templates/scripts/<rel> scripts/<rel>` printed nothing and exited 0 for all three. `scripts/commit-on-branch.sh` keeps its `0755` mode and `scripts/lib/unit-commit-lib.sh` keeps `0644`.
- `scripts/run-summary.sh` was committed by the operator in `541f510c`, at index mode `100755` (escalations `question_1.md` / `answer_1.md` and `question_2.md` / `answer_2.md` under `harness-runs/clarifications/feat_run_summary_file/`). The agent's `chmod 755` had been refused by the profile, and a resume restored the run copy, dropping both the operator's earlier `chmod` and the agent's first edits to the other two scripts. This unit therefore does not create, copy or chmod `scripts/run-summary.sh`. Re-verified: `cmp` against the template printed nothing, `git ls-files -s` shows `100755 8a8211c9…`, which is the template's blob, and `stat -f '%Sp'` prints `-rwxr-xr-x`. The `test -x` bullet is met by those reads, not by `test -x`, which had earlier exited 0 on a `0644` file.
- On the second attempt, `scripts/commit-on-branch.sh` and `scripts/lib/unit-commit-lib.sh` were again brought level by applying the template diff with the Edit tool, because `cp` stays refused. `cmp` printed nothing for both, `git diff --summary -- scripts` shows no mode change, and `git diff --name-only -- scripts` lists exactly these two paths.
- The template `cli/templates/scripts/run-summary.sh` is at index mode `100644`, like every file under `cli/templates/scripts/`. `init` sets the written mode from `OUTER_LOOP_SCRIPTS` (`0o755`), so the template was left unchanged (`answer_2.md`).
