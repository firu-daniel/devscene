### 1. Replace the absolute home-directory paths in the Linear research brief with sibling-relative ones

**Site:** `docs/studio-manager-edition-research/_linear_brief.md` — two places (both grep-verified in the current tree):

- the paragraph beginning `The working copy is the sibling checkout` (near line 5), which names the working copy and the Studio repository by absolute path;
- the `07-linear-business-agents-and-people.md` row of the forks table, in the substring ``Studio's `research/` folder in`` (near line 35), which names the Studio repository by absolute path.

**Failing test:** none — test (gate 6a, no machine paths)

**Class:** Broken contract

**Failure:** If `scripts/run-gates.sh` runs gate `6a no machine paths` (`bash scripts/check-machine-paths.sh`) over this tree, then it prints two hits in `docs/studio-manager-edition-research/_linear_brief.md` — `./docs/studio-manager-edition-research/_linear_brief.md:5:The working copy is the sibling checkout `<home>/Work/devscene-chore_studio_manager_linear_research`, …` — and the gate reports `FAIL  6a no machine paths`, failing the `test` gate with `run-gates: 1 failed, 30 passed`.

**Failure quoted from the log** (home directory rewritten to `<home>`; the second hit abridged to the offending clause):

```
== gate 6 — self-containment
  FAIL  6a no machine paths (printed output, which is the finding, 2 s)
        ./docs/studio-manager-edition-research/_linear_brief.md:5:The working copy is the sibling checkout `<home>/Work/devscene-chore_studio_manager_linear_research`, on branch `chore_studio_manager_linear_research`, cut from `dev`. Read and write only there. The Studio repository is checked out read-only at `<home>/Work/devscenestudio`; never write to it.
        ./docs/studio-manager-edition-research/_linear_brief.md:35:| `07-linear-business-agents-and-people.md` | … Studio's `research/` folder in `<home>/Work/devscenestudio`). Find exactly how Linear does it: … | The web, this repository (`docs/`), the Studio repository (read-only) |
...
run-gates: 1 failed, 30 passed
  - 6a no machine paths
FAIL: test (exit 1)
```

**Round class:** first round — no earlier log to compare against.

**Diagnosis.** `scripts/check-machine-paths.sh` runs `grep -rn "$HOME" .` over the working tree (excluding only build, cache and run-log directories) and gate 6a fails on any output. `.claude/context/conventions.md` states the rule it enforces: *"The self-containment gate binds every commit: nothing in this tree may name a location on the machine that wrote it."* The tracked file `docs/studio-manager-edition-research/_linear_brief.md` (added by `ff60bb28`, #520, and carried onto this branch) writes the working copy and the Studio checkout as absolute paths under the maintainer's home directory — three occurrences over two lines. The sibling brief in the same folder, `docs/studio-manager-edition-research/_brief.md`, already states the same facts in the conforming form: ``the sibling checkout `../devscene-chore_studio_manager_edition_research` `` and ``checked out read-only at `../devscenestudio`, a sibling directory of the DevScene checkout``. No code is involved; this is a documentation-only fix in the catch-all layer.

**Fix.** In `docs/studio-manager-edition-research/_linear_brief.md`, rewrite every absolute home-directory path as a path relative to the DevScene checkout, following `_brief.md`'s wording:

- [ ] In the `The working copy is the sibling checkout` paragraph, replace `` `<home>/Work/devscene-chore_studio_manager_linear_research` `` with `` `../devscene-chore_studio_manager_linear_research` ``.
- [ ] In the same paragraph, replace `` `<home>/Work/devscenestudio` `` with `` `../devscenestudio`, a sibling directory of the DevScene checkout `` (the `_brief.md` phrasing).
- [ ] In the `07-linear-business-agents-and-people.md` table row, replace ``Studio's `research/` folder in `<home>/Work/devscenestudio` `` with ``Studio's `research/` folder in `../devscenestudio` ``.
- [ ] Confirm with a plain `grep` of the file for the home-directory prefix that no absolute home path remains anywhere in it; change no other wording.
