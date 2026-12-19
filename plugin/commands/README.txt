commands/ — the harness's slash commands
========================================

This directory holds the harness's slash-command definitions — chiefly the
`branch-*` entry points a user (or the outer loop) invokes to write a branch plan, run the
per-task implement/review loop in supervised, semi-autonomous or autonomous mode,
run the end-of-branch review and its fix flow, run the documentation phase, drive
the browser-QA session, and pause, resume or report on a run.
`/devscene:analyze` is the supervised first-session command that fills the
conventions documents `init` writes as skeletons from the adopted repository's
real code.
`/devscene:read-mention` is the one command a shipped
script, rather than a person or the watcher's flow launch, runs:
`remote-run.sh control` runs it on GitHub Actions as a read-only session's first
message, to read a mention of the harness handle, and it loads
`mention_reading.md` from the instructions directory.
`/devscene:write-task-prompt` writes a task prompt for a future run and saves it
where the project keeps its prompts; it loads `task_prompt_writing.md` from the
same directory and starts no run. Each command body reaches its
instruction, sample and script assets as `${CLAUDE_PLUGIN_ROOT}/<dir>/<file>`.

Why this file is README.txt and not README.md: component discovery loads every
`.md` file in this directory as a slash command, so a `README.md` here is parsed
as a command definition and fails `claude plugin validate --strict` with
"frontmatter: No frontmatter block found".
