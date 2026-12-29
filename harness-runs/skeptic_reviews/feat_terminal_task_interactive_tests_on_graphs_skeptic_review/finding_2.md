### 2. With the shipped wrapper, the question about a failed dev server shows no output and hides the log's place

**File:** `devscene-flow-host/src/devscene_flow_host/host/dev_server.py` (`_Start._log_end`) — "return \"\\n\".join(text.splitlines()[-LOG_LINES:])"; and `devscene-flow-host/src/devscene_flow_host/host/interactive_tests_run.py` (`_Row._question`) — "log = self._clean(self._functions.start_log())"

`commands.devServer` normally holds `bash <scriptsDir>/start-dev-server.sh` (`docs/config.md`). That wrapper sends the server's output to `$TMPDIR/harness-dev-server-<port>.log` and prints two lines itself: `STARTING: … (pid …)` and `LOG: <path>`. When the server cannot start at once, it prints one line that ends in `— see <path>`.

The question about a failed start quotes the end of the wrapper's output, not of the server's. `dev_server.py`'s docstring relies on the line that names the other file. The row then passes the text through the machine-path cleaner, which removes the folder from that line. So the user is asked to clear a cause that the question neither shows nor says where to find.

`docs/cli.md`, as this branch writes it, says that "the question shows the cause and the end of the server's output". Before this branch the session read that log itself (`plugin/instructions/plan_orchestration_instructions_core.md` → `### E.0 Start the dev server`, step 2).

**Proof.** A probe passed the wrapper's lines through `machine_path_cleaner` and `not_started_park`:

```
> the server on port 3001 died

The end of its output:

> STARTING: dev-server (pid 4711)
> LOG: harness-dev-server-3001.log (machine path)
```

The wrapper's other line became `… exited immediately — see harness-dev-server-3001.log (machine path)`. Run with `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_probe.py`.

This is a Should Fix: the run asks as it should and goes on after the answer, but the question lacks what the user needs.

**Fix.** Quote the end of the file the wrapper names, after the wrapper's own lines.

- [ ] In `dev_server.py`, move the reading in `_log_end` into a module function `_file_end(path: Path) -> str`: the last `_LOG_BYTES` bytes, decoded as now, cut to the last `LOG_LINES` lines, and `""` on an `OSError`.
- [ ] Add the constant:

```python
# The two lines by which `cli/templates/scripts/start-dev-server.sh` names the server's own log.
_NAMED_LOG: Final = re.compile(r"(?:LOG: |.* — see )(/.+)")
```

- [ ] Let `_log_end` read the attempt's log with `_file_end`, take the last of its lines that `_NAMED_LOG` matches whole, and, when that path is a regular file with a non-empty end, return the attempt's text, a newline and that file's end. Otherwise return the attempt's text as now.
- [ ] In the module's docstring, replace the bullet under "Deliberately not covered" that opens "A server whose own output goes elsewhere" with: "A server whose own output goes to a file that no line of the shipped wrapper's form names: the question then shows the command's output alone." In `NotStarted`'s docstring, say that `log` also holds the end of the file the wrapper named.
- [ ] In `devscene-flow-host/tests/test_dev_server.py`, add one case parametrized over the two forms of the line: a command that writes `no such module` to a file of its own under `tmp_path`, prints the line naming that file and exits `1`. Assert that the `NotStarted`'s `log` ends in `no such module`.

`docs/cli.md` then needs no change.
