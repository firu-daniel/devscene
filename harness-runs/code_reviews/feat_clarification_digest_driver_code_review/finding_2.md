### 2. `/dev/null` in a quoted command is rewritten as a machine path

**File:** `devscene-flow-host/src/devscene_flow_host/host/machine_paths.py` (`scrub_absolute_paths`) — "if roots is not None and segments[0] not in roots:"

`dev` is a name directly under `/` on every machine the driver runs on, so `roots` contains it and a device file in quoted text counts as a path of this machine. A probe over the real functions gave:

- `run it with 2>/dev/null` becomes `run it with 2>null (machine path)`
- `cmd > /dev/null 2>&1` becomes `cmd > null (machine path) 2>&1`

The digest is the copy of the operator's ruling that survives the run, and the only change allowed to its text is the rewriting of this machine's own paths. `/dev/null` names no location on this machine, and it is common in the commands questions and answers quote. The recorded command no longer does what the operator wrote.

This is a Should Fix and not a Must Fix because the prompt takes the observations file's rewriting as its model, and that rewriting scrubs `/dev/null` too. The accepted loss the module docstring records covers only a project route that shares a name with a directory, such as `/home/feed`.

**Fix:** leave the standard device files alone when `roots` is given. The call without `roots` stays as it is.

1. Beside the module's other constants, add:

   ```python
   # The same on every machine, so quoting one names no location on this one.
   _DEVICE_FILES: Final = frozenset(
       {"/dev/null", "/dev/stdin", "/dev/stdout", "/dev/stderr", "/dev/tty"}
   )
   ```

2. In `scrub_absolute_paths`'s inner `scrub`, directly after the `segments[0] not in roots` check, add:

   ```python
   if roots is not None and path.rstrip("*_.”’") in _DEVICE_FILES:
       return found
   ```

   This holds whether or not Finding 1 has landed.

3. In the module docstring's `scrub_absolute_paths` bullet, add that with `roots` the files of `_DEVICE_FILES` are left alone.

4. In `devscene-flow-host/tests/test_machine_paths.py`, add a test:

   ```python
   @pytest.mark.parametrize(
       "text", ["run it with 2>/dev/null", "cmd > /dev/null 2>&1", "It goes to /dev/stderr."]
   )
   def test_with_roots_a_standard_device_file_stays(text: str) -> None:
       assert scrub_absolute_paths(text, roots={"dev"}) == text


   def test_with_roots_any_other_path_under_dev_is_scrubbed() -> None:
       assert scrub_absolute_paths("at /dev/shm/run/x", roots={"dev"}) == "at x (machine path)"
   ```

**Deviations from plan:**

- The stripped trailing characters are `_DEVICE_FILE_TRAILERS`, the finding's `*_.”’` and also `:?!&|`. With the finding's set, `Should it go to /dev/null?`, `sh: /dev/tty: …` and `cmd >/dev/null&` were still rewritten, because none of those characters ends a path. The tests add those cases, an emphasised one, and one pinning the call without `roots`.
