## Run gates round 2 was stopped mid-run because a second session ran gates on the same machine at the same time
- **category:** silent-failure
- **evidence:** The run form `bash scripts/run-test-suite.sh task_round_2` was issued. The operator then instructed: "Kill the gates process. A headless session started them too and they overlap." The orchestrator terminated that run's process group with `kill -TERM -19086`. A gate run in another checkout (worktree of feat_setup_ledger, `task_round_1`) was running concurrently and was left running. The round-2 partial artifacts were left in place: `harness-runs/test_run_logs/fix_workflow_edit_fails_unattended_runs/task_round_2.log` and `task_round_2.gates.tsv`, which ended at gate 4.
- **cost this run:** Round 2's first run was lost before gate 4 finished, and its verdict was never read. The round was re-run (next entry). The re-run's verdict, `pass`, was read.
- **hypothesis:** Two full gate suites running at once on one machine contend for resources. Nothing in this run detected that the other suite was running.

## Run gates round 2 was re-launched under the same label after the stop
- **category:** silent-failure
- **evidence:** After the operator said the other session's gates had finished, `bash scripts/run-test-suite.sh task_round_2` was issued a second time in this session. The launcher returned `in-session` (exit 4) and the run form returned `pending`. `--wait task_round_2` later printed `pass`. Gate 4 took 2104 s in this run and 1700 s in round 1 (`task_round_2.gates.tsv`, `task_round_1.gates.tsv`).
- **cost this run:** About 35 minutes of gate 4 re-run from scratch. Round 2 still counts as round 2 of 5, on the operator's instruction.

## The plan took 3 review rounds in each of its two review roots
- **category:** optimization
- **evidence:** The plan unit has 6 review artifacts: `harness-runs/task_plan_reviews/fix_workflow_edit_fails_unattended_runs/review_{0,1,2}.md` and `harness-runs/architecture_reviews/fix_workflow_edit_fails_unattended_runs/review_{0,1,2}.md`. Each round was compared with the previous round in the same root, using finding titles only.

  | Root | Round 0 | Round 1 | Round 2 |
  |---|---|---|---|
  | task-plan-reviewer | 10 findings | 4 re-raised, 3 net-new, 1 undetermined (its title is truncated) | 2 re-raised, 1 net-new |
  | architecture-reviewer | 4 findings | 3 re-raised, 1 net-new | 0 re-raised, 2 net-new |
- **cost this run:** Two extra writer and reviewer rounds before P1 converged.

## A test fix plan was committed under a code-review subject
- **category:** silent-failure
- **evidence:** The call was `commit-on-branch.sh --unit review_plan_file --plan harness-runs/test_fix_plans/fix_workflow_edit_fails_unattended_runs_task_round_1.md` (main checkout's wrapper). It produced commit 3e18d232, subject `chore: add code review for fix_workflow_edit_fails_unattended_runs`. The commit staged only `harness-runs/test_fix_plans/fix_workflow_edit_fails_unattended_runs_task_round_1.md` and `.../finding_1.md`.
- **cost this run:** The history now holds two "add code review" commits (4d961a50, 3e18d232), and one of them is actually a test fix plan.
- **hypothesis:** The wrapper may build the subject for the `review_plan_file` unit without checking which artifact family the `--plan` path belongs to.

## The remote rejected one push with `fatal error in commit_refs_rules`
- **category:** tooling-gap
- **evidence:** During the G.3 commit (31664c18), the push printed `! [remote rejected] fix_workflow_edit_fails_unattended_runs -> fix_workflow_edit_fails_unattended_runs` with `commit_refs_rules`, followed by `push-branch.sh: push failed for fix_workflow_edit_fails_unattended_runs`. A retry pushed the commit.
- **cost this run:** One retried push. No commit was lost.

## An implementer reported that no tree guard applied to a file a tree guard covers
- **category:** agent-contract
- **evidence:** The `layer-implementer` for code-review finding 1 (commit 5bf0efa8) edited `plugin/agents/conventions-reviewer.md`. Its return stated `No tree guard was selected.` However, `devscene.config.json` has a `treeGuards` entry with `"covers": "plugin/agents/conventions-reviewer.md"`.
- **cost this run:** The guard did not run for that unit. Run gates round 2 later passed over the whole tree.
