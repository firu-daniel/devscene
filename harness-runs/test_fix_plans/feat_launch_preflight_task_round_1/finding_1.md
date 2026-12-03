### 1. Remove machine paths from the studio-manager-edition research docs

**Site:**

- `docs/studio-manager-edition-research/_review_brief.md` — the sentence beginning `The working copy is ` (near line 3).
- `docs/studio-manager-edition-research/_brief.md` — the sentence beginning `The working copy is the sibling checkout ` (near line 5).
- `docs/studio-manager-edition-research/03-existing-manager-views.md` — the bullet beginning `- **Studio, read-only:** ` (near line 11).

Each anchor was grep-verified in the current tree: these three lines are the only hits for the home-directory prefix under `docs/studio-manager-edition-research/`.

**Failing test:** none — 6a no machine paths (`scripts/check-machine-paths.sh`, run by `scripts/run-gates.sh`)

**Class:** Broken contract

**Failure:** If the running program runs gate `6a no machine paths` over this tree, then it prints three lines naming absolute home-directory paths and the `test` gate exits 1 with `run-gates: 1 failed, 30 passed` / `  - 6a no machine paths`, breaking the self-containment rule that nothing in the tree names a location on the machine that wrote it.

**Failure, as the log reports it** (home directory rewritten to `<home>`):

```
  FAIL  6a no machine paths (printed output, which is the finding, 2 s)
        ./docs/studio-manager-edition-research/_review_brief.md:3:You review ONE research file in `docs/studio-manager-edition-research/`, written under [`_brief.md`](_brief.md) (read the brief first). Read-only on everything except your own output file, `docs/studio-manager-edition-research/reviews/<same file name>`. Do not commit. The working copy is `<home>/Work/devscene-chore_studio_manager_edition_research`; the Studio repository is read-only at `<home>/Work/devscenestudio`.
        ./docs/studio-manager-edition-research/_brief.md:5:The working copy is the sibling checkout `<home>/Work/devscene-chore_studio_manager_edition_research`, on branch `chore_studio_manager_edition_research`, cut from `dev`. Read and write only there. The Studio repository is checked out read-only at `<home>/Work/devscenestudio` (also `firu-daniel/devscenestudio` on GitHub, readable with `gh api`); never write to it.
        ./docs/studio-manager-edition-research/03-existing-manager-views.md:11:- **Studio, read-only:** `<home>/Work/devscenestudio/research/` and `firu-daniel/devscenestudio` issue #1, read through `gh`.
...
run-gates: 1 failed, 30 passed
  - 6a no machine paths
FAIL: test (exit 1)
```

**Diagnosis:**

- Gate 6a (`scripts/check-machine-paths.sh`) runs `grep -rn "$HOME" .` over the working directory, excluding only build output, caches, test logs and the gitignored run-state paths its header names, and fails on any printed line. The three hits are tracked files, so no exclusion applies, and the fix is to the documents, not to the checker.
- The three files were added by `d8dde98a chore: studio manager edition research (#516)`, which is already on `origin/dev`; this branch does not modify them (`git diff origin/dev...HEAD -- docs/studio-manager-edition-research` is empty). The failure is inherited from the base branch, not caused by this branch's work. It still fails this branch's gate, and the files are tracked text in this tree, so it is fixable here.
- Class: new this round. This is round 1, so no earlier log exists to compare against.
- `.claude/context/conventions.md` → `## The testing bar` states the rule: *"The self-containment gate binds every commit: nothing in this tree may name a location on the machine that wrote it"*.

**Fix:**

Rewrite each absolute path as a location relative to this repository's parent directory, so the docs keep their meaning without naming the writer's home. Do not use `~` either: the rule is about naming the writer's machine location, and a sibling-relative form is portable.

- [ ] `docs/studio-manager-edition-research/_review_brief.md`: replace `` `<home>/Work/devscene-chore_studio_manager_edition_research` `` with `` `../devscene-chore_studio_manager_edition_research` `` (the sibling checkout beside this repository), and `` `<home>/Work/devscenestudio` `` with `` `../devscenestudio` ``. Where the sentence needs it, add a few words saying these are sibling directories of the DevScene checkout.
- [ ] `docs/studio-manager-edition-research/_brief.md`: make the same two replacements. Keep the branch name `chore_studio_manager_edition_research`, its base `dev` and the `firu-daniel/devscenestudio` GitHub reference unchanged. Neither is a machine path.
- [ ] `docs/studio-manager-edition-research/03-existing-manager-views.md`: replace `` `<home>/Work/devscenestudio/research/` `` with `` `../devscenestudio/research/` `` (or `` `research/` in the Studio repository ``). Leave the `firu-daniel/devscenestudio` issue #1 reference as it is.
- [ ] Change nothing else in these files. They are research records, so change only the path spelling and leave every finding, quote and conclusion as it is.
- [ ] After editing, confirm with a plain `grep -rn` of the home-directory prefix over `docs/studio-manager-edition-research/` that it prints nothing. This is a text search, not a gate or test run.

**Deviations from plan:** The finding's gate `6a no machine paths` (`scripts/check-machine-paths.sh`) is run by `scripts/run-gates.sh`, which `commands.test` reaches; it was not run here and is deferred to the Run gates phase. The fix rests on the plain `grep -rn` of the home-directory prefix over `docs/studio-manager-edition-research/`, which printed nothing (exit 1).
