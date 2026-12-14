### 1. A machine path written as a `file://` URL is committed unchanged

**Site:** `devscene-flow-host/src/devscene_flow_host/host/machine_paths.py` → `_URL_OR_PATH` (`rf"://{_PATH_CHARACTERS}|`) and `_scrub` (`if found.startswith(":")`). The docstring line that excludes the case is in the same file: "A `file://` URL, which `scrub_absolute_paths` leaves alone as it does every URL."
**Class:** Wrong behaviour
**Failure:** If the run driver records an observation whose text holds `file:///opt/homebrew/lib/cli.js:12:3`, then `Observations` writes and commits that absolute path from the machine unchanged.

**Problem.** The task prompt requires, with no exception: "No committed observation contains a path from the machine that ran it." `scrub_absolute_paths` removes absolute paths that lie under none of the three known roots, but its first alternative consumes every URL whole, `file://` ones included. A path under the worktree, the main checkout or the home directory is still rewritten, because the needles run first. Any other location, such as an install prefix or a temporary directory, survives.

The text that reaches an entry is not all the driver's own. A failed session's reason quotes the agent CLI's result text (`host/session_stream.py` → `judge_session`), and the plan writer's `corpus_staleness` items are agent text. Node prints ES-module stack frames as `file:///…` URLs.

Confirmed by a probe, `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/<name>.py`, that passed text through `rewrite_machine_paths` and then `scrub_absolute_paths`, the two calls `Observations._rewritten` makes:

- `at file:///opt/homebrew/lib/node_modules/x/cli.js:12:3` came back unchanged.
- `at (/opt/homebrew/lib/x/cli.js:12:3)` became `at (cli.js:12:3 (machine path))`.

The probe called the two functions directly. No real session was made to fail with such a text.

**Fix.** Match a `file://` URL before the general URL alternative, and scrub its path as any other absolute path.

1. In `machine_paths.py`, replace `_URL_OR_PATH` and the comment above it:

   ```python
   _FILE_SCHEME: Final = "file://"
   # A URL alternative consumes the whole URL, so a path in its query is left alone with it. A
   # `file://` URL is matched first, because its path is this machine's.
   _URL_OR_PATH: Final = re.compile(
       rf"(?<![A-Za-z]){_FILE_SCHEME}{_PATH_CHARACTERS}|://{_PATH_CHARACTERS}"
       rf"|(?<![^\r\n{re.escape(_PATH_OPENERS)}])/{_PATH_CHARACTERS}"
   )
   ```

2. Replace `_scrub`. The `startswith("/")` test leaves alone both an ordinary URL and a `file://` URL a needle already shortened, such as `file://~/x/cli.js`:

   ```python
   def _scrub(match: re.Match[str]) -> str:
       found = match.group()
       path = found.removeprefix(_FILE_SCHEME)
       segments = [segment for segment in path.split("/") if segment]
       if not path.startswith("/") or len(segments) < 2:
           return found
       return f"{segments[-1]} {MACHINE_PATH_LABEL}"
   ```

3. In the module docstring, change "and a URL are left alone" to "and a URL other than a `file://` one are left alone", add that a `file://` URL's path is scrubbed as any other, and delete the "Deliberately not covered" line about `file://`.
4. In `devscene-flow-host/tests/test_machine_paths.py`, add these cases to the parameters of `test_only_an_absolute_path_of_two_or_more_segments_is_scrubbed`, and change "a single segment and a URL alone" in the header to "a single segment and any URL but a `file://` one alone":

   ```python
   ("at file:///opt/x/cli.js:12:3", "at cli.js:12:3 (machine path)"),
   ("(file:///opt/x/cli.js)", "(cli.js (machine path))"),
   ("file://~/x/cli.js and file://src/a.py", "file://~/x/cli.js and file://src/a.py"),
   ("profile://x/y/z", "profile://x/y/z"),
   ```

The same probe route showed the replacement giving these results, with the suite's existing URL, single-segment and relative-path cases it was given unchanged.

Run `bash scripts/python-service.sh --package devscene-flow-host test tests/test_machine_paths.py`.

**Deviations from plan:**

- Step 3 deletes the "Deliberately not covered" line about `file://`. It was replaced instead: the fix as specified leaves a `file://` URL that names a host, such as `file://localhost/…`, unchanged, because its path does not start with `/`, and the docstring now says so.
