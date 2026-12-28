### 2. Point the revert rule in `docs/cli.md` at the module that now states it

**Grade:** Should Fix
**Layer:** general

**Site:** `docs/cli.md`, the paragraph opening *"**A remote job passes the base profile, checked, and its checkout's `.git` stays write-denied.**"*, at the text:

> a revert is made with the file tool, because `git restore` and `git checkout` sit in the profile's `ask` list, which under `dontAsk` is a refusal (`plugin/instructions/dispatch_discipline_instructions.md`, `plugin/instructions/improvement_observations_instructions.md`)

**Problem.** `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule` requires a shared module to be pointed at where the rule lives, and `## Citation` requires a citation to name the file the content is taken from.

This branch deleted `## Commit mechanics` from `plugin/instructions/improvement_observations_instructions.md`, and with it the rule that a tracked file is put back with the file tool and never with `git restore` or `git checkout`. The file no longer mentions either command or any commit. The rule moved to `plugin/instructions/clarification_digest_instructions.md` → `## Commit mechanics` → **Wrapper exit status (surface the error).** `docs/cli.md` was edited on this branch, but this citation still names the old owner, so a reader who follows it finds nothing there. The other citation, `plugin/instructions/dispatch_discipline_instructions.md`, still holds.

It is not a Must Fix: the sentence describes behaviour that is still true, and it gives no step that now fails.

**Fix.** In that parenthesis, replace `plugin/instructions/improvement_observations_instructions.md` with `plugin/instructions/clarification_digest_instructions.md`. Leave `plugin/instructions/dispatch_discipline_instructions.md` and the rest of the paragraph as they are.
