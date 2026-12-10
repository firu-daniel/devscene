### 2. The credential paragraphs still say the gate worker's credentials are masked "inside its own `bwrap` sandbox"

**File:** `cli/templates/claude/settings.autonomous.json` (`_README`, the entry opening `CREDENTIALS ARE DENIED ON BOTH SIDES`) — "masks every `files` path below again, inside its own `bwrap` sandbox"; and `docs/cli.md` §6 → **Credentials are denied on both sides.** — "masks every `files` path again, inside its own `bwrap` sandbox"

The branch brought this template's `FOUR COMMANDS RUN OUTSIDE THE SANDBOX` entry, and `docs/cli.md` §6's **Four scripts run outside the sandbox, each in one spelling.**, up to date with the macOS arm. Two paragraphs beside them that describe the same launcher still name only the `bwrap` arm. On macOS the launcher masks no credential path. It read-denies each one with a `(deny file-read* (subpath …))` line in its Seatbelt profile, and it unsets the `envVars` names through `env -u` (`cli/templates/scripts/launch-sandboxed-gates.sh` → THE SEATBELT PROFILE, `lsg_seatbelt_profile_var`, `lsg_seatbelt_env_args_var`). The sentences describe the tool and give no step, so this is a Should Fix. They are false on macOS, and they sit in the profile an adopter receives.

This site was flagged in planning: in `harness-runs/task_plan_reviews/feat_macos_run_gates_sandbox/review_1.md`, the Should Fix item headed *"Scope register gap, disposition (ii)"* lists it. No task reached it, and `review_2.md` → `## Incidental findings (not gating)` records the gap as still open.

**Fix:**

- `cli/templates/claude/settings.autonomous.json` → the `CREDENTIALS ARE DENIED ON BOTH SIDES` `_README` string: replace
  `and for the gate worker it starts it unsets every \`envVars\` name below and masks every \`files\` path below again, inside its own \`bwrap\` sandbox.`
  with
  `and for the gate worker it starts it unsets every \`envVars\` name below and denies every \`files\` path below again, inside its own sandbox: masked under \`bwrap\` on Linux and WSL2, read-denied by its Seatbelt profile on macOS.`
  Leave every other byte of the string unchanged. The string is JSON, so do not add a `"` or a raw newline.
- `docs/cli.md` §6 → **Credentials are denied on both sides.**: replace
  `unsets every \`envVars\` name and masks every \`files\` path again, inside its own \`bwrap\` sandbox`
  with
  `unsets every \`envVars\` name and denies every \`files\` path again, inside its own sandbox — masked under \`bwrap\` on Linux and WSL2, read-denied by its Seatbelt profile on macOS`
  and keep the `([`sandbox-record.md`](sandbox-record.md) residual 13)` citation after it.

`examples/notes-app/.claude/settings.autonomous.json` carries the rendered copy of the template string. It is re-rendered by hand after the merge, under the story index's existing **Manual setup required** step, and this fix does not edit it. No test file quotes either sentence, so the fix edits no test and runs none of its own.
