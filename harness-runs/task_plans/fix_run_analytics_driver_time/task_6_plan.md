### Task 6 — Describe the new figures in the branch-status digest

**Goal:** Have `/devscene:branch-status` print the same wall time and slowest sub-agent as the JSON record and the Markdown report, and describe what each figure now means.

**Depends on:** Tasks 4 and 5, which set these fields of `run-analytics.json` → `.run`:

- `wall_ms`: from the run's start to its completion, less the time it was parked or paused and the time between a completed run and a later fix round;
- `no_session_ms` (new): the part of `wall_ms` in which no session was open, such as gate rounds and function nodes; absent from a record written before it existed. `wall_ms = active_ms + idle_ms + no_session_ms`;
- `slowest_subagent`: `{type, description, duration_ms, session}` or `null`, now the longest of the agents dispatched inside a session and the agents the run driver started as sessions of their own. For the second kind, `type` is `<seq>-<node>` and `description` is `agent started by the run driver`.

The record's `schema` is still `4`, so the list of schemas the digest accepts does not change.

### Targets

- `plugin/commands/branch-status.md`

**Work:**

- [x] Step 4, **Run analytics**, the `Time:` line: add ` · no session open <h>h<mm>m` after the idle figure, from `no_session_ms`, and leave that part out when the field is absent. State in one clause what `wall_ms` counts and what it leaves out.
- [x] The same item, the `Slowest sub-agent:` line: keep its format and its `none` form, and state in one clause that the field covers both kinds of agent.
- [x] Keep both figures read from `.run`, never derived from `.sessions` or `work_intervals`. Add only the words the new behaviour needs.

**Verification:**

- Each field named in the two lines exists under that name in the field list of `cli/templates/scripts/lib/run-analytics-report.jq`'s header, and the stated meaning of `wall_ms` matches that header's `RUN TIME`.
- `git grep -n 'no_session_ms\|slowest_subagent' -- plugin` shows hits in `plugin/commands/branch-status.md` only.
- The file's frontmatter, headings and the other digest lines are unchanged in the diff.

**Deviations from plan:**

- **Assumption:** the `no session open` part is also left out when `no_session_ms` is `null`, not only when it is absent. The header's `RUN TIME` gives `null` when the sessions give no wall, and there is then no figure to print. Reversible: one word in the `Time:` line.
