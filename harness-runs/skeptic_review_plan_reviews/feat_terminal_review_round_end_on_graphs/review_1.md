# Review plan meta-review — iteration 1

## Must Fix
1. **The verification command of finding 3 runs `put-back` as a program and can never print nothing** — refers to review finding #3, `finding_3.md`.
   The `**Verification:**` line gives ``git grep -n "`put-back`" -- devscene-flow-host`` and says it prints nothing. Inside double quotes the shell takes the backticks as a command substitution. It tries to run `put-back`, which does not exist, and `git grep` then gets an empty pattern, which matches every line.
   A probe ran the command in `bash` and in `zsh` over the branch as it stands (`bash scripts/scratch-run.sh harness-runs/scratch/<probe>.py`). Both printed `put-back: command not found` and 243090 lines, with exit 0. The same pattern in single quotes printed exactly one line, the docstring line the finding names. That the wrong output stays after the fix follows from the empty pattern and was not run.
   The docstring fix itself is right and stays as it is.
   **Class:** Wrong action from operative text
   **Failure:** If the implementer runs the `**Verification:**` command of `finding_3.md` as written after making the fix, then it prints every line of `devscene-flow-host` instead of nothing, so the correct fix fails its own check.
   **Fix:** in `finding_3.md`, put the pattern in single quotes: ``git grep -n '`put-back`' -- devscene-flow-host`` prints nothing. The index needs no change.

## Should Fix
1. **The index gives no clean-pass rationale for two touched layers** — refers to "Structure", the Context of the index.
   The diff touches `cli` (the shipped scripts, the state-directory texts, `outerLoopScripts.ts`, the settings profile and four suites) and `devscene-run-report` (the removed `render/put_back.py`, the command and its suites). The Context lists both among what was read, but names no check drawn from `.claude/context/cli.md` or `.claude/context/devscene-run-report.md` and no result for them. No missed defect was found there, so this is not a Must Fix.
   **Fix:** in the index's Context, add one sentence per layer that names what was checked and that it was clean. Name only checks that were really made.
