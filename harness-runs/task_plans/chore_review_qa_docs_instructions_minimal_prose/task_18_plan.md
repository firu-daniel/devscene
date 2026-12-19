### Task 18 — Rewrite the directory README for a person browsing it

**Goal:** The README is one paragraph, and most of it counts files and names roadmap items. Tell a person what the directory holds, how its files fit together and where to read more.

**The reader.** A person browsing `plugin/instructions/`, not an agent. A sentence stays if that person would look in the wrong place, or misread a file, without it.

### Targets

- `plugin/instructions/README.md`

**Work:**

- [ ] Keep the heading `# instructions/`. Open with one sentence: these are the instructions the `branch-*` commands and the orchestrating agents load.
- [ ] Say how the files fit together, in a short list:
  - a **core** (`*_core.md`) carries a flow, whatever the mode;
  - a **fork** adapts a core to supervised, semi-autonomous or autonomous operation and states only what the mode changes;
  - `mode_contract.md` says how the two compose;
  - the other files are single flows and shared modules that several flows point at, such as the unit loop and the pause protocol.
- [ ] Name the two files that belong to no branch flow: `mention_reading.md`, loaded by the `read-mention` command that `remote-run.sh control` runs on GitHub Actions, and `task_prompt_writing.md`, loaded by the `write-task-prompt` command before a run exists.
- [ ] Point onward, with repo-relative paths: `docs/instruction-files.md` for whoever edits one of these files, with the lists of who cites what; `plugin/agents/README.txt`, `plugin/commands/README.txt` and `plugin/hooks/README.md` for the neighbouring directories. Say that a path under `<scripts_dir>/` names a script that `npx devscene init` writes into the repository that uses the harness, so it is not found in the plugin.
- [ ] Leave out every count of files, every roadmap item and every sentence on when something landed.

**Two names the README must not use.** Do not write the file names `agent_return_contract.md` or `review_files.md`. Committed tests treat any plugin file that names one of them as a citer that must be on its list.

**Where the cut facts live.** When each part landed: `git log` and `docs/development.md` → `## 6. The roadmap this tree defers to`. Nobody needs the counts.

**Verification:**

- `git grep -n -i -E 'roadmap|twenty-four|landed' -- plugin/instructions/README.md` prints nothing.
- Every path the README names exists from the checkout root.
- `git grep -n -E 'agent_return_contract\.md|review_files\.md' -- plugin/instructions/README.md` prints nothing.
