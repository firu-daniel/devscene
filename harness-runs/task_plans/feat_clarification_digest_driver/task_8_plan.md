### Task 8 — Let the path scrub leave alone a path this machine does not have

**Goal:** Make the scrub of absolute paths usable on quoted text, where a string such as `/api/v1/users` is a route of the project and not a place on this machine.

**What exists.** `host/machine_paths.py` has two functions, applied in this order by `host/observations.py`. `rewrite_machine_paths` shortens the paths under the worktree, the main checkout and the home directory. `scrub_absolute_paths` then replaces every other absolute path of two or more segments by its last segment and `(machine path)`. The digest must quote text unchanged except for this machine's own paths, so the second one is too broad for it as it stands.

**Where this task stops.** The observations file keeps today's behaviour: its calls pass nothing new. Task 10 makes the digest's calls.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/machine_paths.py`
- `devscene-flow-host/tests/test_machine_paths.py`

**Work:**

- [ ] **The parameter.** `scrub_absolute_paths(text: str, *, roots: Collection[str] | None = None) -> str`. With `roots`, only a path whose first segment is in it is scrubbed, a `file://` URL's path included. With `None`, every path is, as now. `roots` is the caller's list of the names directly under `/`, so the function still does no I/O.
- [ ] **The docstring.** Add the rule, and why quoted text needs it. The sentence that the function is only for text the driver wrote itself now also admits text the driver quotes into the digest, and still excludes text an earlier writer put in a file. Under *"Deliberately not covered"*, name a project route whose first segment is also a directory of this machine, such as `/home/feed`: it is scrubbed.
- [ ] **The tests.** With `roots={"opt", "private"}`: `/opt/x/cli.js` and `file:///opt/x/cli.js` are scrubbed, `/api/v1/users` stays, and a path already shortened by the first function stays. Without `roots`, `/api/v1/users` is scrubbed, as today.

**Verification:**

- `tests/test_machine_paths.py` passes, its existing cases unedited.
- `git diff --name-only` does not list `devscene-flow-host/src/devscene_flow_host/host/observations.py`.
