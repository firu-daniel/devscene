# Autonomous user-review round — the session's part up to the end of the improvement observations, less the interactive tests

---

## Resolved values

The tokens below resolve from the runtime or from the adopting repository's `devscene.config.json`. Every other `<…>` name in this file is resolved where it appears.

| Token | Class | How to resolve it |
|---|---|---|
| `<repo_root>` | derived at runtime | The absolute root of the checkout this run is executing in, as the calling command took it. |
| `<MAIN_REPO>` | derived at runtime | The main checkout — the path a bare `printenv DEVSCENE_MAIN_REPO` prints, else the path `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` resolves, and a stop with its sentence when it resolves none. Spell it as a literal absolute path in the command, never through a substitution or a variable. |
| `<plugin_root>` | derived at runtime | The plugin's absolute root, as the calling command took it. |
| `<scripts_dir>` | config value | `scriptsDir` — the repo-relative directory of the generated wrapper scripts; `devscene-scripts/` when the key is absent. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |

---

## The session's part

The flow host is the program behind `flow-walker.sh`. It takes every step of the round up to the end of its improvement observations but the interactive tests.

1. **Issue the first command**, one literal line with no `$`, from `<repo_root>`. `<branch>` is the branch the calling command took. Put a value that holds a space in single quotes.

   ```
   bash <MAIN_REPO>/<scripts_dir>/flow-walker.sh run --engine user_review --branch <branch> --plugin-dir <plugin_root>
   ```

2. **Act on what it prints** as `${CLAUDE_PLUGIN_ROOT}/instructions/terminal_walk.md` states, until `action: done`, or until another action or a failed call ends the run.
3. **On `action: done` with a `next:` line**, each time a call ends there, take the round `<n>` from the first line of `<state_dir>/flow_progress/<branch>_progress.md`, `(engine: user_review, round <n>)`, and resolve:
   - `<fix_plan_path>` — `<state_dir>/user_reviews/<branch>_fix_plan.md` for round 1, `<state_dir>/user_reviews/<branch>_fix_plan_<n>.md` above it.
   - `<fix_finding_dir>` — `<state_dir>/user_reviews/<branch>_fix_plan/` for round 1, `<state_dir>/user_reviews/<branch>_fix_plan_<n>/` above it.

   When `next:` names a later entry than `R4`, show the user, word for word, each `note:` line of this session's calls, the earlier ones included, that says one of these:

   - about the documentation phase: a survey, a review, a revision, a document, a commit or a push failed, was not made, was refused or was skipped; the phase stopped; its target list could not be read, written or committed; or a file was not put back. Leave out a line that says no survey was needed or that there was nothing to write.
   - about the branch statistics: their writer failed or wrote none, or their file was not written, not committed, not pushed or not put back.
   - about the improvement observations: they, or your notes of the interactive tests, were not written, not taken over, not committed, not pushed or not put back.

   Show nothing when there is none.

   Then go to the calling command's step for the entry `next:` names, straight on in this session. There is no approval gate: do not pause or ask.
4. **On `action: done` with no `next:` line**, tell the user that the round is finished, show the `## User-review round <n>` section of the file the `summary:` line names, word for word, with `<n>` taken as in step 3, and end. With no `summary:` line, show the `note:` lines that say why there is none, those of this session's earlier calls included. When none says why, say that the branch holds no committed summary of this round.

These bind every step above:

- An agent's return is the flow host's to read. Never check it, act on it or start its agent again on your own.
- Add nothing to a prompt, a `context_notes:` line included.
- When a question quotes a blocker that opens `workflow park point: `, also show the user the `### Workflow change (applied by hand)` section of the file the blocker names, copied verbatim. Tell the user to commit that change on `<branch>`, on top of its tip in this checkout, and push it by hand, and to answer only then: an answer alone changes nothing.
