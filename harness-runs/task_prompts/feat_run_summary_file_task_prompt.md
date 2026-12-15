## Goal

Add a per-branch run summary file with a fixed structure, built by a script from the run's artifacts, and make the task engine's Done summary write it and commit it on the branch.

Today the Done summary is prose that ends up only in the log of whichever session wrote it. Runs word it and order it differently, and the actions a run leaves for the maintainer are scattered: the story index's manual setup, the closing prose, the observations file. Corpus staleness gets lost too. When planning ran in another session, the closing session can only say it does not know, and the last five runs have all said so.

## Decided

- The file is `<state_dir>/run_summaries/<branch>.md`, one per branch. Each run appends its own section, and a section that has been written is never rewritten. This branch writes the task run's section only.
- A script writes the file, and no agent does. An agent that has something for the file reports it as a field in its return. This replaces the earlier decision for this file that agents append their own entries. It was changed on 2026-12-01 for the whole graph-navigation program: a script writes what agents report.
- Every line in the file comes from an artifact, a command or an agent's return. Where a source cannot be reached, the line says so and does not fall back on "none".
- A task run's section holds, in this order:
  - **Outcome:** ready for review, or not complete with the unresolved ledger entries named; then the branch's commits ahead of the default branch's remote-tracking ref, and how many are not on the remote.
  - **Phases:** one line each for tasks (done of total, with story points), the business-parity review, the architecture review, the branch review (the attempt it converged on), the review fixes, the skeptic review, QA, Run gates, docs, branch statistics, improvement observations and the clarification digest. Each line uses the outcome forms today's Done summary distinguishes: findings fixed, passed clean, not enabled, seeded skipped, nothing to write, failed with its cause.
  - **To check in your review:** every `**Assumption:**` line in the per-task files, by task; the dispositioned units with their causes; the dispatch-additions disclosure, including its `none` form.
  - **Owed before branch merge:** the story index's manual setup; running `/devscene:branch-qa-test <branch>` from a terminal when QA was skipped because the run was headless and `phases.qa` is on; the dispositioned units to settle; unpushed commits.
  - **Owed after branch merge:** corpus staleness. A `stale-rule` entry names its document and the restatement it owes; an `undescribed-layer` entry names its directory and the supervised step it owes.
- Corpus staleness has three states that the file keeps apart: entries, "none reported" (the plan writer returned none) and "not reported" (no plan writer return reached the record). This holds whichever session or driver ran planning.
- `branch-reviewer` and `skeptic-reviewer` report a conventions document that the branch has made stale as a `corpus_staleness` return entry. They use the plan writer's two types and its wording, and never raise it as a question, so it never parks a run. This was decided on 2026-12-08. The bar stays "the branch's work falsifies a rule the document states". It applies on the driver's review rows as well as in the engine session.
- Duplicate staleness entries are accepted. A reviewer may report a rule the plan writer already reported, and neither reads the other's entries.
- The engine session's Done summary is the section the script writes. The session adds only what it witnessed itself and the script cannot read: the gate runs it saw go uncollected, and the dev-server teardown.

## Constraints

- Nothing needs to support a run already in progress when this merges.

## Not this branch's work

- Moving the completion check, the `D` flip and the Done summary onto the run driver, the launch with no engine session after it, and the watcher's notification naming the file. That is the next item of the graph-navigation program.
- `/devscene:branch-status` reading the owed sections, and a remote job's completion comment carrying or linking the file.
- The user-review engine's and the docs engine's sections.
- A free observations field in every agent's return (the program's *Agents report observations in their returns* item).
- Rewriting Done summaries already in run logs.

## Done when

Shown by tests on this branch, with stubbed agents:

- A task run's Done summary leaves the file committed on the branch with one task-run section in the structure above, and a second write for the same run adds nothing.
- A file that already holds sections keeps them byte for byte when a new section is appended.
- Each phase line shows the outcome form that matches the ledger and the artifacts, including seeded skips, phases that are not enabled, and the headless QA skip.
- Every `**Assumption:**` line of the per-task files appears under its task, and a run with none says none.
- Corpus staleness reads "none reported" when the plan writer returned an empty list, "not reported" when no return reached the record, and lists the entries otherwise. All three hold when planning ran on the driver and the summary is written by an engine session.
- A `branch-reviewer` or `skeptic-reviewer` staleness entry reaches the owed-after-merge section, on the driver's review rows and in the engine session, and does not park the run.
- A source the script cannot read gives a line that says so, and the file is still written.
- No committed summary contains a path from the machine that ran it.

