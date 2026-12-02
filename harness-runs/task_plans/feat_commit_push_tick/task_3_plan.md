### Task 3 — Ship `restore-run-copy.sh`, restoring a run copy outside its state dir

**Goal:** Give the planning driver a trusted way to put a run copy back to its last commit on resume. Tracked paths outside `<stateDir>/` return to the branch tip, and untracked, non-ignored files outside `<stateDir>/` are removed (decided 2026-12-01: "in a run copy only, never the main checkout"). The unsandboxed flow host must never run `git` itself against a working copy a sandboxed session can rewrite.

**Where this task stops.** This task ships the template, its shipped-table row and its suite. The flow-host callable that runs it and reads its line is **Task 10's**, the self-adopted `scripts/restore-run-copy.sh` is **Task 14's** copy, and the `docs/watcher.md` rows are **Task 15's**. Leaving `<stateDir>/` untouched is settled in the story index's `## Context` (planning's drafts are what `round_resume` re-derives from), and this script states it in its own header.

### Targets

- `cli/templates/scripts/restore-run-copy.sh` (new).
- `cli/src/generators/outerLoopScripts.ts`: its `OUTER_LOOP_SCRIPTS` row, and the `agentInvocable` doc comment's calling-convention list.
- `cli/test/restore-run-copy.test.mjs` (new).
- `cli/test/outer-loop-scripts.test.mjs`, **only if** it enumerates the shipped script set by name. If it iterates `OUTER_LOOP_SCRIPTS`, it is not edited.
- `cli/test/init.test.mjs`: its hand-written `OUTER_LOOP_SCRIPT_FILES` list only. That list excludes the outer-loop scripts from `writtenWrappers` and from the `assertWrapperPairing` callers. It is spelled out rather than imported from the shipped table, so a new `OUTER_LOOP_SCRIPTS` row that is missing from it is counted as an unpaired commands wrapper. Every other `cli/test/` suite that names scripts either reads `OUTER_LOOP_SCRIPTS` (`init-upgrade.test.mjs`, `profile.test.mjs`) or keeps a list that does not assert against what `init` writes (`script-root-callers.test.mjs`), so none of them is a target.

**Work:**

- [ ] `restore-run-copy.sh`: `#!/usr/bin/env bash`, `set -uo pipefail`. It sources `lib/harness-run-lib.sh` from `${BASH_SOURCE[0]}` and calls `hr_git_env_drop`.
  - Usage: `restore-run-copy.sh <run-copy-dir>`.
  - It places its own main checkout with `hr_wrapper_main_of`, loads that checkout's configuration, and reads `stateDir` with `hr_state_dir <main>`.
  - It judges the target with `hr_wrapper_target_check_var`. A target that is not a **clone** of that main checkout (the main checkout itself, a linked worktree, or a job's checkout, where main and copy are one directory) prints exactly `restored: not a run copy` and exits 0, touching nothing.
  - A clone goes through `hr_run_copy_check_var` and its sync-in before anything is written.
- [ ] `restore-run-copy.sh`, the restore itself, with every git call going through the library's run-copy helpers (`hr_run_copy_git`), as `hr_run_reset_var` does:
  - Every tracked path outside `<stateDir>/` that differs from the branch tip (modified, deleted or staged) is restored to the tip, in both the index and the working tree.
  - Every untracked, non-ignored file outside `<stateDir>/` is removed one file at a time, never by a recursive removal.
  - An untracked embedded repository (a `path/` entry) is left in place with one `restore-run-copy.sh: left the embedded repository '<path>'` line.
  - A path whose attributes select a filter driver is refused, as `commit-on-branch.sh` refuses one.
  - Nothing under `<stateDir>/` is read or written.
- [ ] `restore-run-copy.sh`, output and header:
  - Stdout is exactly one result line: `restored: none`, `restored: <t> tracked, <u> untracked` or `restored: not a run copy`.
  - Exit 0 for each of those. Exit 1 with one `restore-run-copy.sh: refusing to restore: <cause>` line for a failed trust check. Exit 3 with one `restore-run-copy.sh: restore failed: <cause>` line when a git call fails after the checks passed.
  - The header opens `# restore-run-copy.sh — …` and states each of those outcomes and why `<stateDir>/` is left alone.
  - It argues why no deny-list entry is needed. Only the main checkout's copy aimed at a run copy acts. A session's own copy places its own checkout as the main one, so it meets the not-a-run-copy line. From a run copy, the guard does not vouch for the main checkout's copy, and `agentInvocable: false` gives it no profile entry.
  - It carries a REPRO block driving each outcome on a throwaway clone.
- [ ] `outerLoopScripts.ts`: add `{ file: 'restore-run-copy.sh', mode: 0o755, agentInvocable: false }` beside the worktree scripts. Add the script to the doc comment's list of rows for which `false` "is a calling convention rather than a gate", with the reason from the header.
  - In the same change, add `'restore-run-copy.sh'` to `cli/test/init.test.mjs` → `OUTER_LOOP_SCRIPT_FILES`, beside `'create-worktree.sh'` and `'setup-worktree.sh'`, and change nothing else in that suite. Without that entry, `'a command init could not detect gets no wrapper, and therefore no allow entry'` gets `['restore-run-copy.sh']` from `writtenWrappers`, where it expects `[]`. Every `assertWrapperPairing` caller would also demand a `Bash(bash <scriptsDir>/restore-run-copy.sh:*)` allow entry, which an `agentInvocable: false` row never emits.
- [ ] `restore-run-copy.test.mjs`: its header states the rule. Against a throwaway main checkout and a clone of it under `os.tmpdir()`:
  - a modified tracked file, a deleted tracked file and an untracked file outside the state dir come back to the tip and are removed (`restored: 2 tracked, 1 untracked`), while a modified tracked file and an untracked file under the state dir are byte-identical afterwards;
  - a clean clone prints `restored: none`;
  - the main checkout as the target prints `restored: not a run copy` and changes nothing;
  - a linked worktree as the target is the same;
  - a copy of the script inside the clone, aimed at the clone, is the same;
  - `init` writes the script with mode `0755`, and a second `init` changes nothing (the idempotence assertion `.claude/context/conventions.md` → `## What accompanies a new unit of each kind` requires of a copied artifact).

**Verification:**

- `npm test --workspace cli -- test/restore-run-copy.test.mjs` passes.
- `npm test --workspace cli -- test/init.test.mjs` passes. This task edits that file (its `OUTER_LOOP_SCRIPT_FILES` entry).
- When `outer-loop-scripts.test.mjs` was edited, `npm test --workspace cli -- test/outer-loop-scripts.test.mjs` passes too.
- Grep the script for `rm -r`, `rm -rf` and a bare `git ` outside the library helpers, and find none: the second `Top risks:` entry in the story index is a trust hole in this unsandboxed restore.
- `grep -n 'restore-run-copy.sh' cli/src` finds it only in `OUTER_LOOP_SCRIPTS` and the doc comment (`.claude/context/cli.md` → **One string, one producer.**).

**Deviations from plan:**

- `cli/test/init.test.mjs`: the plan said to change nothing in that suite except `OUTER_LOOP_SCRIPT_FILES`. One more edit was needed. With the new row in place, `init --reset-config rebuilds the config from detection and the flags, after a .bak` failed (1 of 332). Its assertion `!/restor/i` reads all of `init`'s stdout, and that stdout now lists the file row `= kept devscene-scripts/restore-run-copy.sh`. The case now strips `restore-run-copy.sh` from stdout, along with the disclaimer it already strips, before checking for a restore claim. A file name is not a claim. After the edit the suite passes 332/332.
- The filter-driver refusal covers the **tracked** paths to restore. Their attributes are read from the working tree, the copy's index and the tip. Untracked files are removed and never written, so no filter applies to them. The comparison that finds the paths may still run a clean filter set in the main checkout's configuration, just as `hr_run_worktree_diff_var` does. The script header states both points.
- The template file's own mode could not be set to `0755`: `chmod` was refused in this session. `init` writes the file with the table's mode (`0o755`), and test case (h) checks that mode.
- The `cli/src` grep finds the file name only in the `OUTER_LOOP_SCRIPTS` row. The doc comment describes the script as "the run-copy restore" and does not spell the `.sh` name.
