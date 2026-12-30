# Autonomous user-review round — the session's part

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

The flow host is the program behind `flow-walker.sh`. It takes every step of the round but the fixes of a failed round of interactive tests. The tests themselves, the closing steps and the end-of-run checks are its steps too.

1. **Issue the first command**, one literal line with no `$`, from `<repo_root>`. `<branch>` is the branch the calling command took. Put a value that holds a space in single quotes.

   ```
   bash <MAIN_REPO>/<scripts_dir>/flow-walker.sh run --engine user_review --branch <branch> --plugin-dir <plugin_root>
   ```

2. **Act on what it prints** as `${CLAUDE_PLUGIN_ROOT}/instructions/terminal_walk.md` states, until `action: done`, or until another action or a failed call ends the run.
3. **On `action: done` with `next: R4`**, a round of interactive tests failed. Keep the absolute path the `findings:` line gives: it is the list to fix. Take the round `<n>` from the first line of `<state_dir>/flow_progress/<branch>_progress.md`, `(engine: user_review, round <n>)`, and resolve:
   - `<fix_plan_path>` — `<state_dir>/user_reviews/<branch>_fix_plan.md` for round 1, `<state_dir>/user_reviews/<branch>_fix_plan_<n>.md` above it.
   - `<fix_finding_dir>` — `<state_dir>/user_reviews/<branch>_fix_plan/` for round 1, `<state_dir>/user_reviews/<branch>_fix_plan_<n>/` above it.

   Then go to the calling command's step for the fixes of that list, straight on in this session. There is no approval gate: do not pause or ask.
4. **On `action: done` with no `next:` line**, the round is over. Take `<n>` as in step 3. Tell the user, in this order, and end:
   1. That the round was already finished, when the first call of this session is the one that ended here and a `note:` line says so. After any other call, leave that note out: this session finished the round.
   2. The round's section, `## User-review round <n>`, word for word:
      - from the file the `summary:` line names;
      - with no `summary:` line, from the `note:` lines of the last call of this session that printed the section, without the `note: ` before each line. Say that it is not committed;
      - where neither has it, say instead that the branch holds no committed section of this round.
   3. Word for word, each `note:` line of this session's calls, the earlier ones included, that says one of these. Show nothing when there is none.
      - About the interactive tests: a test stayed blocked (`interactive test <T> is still blocked: `), the dev server could not be checked (`the dev server of the interactive tests could not be checked: `), or a dev server may still be running (a line that opens `the run's dev server on port `).
      - About the documentation phase: a survey, a review, a revision, a document, a commit or a push failed, was not made, was refused or was skipped; the phase stopped; its target list could not be read, written or committed; or a file was not put back. Leave out a line that says no survey was needed or that there was nothing to write.
      - About the branch statistics: their writer failed or wrote none, or their file was not written, not committed, not pushed or not put back.
      - About the improvement observations: they, or your notes of the interactive tests' fixes, were not written, not taken over, not committed, not pushed or not put back.
      - About the clarification digest or the run summary: it was not written, not committed, not pushed or not put back.
      - About the end-of-run checks: a fix ran (`<name>: running the fix <script>`); the fixes were committed (`end-of-run fixes committed: `, or `the end-of-run fixes commit landed although the commit wrapper reported an error`); a workflow file was put back (`workflow file put back to what HEAD holds: `); or the push after them did not land (a line that opens `the push did not land: `). Leave out a line that says only that a check ran.
   4. The whole of `<state_dir>/scratch/session_report/<branch>/user_review_<n>.md`, word for word, where that file exists.
   5. The `note:` line that says a review file waits, where there is one. Never type the command it names yourself.
   6. **Optional next round.** If you have further observations after this round, drop them with `/devscene:branch-user-review <branch>: <your observations>`, then type `/devscene:branch-start-user-review-fix-autonomous` again.

   Never start that next round yourself.

These bind every step above:

- An agent's return is the flow host's to read. Never check it, act on it or start its agent again on your own.
- Add nothing to a prompt, a `context_notes:` line included.
- When a question quotes a blocker that opens `workflow park point: `, also show the user the `### Workflow change (applied by hand)` section of the file the blocker names, copied verbatim. Tell the user to commit that change on `<branch>`, on top of its tip in this checkout, and push it by hand, and to answer only then: an answer alone changes nothing.
