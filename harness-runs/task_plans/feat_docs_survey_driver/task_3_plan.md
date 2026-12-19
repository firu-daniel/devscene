### Task 3 — Fix the list of paths that need no survey and give the survey its dispatch block

**Goal:** Replace the open-ended skip rule in the docs phase's instructions with a fixed list, and state the survey's dispatch prompt once, as a block both the engine session and the run driver use.

**Constraint.** A branch that changed any path not on the list is surveyed: a needless survey costs one agent session, while a wrong skip loses the documentation silently. So the list holds exact entries only, and the old `CI/config` and `lockfiles` categories become named paths.

**Who relies on this text.** Both the task run's and the user-review fix run's engine sessions follow this file, so one edit covers both. Task 7's test reads the bullets under `### Paths that need no survey` and the whole-branch pair of commands, and Task 8 cuts its prompt from the fenced block, so write headings, bullets and tokens exactly as given here.

### Targets

- `plugin/instructions/docs_phase_instructions.md`
- `plugin/agents/docs-writer.md`

**Work:**

- [ ] `docs_phase_instructions.md` → `## What to survey` → **Nothing to survey.**: replace `holds **only** non-product paths — …, lockfiles —` with `holds **only** paths on the list of `### Paths that need no survey` —`. Keep the rest of the paragraph, the reason `no product-code changes` and the log line included.
- [ ] At the end of `## What to survey`, before `## Loop`, add `### Paths that need no survey`. It says: survey a branch that changed one path not on this list; add no path to the list by judgement; a directory entry whose configured value is unset, empty or `.` covers nothing. Then two bullet groups, one backticked entry per bullet and nothing else on the bullet:
  - every path under: `` `<state_dir>/` ``, `` `<docs_root>/` ``, `` `<scripts_dir>/` ``, `` `.claude/` ``, `` `.github/workflows/` ``;
  - every file, in any directory, named: `` `*.test.*` ``, `` `devscene.config.json` ``, `` `package-lock.json` ``, `` `npm-shrinkwrap.json` ``, `` `yarn.lock` ``, `` `pnpm-lock.yaml` ``, `` `bun.lock` ``, `` `bun.lockb` ``, `` `uv.lock` ``, `` `poetry.lock` ``, `` `Pipfile.lock` ``, `` `Cargo.lock` ``, `` `Gemfile.lock` ``, `` `composer.lock` ``, `` `go.sum` ``.
- [ ] Add `--no-renames` to the two names commands: `git diff --name-only --no-renames origin/<default_branch>...<end> -- …` and `git log -c --name-only --no-renames --format= <base>..<end> …`. Without it a product file moved into a listed directory shows only its new path, and the branch is skipped. Leave the two content commands as they are.
- [ ] After that list add `### The survey dispatch`, holding one sentence and one fenced block. The sentence: fill `<names_command>` and `<diff_command>` with the two commands of the scoped branch diff, every value in them resolved. The block, exactly:

  ```
  mode: survey
  Branch diff: run both commands, the names first. Together they are the whole range to survey.
  <names_command>
  <diff_command>
  Index: <docs_root>/INDEX.md, where it exists.
  Docs tree: <docs_root>/
  ```

  In `## Loop` step 1, replace the list of inputs after `Dispatch docs-writer` with `with the block of `### The survey dispatch``.
- [ ] `docs-writer.md` → `## Invocation contract` → **Survey**: change the `Inputs:` line to `Inputs: the two commands that print the branch diff (its name list, then its content), the current <docs_root>/INDEX.md (if present), and the docs tree`, and have `### Survey (`mode: survey`)` open by telling the agent to run both commands before it classifies anything. Change no argument name, return field or schema.

**Verification:**

- `### The survey dispatch` holds exactly one fenced block, and the two new headings sit between `## What to survey` and `## Loop`.
- `grep -n "CI/config" plugin/instructions/docs_phase_instructions.md` prints nothing.
- The file still carries the fallback sentence opening "Where git reports `origin/<default_branch>` unknown" unchanged.
