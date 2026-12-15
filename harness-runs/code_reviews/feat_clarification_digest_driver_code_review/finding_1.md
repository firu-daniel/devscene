### 1. The digest keeps a machine path that follows Markdown emphasis, `@`, a curly quote or a compiler flag

**File:** `devscene-flow-host/src/devscene_flow_host/host/machine_paths.py` (`scrub_absolute_paths`, `_URL_OR_PATH`) — "def scrub_absolute_paths(text: str, *, roots: Collection[str] | None = None) -> str:"
**Class:** Wrong behaviour
**Failure:** If the run driver's `write_clarification_digest` digests a question or answer holding `**/private/tmp/run-1/out.log**`, then the committed digest holds that path of the machine unchanged.

The task prompt's Done-when says *"No digest the driver commits contains a path from the machine that ran it."* `ClarificationDigestFunctions._cleaner` (`host/clarification_digest_step.py`) gets there in two steps. `rewrite_machine_paths` takes out the worktree, the main checkout and the home directory wherever they stand. Every other absolute path is left to `scrub_absolute_paths`, whose `_URL_OR_PATH` sees a path only at the start of a line or after a `_PATH_OPENERS` character. That set has no `*`, `_`, `@` or curly quote, and no case for a path attached to a flag.

That was enough while the function saw only text the driver wrote itself. This branch applies it to Markdown written by agents and operators, where a bold path is ordinary. A probe over the real functions, with `roots` the names under `/` on macOS, gave:

