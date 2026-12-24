### 2. `hr_push_held` resolves the push remote with its own copy of `push-branch.sh`'s rule

**File:** `cli/templates/scripts/lib/harness-run-lib.sh` (`hr_push_held`) — "config --get \"branch.$branch.remote\""; and `cli/templates/scripts/push-branch.sh` — "remote=\"$(git -C \"$main_top\" -c core.hooksPath=\"$pinned\" config --get". The same two sites in the self-adopted copies `scripts/lib/harness-run-lib.sh` and `scripts/push-branch.sh`.

**Problem.** `hr_push_held` answers whether `push-branch.sh` would hold or refuse a push, so it must judge the same remote. It gets that remote from its own copy of the rule: `branch.<branch>.remote`, else `origin`. `push-branch.sh` already holds the rule inline.

`.claude/context/conventions.md` → `### Where a new responsibility goes` says a responsibility that already has a home does not get a second one, and to import the owner instead of adding a copy. `push-branch.sh` sources this library, so both can call one function.

The two copies agree today and no wrong result was found, so this is a Should Fix.

**Fix.**

1. In `cli/templates/scripts/lib/harness-run-lib.sh`, directly above `hr_push_held`, add:

   ```bash
   # hr_push_remote <main_top> <branch> — print the remote a push of <branch>
   # goes to: `branch.<branch>.remote`, else `origin`. The caller refuses a name
   # starting `-`. Reads `HR_PINNED_HOOKS_PATH`, so a caller calls
   # `hr_pinned_hooks_path` first.
   hr_push_remote() {
     local main_top="${1-}" branch="${2-}" remote
     remote=$(git -C "$main_top" -c core.hooksPath="${HR_PINNED_HOOKS_PATH-}" config --get "branch.$branch.remote" 2>/dev/null) || remote=""
     printf '%s\n' "${remote:-origin}"
   }
   ```

2. In `hr_push_held`, replace the `remote=$(git … config --get …) || remote=""` line and the `[ -n "$remote" ] || remote=origin` line with:

   ```bash
   remote=$(hr_push_remote "$main_top" "$branch")
   ```

   Keep the `case "$remote" in -*) return 1 ;; esac` line. In its header comment, replace "The remote is resolved as `push-branch.sh` resolves it." with "The remote is `hr_push_remote`'s."

3. In `cli/templates/scripts/push-branch.sh`, replace the matching two lines under the comment "The remote: the branch's own `branch.<branch>.remote`, else `origin`." with:

   ```bash
   remote="$(hr_push_remote "$main_top" "$branch")"
   ```

   `pinned` is `HR_PINNED_HOOKS_PATH`, set earlier in the script, so the call reads the same pin. Keep the option-like-name refusal that follows.

4. In the library's header, name `hr_push_remote` beside `hr_push_held` in the list of what the library answers, and add it to the sentence saying which functions read `HR_PINNED_HOOKS_PATH` as `hr_pinned_hooks_path` left it.

5. Copy both files byte for byte to `scripts/lib/harness-run-lib.sh` and `scripts/push-branch.sh`.

No new test is needed: `cli/test/watcher-held-push.test.mjs` → "hr_push_held: held while the workflow commit is unpushed, …" covers an option-like remote and `origin`, and `cli/test/push-branch-hold.test.mjs` covers the script.
