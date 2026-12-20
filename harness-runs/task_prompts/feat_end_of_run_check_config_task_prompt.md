## Goal

Add a configuration setting in which a repository lists its end-of-run checks, each with the fix to apply when the check fails, and use it in this repository for the machine-paths check, with a new script that fixes what that check finds.

In this repository, Run gates' gate 6a (`scripts/check-machine-paths.sh`) only reports. On *chore_conventions_analyze_pass* it found ten home-directory paths that earlier runs had committed to run artifacts and research documents, and that nobody had fixed by hand.

## Decided

- The branch `feat_end_of_run_checks`, after this one, adds the step that runs the checks at the end of a run. Until it lands, nothing reads the setting during a run.
- The harness ships with no check configured. This repository configures the machine-paths check.
- A check runs over the whole tree, not only the files the branch changed.
- A fix is deterministic and dispatches no agent. The machine-paths fix rewrites a path under the checkout root to a repo-relative path, and any other path under the home directory to `~/…`.
- 2026-12-19: the step will run outside the sandbox, and will take the checks, their fixes and the scripts they run from the main checkout only. So every script a configured check or fix runs is protected from an unattended run's edits, as the harness's own scripts are.
- 2026-12-19: the machine-paths check and its fix skip `.claude/settings.autonomous.json`, which needs its absolute paths.
- 2026-12-20: the machine-paths check and its fix leave every file git ignores alone. Such a file is never committed, and some hold live machine state, such as the run registry.

## Not this branch's work

- Running the checks or their fixes during a run.
- Making gate 6a fail a Run gates round. It stays report-only.
- Paths outside the home directory, such as `/tmp` or another user's home.

## Done when

- A repository can list any number of checks, each with its fix.
- A repository with no check configured is valid, and its generated files are the same as today.
- A malformed entry is refused with a message that names it.
- With a check configured, the generated unattended profile refuses edits to the main checkout's copy of every script that check and its fix run.
- This repository's configuration lists the machine-paths check with its fix.
- The configured machine-paths check fails on a tree where a file git tracks, or a new file git does not ignore, holds a home-directory path, and passes on a tree with none.
- After the fix, a path under the checkout root is repo-relative, any other path under the home directory starts with `~/`, the rest of each file is unchanged, and the check passes.
- The fix changes no file when the check passes.
- `.claude/settings.autonomous.json` and files git ignores are neither reported nor rewritten by the configured check and its fix.
- The setting's documentation says what a check and a fix must do, and that no run applies them yet.
