# Task plan review — round 0

verdict: FAIL
review_mode: full

I re-ran the three Scope register commands verbatim, and every file they print has a row. The index and the task files correspond 1:1 (seven each). The layer tags, points and `**Work:**` counts are within budget, and `## Context` is 397 words. Task 1 and Task 4 (`general`) ship before `cli` tasks that depend on them, and the Context states that exception.

## Must Fix
1. **The covered-file rule follows a symbolic link in a parent directory, so the fix can rewrite a file outside the checkout** — `task_4_plan.md`
   The contract tests only the final path component. `git ls-files --cached` lists index entries whatever the working tree holds, and `lstat` resolves every component but the last. Where a tracked directory `d/` has been replaced on disk by a link to a directory outside the checkout, `d/f` is still listed, and `lstat` of `d/f` reports the outside file as a regular file. The fix then writes its temporary file there and renames it over that file. Task 4 says the main checkout's copy will run against another checkout, and the task prompt says that step runs outside the sandbox, so a run could use such a link to change files its sandbox protects. It also contradicts the index's *"Symbolic links are neither followed nor rewritten."* This is read from the contract and from git's and `lstat`'s behaviour; a throwaway reproduction was refused by this session's permissions. Task 5's cases cover only a link that is itself the listed path.
   **Raised against:** "A path that is missing, or is not a regular file by `lstat`, is skipped. That leaves out symbolic links, submodules and device nodes."
   **Must hold:** The check and the fix read and write only files inside the checkout they act on. A listed path with a symbolic link in any component below the checkout root is skipped.
   **Class:** Wrong behaviour
   **Failure:** If the fix script runs on a checkout where a tracked directory has been replaced by a symbolic link to an outside directory holding a same-named file that names `$HOME`, then it rewrites that file outside the checkout.
   **Fix:** In `task_4_plan.md` → **Files covered**, skip a path when any of its parent directories below the checkout root is a symbolic link, as well as when the path itself is not a regular file. In `task_5_plan.md`, restate that rule in the contract list and add a case to each suite: a tracked `d/f` whose `d` is replaced by a link to a directory outside the repository holding an `f` with a hit. The check prints nothing for it, and the fix leaves the outside file's bytes unchanged.

2. **A Verification bullet asks the unit to run a gate script** — `task_4_plan.md`
   `scripts/run-gates.sh` runs `scripts/check-machine-paths.sh` as gate 6a (its `6a)` arm), and `commands.test` reaches `run-gates.sh`. `/Users/daniel/Work/devscene/plugin/instructions/unit_loop_core.md` → `## The test-run rule` points 1 and 4 bar a `**Verification:**` bullet from naming a gate script. Editing the script does not exempt it: the exception is for a test file the task creates or edits. Task 5 already plans cases for both behaviours, an ignored file and `.claude/settings.autonomous.json`.
   **Raised against:** "In this checkout, `bash scripts/check-machine-paths.sh` prints no line for `.claude/settings.autonomous.json` or for a path `git check-ignore` reports."
   **Must hold:** No `**Verification:**` or `**Work:**` bullet in the file asks for a run of a gate script, the configured test command, or a test file the task neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 4's first `**Verification:**` bullet, then it runs gate 6a's script inside a unit, a run `## The test-run rule` forbids.
   **Fix:** In `task_4_plan.md`, replace the bullet with one checked by reading: the module takes its file list only from the stated `git ls-files` command and drops `.claude/settings.autonomous.json` at the checkout root. Say that Task 5's suite proves the behaviour.

## Should Fix
- **`task_4_plan.md` → The rewrite, rule 3.** A bare checkout root that ends a sentence, `<root>.`, is a hit by the stated boundary rule. Rule 3 turns the root into `.`, so the text becomes `..`, which names the parent directory. State the result wanted there, and add the form to Task 5's byte-for-byte case.

## Nice to Have
- **`task_2_plan.md` → Verification.** "Character-for-character" cannot hold for a regular expression literal, which must write `/` as `\/`, as `STATE_DIR_DOT_PATTERN` does. Say that the patterns are the same apart from that escape.
