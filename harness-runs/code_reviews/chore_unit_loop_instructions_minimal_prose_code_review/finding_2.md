### 2. Two shared modules keep an empty `## Who may cite this` heading

**File:** `plugin/instructions/agent_return_contract.md` (`## Who may cite this`) and `plugin/instructions/main_repo_resolution.md` (`## Who may cite this`); in each it is the last line of the file.

Task 5 removed the list under each heading and kept the heading line because another document cited it. Neither reason holds any more:

- `docs/structured-agent-returns.md` was the citer of the one in `agent_return_contract.md`. Task 17 re-pointed it to `docs/instruction-files.md`, and nothing names that heading now.
- `docs/sandbox-verification.md` is the only file that names the one in `main_repo_resolution.md`. Finding 1 of this review re-points that sentence, and the readiness list puts it before this finding.

An agent that loads either file reads a heading with nothing under it, which changes nothing it does. `run_reports.md` and `probe_route.md` lost the same heading in the same task. `.claude/context/plugin.md` speaks of each module's `## Who may cite this` in general and is already owed a hand edit after the merge.

**Fix:** delete the line `## Who may cite this` and the blank line before it from both files, leaving one newline at the end of each. In `agent_return_contract.md` the last line is then the paragraph ending "Name the agent and the check that failed."; in `main_repo_resolution.md` it is item 8, **F8.** Change no other heading: `## The fallback`, `## Reading a return` and `## A return that fails the check` are cited.

Leave `## Activation` in `dispatch_discipline_instructions.md` and `### Sanctioned cross-fork anchors` in `mode_contract.md` as they are. `.claude/context/plugin.md` cites both by file and heading.
