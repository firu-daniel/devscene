### 1. `_one_line` is a second, divergent helper under a name `observations.py` already uses

**Site:** `devscene-flow-host/src/devscene_flow_host/host/statistics_step.py` → `_one_line` (`return " ".join(text.splitlines())`), used by `StatisticsExecutor.run`, `StatisticsExecutor._not_written` and `StatisticsFunctions._not_committed`.

**Layer:** devscene-flow-host

**Rule:** `.claude/context/conventions.md` → `### Where a new responsibility goes`: *"A responsibility that already has a home does not get a second one"* and *"Before adding a copy of anything, grep for it."* That paragraph names this exact case as the cost: *"two divergent bodies had been given the same name — so a caller moved between those two files silently changed behaviour"*.

**Problem.** `devscene-flow-host/src/devscene_flow_host/host/observations.py` already has `_one_line`, with another body: `text.replace("\r", " ").replace("\n", " ")`. The new module adds a same-named function that flattens differently:

- `"a\r\nb"` is `"a  b"` in `observations.py` and `"a b"` in `statistics_step.py`.
- A trailing newline becomes a trailing space in one and is dropped in the other.
- `str.splitlines` also splits on characters such as `\x0b`, `\x0c` and ` `, which the older helper leaves alone.

`statistics_step.py` already imports `Observations` from that module and passes it the text it has just flattened, so one cause goes through both bodies. No wrong result follows today, so this is not a Must Fix.

**Fix.** Keep one helper, in `host/observations.py`:

- In `observations.py`, rename `_one_line` to `one_line`, body unchanged, and update its three uses inside `Observations.add`. The module docstring already states the rule (`\r` and `\n` become spaces). `tests/test_observations.py` pins that body, so do not change it.
- In `statistics_step.py`, delete `_one_line`, import `one_line` beside `Observations`, and use it at the three call sites.
- Run `tests/test_statistics_step.py`, editing it only to add a case: a `not_written` cause holding `\r\n` gives the same flattened text in the narrated line and in the observation's evidence.
