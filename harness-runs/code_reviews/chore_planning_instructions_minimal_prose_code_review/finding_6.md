### 6. Three commands keep the push-guard description in the `<protected_branches>` row

**File:** the `<protected_branches>` row of `## Resolved values` in `plugin/commands/branch-start-plan-autonomous.md`, `plugin/commands/branch-start-user-review-fix-autonomous.md` and `plugin/commands/branch-start-docs-autonomous.md` — "The `pre-push` git hook enforces that set; above it, the plugin's `PreToolUse` protected-branch guard"

This branch cut the description of the two enforcement layers from the `## Hard boundary` section of these three commands and of the autonomous forks. The same description stays in the token row of the same three files, in a row the branch edited for its `<default_branch>` wording. Task 7's closing search looked for "which is evaluated before any", and the row spells it "evaluated before any", so the search did not find it.

The orchestrator does not act on which layer refuses a push. The rule it follows is in `## Hard boundary`: never merge to, push to, or open a PR against a protected branch. The layers are described in `plugin/docs/AUTONOMOUS_FLOW.md`, which owns that description. The task prompt asks for the same change in every copy of a shared block.

**Fix:** in each of the three rows, delete this sentence, so that the row ends at "the branch `defaultBranch` names.":

```markdown
 The `pre-push` git hook enforces that set; above it, the plugin's `PreToolUse` protected-branch guard together with the generated permission profile's `Bash(git push:*)` **`ask`** entry — evaluated before any `allow`, and refused in an unattended run — is the best-effort layer.
```

Leave the paragraph below `## Hard boundary` about `push-branch.sh` refusing a protected branch as it is.
