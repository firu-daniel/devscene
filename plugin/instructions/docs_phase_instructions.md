# Docs phase — keep the "second brain" in sync with a shipped change (post-implementation, mode 2)

**Skip this phase unless `phases.docs` is `true` in `devscene.config.json`.**

## Resolved values

The tokens below resolve from the adopting repository's `devscene.config.json`. Every other `<…>` name in this file is resolved where it appears.

| Token | Class | How to resolve it |
|---|---|---|
| `<docs_root>` | config value | `docs.root` — the repo-relative directory holding the documentation corpus this phase writes into. Read **only** when `phases.docs` is `true`. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. Inside a git pathspec, strip any trailing slash from it. It is never dot-named: no path segment of it may begin with a dot. |
| `<scripts_dir>` | config value | `scriptsDir` — the repo-relative directory the generated wrapper scripts live in. |
| `<default_branch>` | config value | `defaultBranch`. Its remote-tracking ref `origin/<default_branch>` is the diff base the auto-skip rule computes the branch's changed files against. Where git reports `origin/<default_branch>` unknown — a repository with no `origin` remote — re-issue that command once with `<default_branch>` in its place and say which base you used. |

---

Write or update the affected docs under `<docs_root>` on this run's own branch, by dispatching `docs-writer` and `docs-reviewer`.

## Where it runs & the non-blocking rule

- Run it **after** the branch's implementation and reviews are complete, at the **start of Phase D**, before the statistics and improvement-observations writes.
- **Best-effort.** Log any failure (survey error, writer/reviewer failure, non-convergence) and go on with the flow.
- **Ledger.** Where the activating override names a flow-progress ledger entry for this phase, flip that entry alone (`${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` §1.6) when the phase ends, on every ending: docs committed, nothing to write, or failed and logged.

## Auto-skip

Compute the changed files (`git diff --name-only origin/<default_branch>...HEAD -- ':(top,exclude)<state_dir>/*<branch>*' ':(top,exclude)<state_dir>/docs_catalog/reviews/*'`, or the run's known diff). **Skip the whole phase** (log `docs phase: no product-code changes — skipped`) when the diff touches **only** non-product paths — `<state_dir>/`, `.claude/`, `<scripts_dir>/`, `*.test.*`, CI/config, lockfiles.

Otherwise compute the content diff too: `git diff origin/<default_branch>...HEAD -- ':(top,exclude)<state_dir>/*<branch>*' ':(top,exclude)<state_dir>/docs_catalog/reviews/*'`. The two commands together are **the scoped branch diff**, which `diff_ref` names in step 2's `docs-reviewer` dispatch. Never run either without the exclusions.

## Loop

1. **Survey.** Dispatch `docs-writer` with `mode: survey`, the scoped branch diff from `## Auto-skip` (name list + diff), the current `<docs_root>/INDEX.md` (if present), and the docs tree. Read its return as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states:
   - `targets` → walk `` `docs-writer.targets` `` in step 2, one item per target (`action` `new` / `update`, `slug`, `output_path`, `reason`, `entry_hints`).
   - `targets_none` → log `` `docs-writer.reason` `` and end the phase.
   - `phase_disabled` or `blocker`, or the third consecutive return that fails the check (`agent_return_contract.md` → `## A return that fails the check`) — this step's `error` route → log it and end the phase.
2. **Per target** (walk the list; check `<state_dir>/STOP` + `<state_dir>/PAUSE` before each dispatch, same safety contract as the surrounding flow):
   - **Write.** Dispatch `docs-writer` with `mode: update`, the target, the same scoped branch diff, and — for `action: update` — the current content of `output_path`. An `outcome` of `written` → review and commit `` `docs-writer.doc_path` ``; an `outcome` of `phase_disabled` or `blocker`, or a third failing return — this bullet's `error` route → log it, skip this target, and continue with the next. A re-dispatch in the fix loop routes an `outcome` of `written` the same way; on its `error` route, commit the doc as-is and append `<slug>` + the open findings to `<state_dir>/docs_catalog/needs_review.md`.
   - **Review.** Dispatch `docs-reviewer` with `mode: update`, `doc_path`, `diff_ref`, the target, `findings_path = <state_dir>/docs_catalog/reviews/<slug>/review_<i>.md`, `iteration=i`. Read its return as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states: an `outcome` of `PASS` → commit; an `outcome` of `FAIL` → the fix loop; an `outcome` of `phase_disabled` or `blocker`, or the third consecutive return that fails the check — this bullet's `error` route → append `<slug>` and `` `docs-reviewer.blocker` ``, `` `docs-reviewer.reason` `` or the check that failed to `<state_dir>/docs_catalog/needs_review.md` and commit the doc as-is.
     - **Resolve `<i>` to the next free index.** List `<state_dir>/docs_catalog/reviews/<slug>/`: `<i>` is one past the highest `review_<n>.md`, or `0` when the directory is absent or empty. Never write to an index that exists.
   - **Fix loop (cap 3).** On an `outcome` of `FAIL`, re-dispatch the writer with `` `docs-reviewer.findings_file` `` and re-review at `i+1`, at most three times; then commit the doc as-is and append `<slug>` + the open findings to `<state_dir>/docs_catalog/needs_review.md`.
   - **Missed-doc ripple.** If the review's return carries `` `docs-reviewer.missed_docs` ``, append those slugs to the working target list as `update` targets.
   - **Commit + push.** Stage the doc + any accumulator (`needs_review.md`, review findings), subject `docs: <new|update> <doc_title>`, by `## Commit mechanics` below, with this phase's own paths and subject.
3. **INDEX.** If `<docs_root>/INDEX.md` exists and any doc was created/updated, dispatch `docs-writer` (`mode: update`, target = the INDEX) to fold the new/updated docs (and any new `parity_gaps.md` / `needs_review.md` entries) into the map; commit it. Read its return as step 2's **Write** bullet states, except that an `outcome` of `written` is committed without a review; on its `error` route, log it and commit nothing for the INDEX. If no INDEX exists, skip this step.

## Commit mechanics

Commit and push as `${CLAUDE_PLUGIN_ROOT}/instructions/docs_orchestration_instructions_autonomous.md` → `## Commit mechanics (single source of truth)` states: the commit call, then the push as its own call, whatever the commit returned.
