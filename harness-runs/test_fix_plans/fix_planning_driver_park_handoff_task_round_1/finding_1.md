### 1. Four research briefs name an absolute working-copy path under the home directory

**Site anchors** (each grep-verified in the current tree; the line numbers are navigation hints only):

- `docs/scene-integration-layer-research/_review_brief.md` — the sentence beginning "The working copy is `" at the end of the opening paragraph (line 3).
- `docs/scene-integration-layer-research/_brief.md` — "The working copy is `", followed by "on branch `chore_scene_integration_layer_research`, cut from `dev` at `39db386a`" (line 5).
- `docs/ai-demand-research/_review_brief.md` — the sentence beginning "The working copy is `" at the end of the opening paragraph (line 3).
- `docs/ai-demand-research/_brief.md` — "The working copy is `", followed by "on branch `chore_ai_demand_research`, cut from `dev`" (line 5).

**Failing test:** none — 6a no machine paths (gate 6, self-containment, run by `scripts/run-gates.sh` through `scripts/check-machine-paths.sh`)

**Class:** Broken contract

**Failure:** If the running program runs gate 6a (`scripts/check-machine-paths.sh`, a `grep -rn "$HOME"` over the tree) under `commands.test`, then it prints four hits, `FAIL  6a no machine paths (printed output, which is the finding, 2 s)`, and the test gate exits 1 (`run-gates: 1 failed, 30 passed`), because four tracked research briefs spell an absolute path under the home directory, which the self-containment gate forbids in every commit.

**Failure, quoted from the log** (machine paths rewritten: the home directory is `<home>`):

```
  FAIL  6a no machine paths (printed output, which is the finding, 2 s)
        ./docs/scene-integration-layer-research/_review_brief.md:3:You review ONE research file in `docs/scene-integration-layer-research/`, written under [`_brief.md`](_brief.md) (read the brief and issue #497 first). Read-only on everything except your own output file, `docs/scene-integration-layer-research/reviews/<same file name>`. Do not commit. The working copy is `<home>/Work/devscene-chore_scene_integration_layer_research`.
        ./docs/scene-integration-layer-research/_brief.md:5:The working copy is `<home>/Work/devscene-chore_scene_integration_layer_research`, on branch `chore_scene_integration_layer_research`, cut from `dev` at `39db386a`. Read and write only there. Issue #497 (`gh issue view 497`) is the task; read it in full first.
        ./docs/ai-demand-research/_review_brief.md:3:You review ONE research file in `docs/ai-demand-research/`, written under [`_brief.md`](_brief.md) (read the brief first). Read-only on everything except your own output file, `docs/ai-demand-research/reviews/<same file name>`. Do not commit. The working copy is `<home>/Work/devscene-chore_ai_demand_research`.
        ./docs/ai-demand-research/_brief.md:5:The working copy is `<home>/Work/devscene-chore_ai_demand_research`, on branch `chore_ai_demand_research`, cut from `dev`. Read and write only there. The layout follows `docs/scene-integration-layer-research/` (read its `_brief.md` and `README.md` → `## How this was researched` for the shape, not for content).
...
run-gates: 1 failed, 30 passed
  - 6a no machine paths
FAIL: test (exit 1)
== run-test-suite.sh: gate test exited 1 ==
```

**Round class:** first round. No earlier log was named, so there is nothing to classify it against as new or persisting.

**Diagnosis.** Gate 6a is `scripts/check-machine-paths.sh`: it runs `grep -rn "$HOME" .` over the working tree, with a fixed list of excluded directories and three anchored filters, and the gate fails on any printed output (`docs/development.md` → gate 6; `.claude/context/conventions.md`: "nothing in this tree may name a location on the machine that wrote it"). `docs/` is not excluded, and none of the filters matches these files. A grep of the current tree confirms that exactly these four lines carry an absolute path under the home directory. Each one names the second working copy the research was written in: `devscene-chore_scene_integration_layer_research` for the two `docs/scene-integration-layer-research/` briefs, and `devscene-chore_ai_demand_research` for the two `docs/ai-demand-research/` briefs. Both directories are tracked. They arrived through the merged research commits `55bc8779` (#498) and `2c6e97f0` (#499), not through this branch's own units. They are in this branch's tree, though, so gate 6a fails here until they are rewritten. The cause lies in the tree and has nothing to do with the environment or the sandbox, so the failure can be fixed on this branch. The gate script is correct and needs no change.

**Fix.** Rewrite the four sentences so that no absolute path remains and each still names the same working copy. In every case, replace the backticked absolute path with the working copy's directory name, given as a sibling of the checkout:

- [ ] `docs/scene-integration-layer-research/_review_brief.md`: make the final sentence of the opening paragraph read: The working copy is the sibling checkout `../devscene-chore_scene_integration_layer_research` (beside the main checkout).
- [ ] `docs/scene-integration-layer-research/_brief.md`: make the opening of the line read: The working copy is the sibling checkout `../devscene-chore_scene_integration_layer_research` (beside the main checkout), on branch `chore_scene_integration_layer_research`, cut from `dev` at `39db386a`. Leave the rest of the line unchanged.
- [ ] `docs/ai-demand-research/_review_brief.md`: make the final sentence of the opening paragraph read: The working copy is the sibling checkout `../devscene-chore_ai_demand_research` (beside the main checkout).
- [ ] `docs/ai-demand-research/_brief.md`: make the opening of the line read: The working copy is the sibling checkout `../devscene-chore_ai_demand_research` (beside the main checkout), on branch `chore_ai_demand_research`, cut from `dev`. Leave the rest of the line unchanged.
- [ ] Change no other text in these files. Do not alter `scripts/check-machine-paths.sh`, its exclusions or `docs/development.md`. Do not move or delete the research files to get past the gate.
- [ ] Afterwards, a fixed-string grep for the home directory (the value of a bare `printenv HOME`) over `docs/scene-integration-layer-research/` and `docs/ai-demand-research/` must print nothing. Write no other home-directory path anywhere in this change, including in prose: use `<home>` or `~/` there (`docs/development.md` → "Why the recipe never spells the container user's home").

**Deviations from plan:** The finding names no test file (`none — 6a no machine paths`), so the row-`G.4` check took the fix-site fallback: before any edit, a grep of the four site anchors showed each still carried the absolute working-copy path, so the fix was implemented. Gate 6a (`scripts/check-machine-paths.sh`) was not run, because a unit never runs a gate script. It is deferred to the Run gates phase, which reaches it through `commands.test` → `scripts/run-gates.sh`. The close rests on a fixed-string grep for the `printenv HOME` value over `docs/scene-integration-layer-research/` and `docs/ai-demand-research/`, which printed nothing (grep exit 1). It also rests on a whole-tree `bash scripts/typecheck.sh` (`PASS: typecheck`) and on the selected tree guard `test/no-container-home-paths.test.mjs` (`# pass 1`, `# fail 0`).
