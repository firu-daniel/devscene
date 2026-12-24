# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **Story index, `## Scope register` — two sites no derivation entry reaches.**
   - `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule` says the autonomous docs flow "commits through the wrapper's subject form `<path>... -- <subject>`". Task 15 adds an `--artifact run-summary --push` commit to that flow, so the sentence becomes incomplete. The site has no row. It takes `no-change` as a conventions document, with the staleness recorded for a supervised follow-up, as rows 3 and 4 do.
   - `plugin/commands/branch-start-docs-autonomous.md` is row 38, but only as "read by hand"; neither stated entry reaches it.
   - Corrected command entry, strictly wider: `git grep -l -i -E "run_summaries|run-summary|run summary|docs_catalog_documents|docs[- ]catalog (run|orchestrator|autonomous)|docs run|docs flow|docs-autonomous" -- "*.md" "*.txt" "schemas/*.json" "cli/templates/scripts/flows/*.json" ":!harness-runs" ":!docs/*research*" ":!examples" ":!CHANGELOG.md"`. Every further file it reaches needs a row; of the matching lines read, only the one in `.claude/context/plugin.md` is falsified by this branch.
2. **`task_15_plan.md` — the new commit call and `## Commit mechanics (single source of truth)` disagree in one file.** That section tells the session to issue the push "as its **own** Bash call, never in the same call as the commit", and its exit list has no exit 4. The new section pushes with `--push` and acts on exit 4. Have the task scope the existing section to the document commits, or say in the new section that its call carries its own push and exits.
3. **`task_6_plan.md` — an uncommitted section can be committed later with old figures.** After a refused commit on a branch with no committed summary, the section stays on disk. The next launch's `write-docs` answers `unchanged:` with that text (`devscene-run-report/src/devscene_run_report/render/run_summary.py` → `append_section`), and the driver commits it. If a person added a checklist entry in between, the committed section leaves out the documents written since. State whether that is accepted, or have the write step drop a docs section `HEAD` does not hold before it writes.

## Nice to Have
1. **`task_8_plan.md`** — a blank line is missing before `**Work:**` and before `**Verification:**`.