| Text | Result |
|---|---|
| `` `/private/tmp/run-1/out.log` `` | scrubbed |
| `**/private/tmp/run-1/out.log**` | unchanged |
| `*/private/tmp/run-1/out.log*` | unchanged |
| `_/private/tmp/run-1/out.log_` | unchanged |
| `@/private/tmp/run-1/args` | unchanged |
| `-I/opt/homebrew/include/x` | unchanged |
| `**/Users/other/Work/a.md**` (another user's home) | unchanged |

**Fix:** with `roots` given, also find a path in those shapes, and only in those. A glob (`**/bin/cli.js`, `packages/*/lib/index.js`) and an import alias (`"@/lib/utils"`) must stay unchanged even when their first name is also a directory under `/`: the rewriting of this machine's own paths is the only change allowed to quoted text. Leave the call without `roots` as it is, because the observations file uses it.

1. After `_URL_OR_PATH`, add:

   ```python
   # Quoted Markdown also puts a path after emphasis, `@`, a curly quote or a flag such as `-I`.
   # A `*` or `_` run is emphasis only where it starts a word and the same run ends a later one on
   # the line; any other is a glob, and a `*` after `/` always is.
   _EMPHASIS_END: Final = r"(?<![\s/*_])(?P=run)(?![*_])(?=[)\]}>\"'”’.,;:!?|—–]*(?:\s|$))"
   # `@/lib/utils` is an import alias, so `@` opens a path only under a name no alias uses.
   _ARGUMENT_FILE_ROOTS: Final = "private|tmp|var|Users"
   _QUOTED_URL_OR_PATH: Final = re.compile(
       rf"{_URL_OR_PATH.pattern}"
       r"|(?<![^\s(\[{<>|\"'“‘])(?P<run>\*{1,3}|_{1,3})"
       rf"(?=/(?:(?!\s(?P=run)/)[^\r\n])*?{_EMPHASIS_END})"
       rf"/(?:(?!{_EMPHASIS_END})[^\r\n{re.escape(_DELIMITERS)}])*"
       rf"|(?<=[“‘])/[^\r\n”’{re.escape(_DELIMITERS)}]*"
       rf"|(?<=@)/(?=(?:{_ARGUMENT_FILE_ROOTS})/){_PATH_CHARACTERS}"
       rf"|(?<=-[A-Za-z])(?<![^\r\n{re.escape(_PATH_OPENERS)}]-[A-Za-z])/{_PATH_CHARACTERS}"
   )
   ```

2. Replace `scrub_absolute_paths` with:

   ```python
   def scrub_absolute_paths(text: str, *, roots: Collection[str] | None = None) -> str:
       def scrub(match: re.Match[str]) -> str:
           found = match.group()
           run = match.groupdict().get("run") or ""
           path = found.removeprefix(run).removeprefix(_FILE_SCHEME)
           segments = [segment for segment in path.split("/") if segment]
           if not path.startswith("/") or len(segments) < 2:
               return found
           if roots is not None and segments[0] not in roots:
               return found
           return f"{run}{segments[-1]} {MACHINE_PATH_LABEL}"

       pattern = _URL_OR_PATH if roots is None else _QUOTED_URL_OR_PATH
       return pattern.sub(scrub, text)
   ```

   If Finding 2 has already landed, keep its `_DEVICE_FILES` check directly after the `segments[0] not in roots` check.

3. In the module docstring:
   - In the `scrub_absolute_paths` bullet, after *"only a path whose first segment is in it is scrubbed"*, state that with `roots` a path is also found after an emphasis run that closes later on the line, a curly quote, a one-letter flag such as `-I`, and an `@` followed by one of `_ARGUMENT_FILE_ROOTS`, and that a glob and an import alias are left alone.
   - Under *"Deliberately not covered"*, add these three entries:
     - With `roots`, a glob shaped exactly like emphasis, such as `"*/bin/cli*"`, or a glob ending a bold phrase, such as `**use **/bin/cli.js**`: it is scrubbed.
     - With `roots`, `@` before any other directory of this machine, such as `@/opt/x/args`: it is left alone, because `@/lib/utils` has the same shape.
     - With `roots`, a path after mixed emphasis (`**_/private/…_**`) or after any other character not named above, such as a dash (`—/private/…`): it is left alone.

4. In `devscene-flow-host/tests/test_machine_paths.py`, add two tests, wrapping any line over the package's 100-column limit:

   ```python
   _QUOTED_ROOTS = {"opt", "private", "bin", "etc", "tmp", "lib"}


   @pytest.mark.parametrize(
       ("text", "expected"),
       [
           ("**/private/tmp/r/out.log**", "**out.log (machine path)**"),
           ("*/private/tmp/r/out.log*", "*out.log (machine path)*"),
           ("_/private/tmp/r/out.log_", "_out.log (machine path)_"),
           ("see **/private/tmp/r/a.md**, then", "see **a.md (machine path)**, then"),
           ("**/private/tmp/r/a.md is gone**", "**a.md (machine path) is gone**"),
           ("@/private/tmp/r/args", "@args (machine path)"),
           ("“/private/tmp/r/a.md”", "“a.md (machine path)”"),
           ("cc -I/opt/x/include", "cc -Iinclude (machine path)"),
           ("-I/opt/homebrew/include/x", "-Ix (machine path)"),
       ],
   )
   def test_with_roots_a_path_in_quoted_markdown_is_scrubbed(text: str, expected: str) -> None:
       assert scrub_absolute_paths(text, roots=_QUOTED_ROOTS) == expected


   @pytest.mark.parametrize(
       "text",
       [
           "**/bin/cli.js",
           "packages/*/bin/cli.js",
           "src/**/etc/app.conf",
           "**/tmp/cache/*.json",
           "packages/*/lib/index.js",
           '"@/lib/utils"',
           "**/bin/cli.js and **/lib/index.js",
           "*/bin/cli-*.js",
           "**/bin/**",
           "#!/opt/x/env bash",
           "src/private/tmp/x ./private/tmp/x ~/private/tmp/x",
           "${X}/private/tmp/x",
           "https://example.com/a?p=/private/tmp/x",
       ],
   )
   def test_with_roots_a_glob_an_alias_and_a_relative_path_stay(text: str) -> None:
       assert scrub_absolute_paths(text, roots=_QUOTED_ROOTS) == text
   ```

**Probe:** `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/digest_scrub_narrow_probe.py` applied steps 1 and 2 to the module's source in memory, with and without Finding 2's check. Every case in step 4 gave the result listed, the three kinds of text in step 3's *"Deliberately not covered"* entries behaved as stated, and no probed text changed its result when `roots` was not given. The test file, the lint and the typecheck were not run with the edits.
