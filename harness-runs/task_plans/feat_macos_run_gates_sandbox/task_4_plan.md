### Task 4 — State the macOS arm in the permission profile template's excluded-commands note

**Goal:** The adopter-facing note in the generated permission profile must say what the gate launcher now does on macOS. Its `FOUR COMMANDS RUN OUTSIDE THE SANDBOX` entry currently says that *"off a bubblewrap host it starts nothing"*, which Task 2 makes false while the sandbox is on.

**Depends on:** Task 2. On macOS, with the base profile's sandbox on, the launcher now starts the gate worker under a Seatbelt profile of its own through `sandbox-exec`. That profile allows writes only to the run copy and a private temp directory, denies writes to the profile's protected paths there, denies reads of the credential paths, and allows no network but loopback. With `.sandbox.enabled` `false` the launcher answers `in-session` and starts nothing, on every host. A host with neither bubblewrap nor Seatbelt refuses. This task restates that; it changes no behaviour.

**Story-wide constraints this task acts on.** No configured value is frozen into the text: keep every `{{scriptsDirAbs}}` token as it is and add no new `{{…}}` token. The template's rendered copies — `examples/notes-app/.claude/settings.autonomous.json` and the main checkout's own profile — are re-rendered by hand after the merge, because they sit under a `.claude/` directory that the run's tool layer refuses to edit. Do not edit them here.

### Targets

- `cli/templates/claude/settings.autonomous.json` — the `_README` entry opening `FOUR COMMANDS RUN OUTSIDE THE SANDBOX, EACH IN ONE SPELLING`.

**Work:**

- [ ] In that entry, extend the sentence *"The gate launcher is excluded because on a bubblewrap host (Linux, WSL2) a process a sandboxed call detaches did not outlive the call (docs/sandbox-verification.md row F10)."* with the macOS reason. On macOS the exclusion keeps the launcher's own `sandbox-exec` from being applied inside the session's Seatbelt sandbox.
- [ ] Replace *"it starts the gate worker under its own `bwrap` sandbox with no network, writing only the run copy, the profile's protected paths there read-only and the credential paths below masked, and off a bubblewrap host it starts nothing."* with the two arms. Under `bwrap` on Linux and WSL2 the worker gets no network. Under a Seatbelt profile through `sandbox-exec` on macOS it gets no network but loopback. In both it writes only the run copy and a private temp directory, the profile's protected paths there are read-only, and the credential paths below are unreadable. With this profile's sandbox off it starts nothing, and on any other host it refuses.

**Verification:**

- `jq -e . cli/templates/claude/settings.autonomous.json` exits `0`, so the template is still one JSON object.
- `git diff` shows only that one `_README` string changed, with its `{{scriptsDirAbs}}` tokens untouched.
- The entry names no adopter's value and no path of this machine (the self-containment gate).
