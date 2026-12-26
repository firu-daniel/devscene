### Task 3 — Name the user's changes the docs phase would touch

**Goal:** One function names the uncommitted paths that the docs phase would put back or commit and that the run did not make: in the target list, the documents, the needs-review register and the review folders.

**Depends on:** Task 2, whose `run_made_list(head, disk, *, branch, docs_root, run, record) -> bool` (`host/docs_list_changes.py`) says whether the list on disk is the run's own.

**Where this task stops.** It reads and answers. Task 4 decides at which step which answer stops the run. `host/users_changes.py` → `users_changes` does the same for a docs catalog run over its checklist, and keeps its behaviour; share a helper with it where the rule is the same.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_phase_changes.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/users_changes.py` (only to share helpers)
- `devscene-flow-host/tests/test_docs_phase_changes.py` (new)

**Work:**

- [ ] `docs_phase_changes(repo_root, state_dir, branch, *, run) -> DocsPhaseChanges`, a frozen dataclass of three sorted tuples of repo-relative paths, `target_list`, `documents` and `records`. A change is a path of `uncommitted_changes`, less `stored_as_committed`. All three are empty when `HEAD`'s list does not parse or holds an empty survey of `run`: the phase then touches none of these files. Without a section of targets for `run` on disk, `documents` and `records` are empty.
- [ ] `target_list`: the list, unless `run_made_list` holds. A list deleted on disk is the user's change.
- [ ] `documents`: the document of every target that is open on disk, or `[x]` on disk and not at `HEAD`, where its path is under `docs.root`; and `<docs.root>/INDEX.md` while it is a file and the section has no entry for it. A changed one is the run's only when the docs progress record names its path and either `agent_out` is set or the record's digest is the document's.
- [ ] `records`:
  - `needs_review.md` is the run's when it is `HEAD`'s bytes followed only by lines that open as the four entry templates of `host/docs_files.py` do, with this branch and a slug of the section. This also covers the lines a refused commit left behind. Put the test of one line beside the templates.
  - A changed file in the review folder of a target of the section is the run's when the record names that target, or when the target is no longer open, `HEAD` does not hold the file and its name is `review_<n>.md`.
- [ ] The docstring lists what cannot be told apart, for the documentation: Task 2's three cases (an edit of the run's own section before its first commit, an entry set to `[-]` by hand with a cause, a tick set by hand on the target whose record is past `open`), each with what happens to it as the docstring of `host/docs_list_changes.py` says; a version of any file the phase puts back or commits (the target list, a target's document, the `INDEX`, `needs_review.md`, a file in a target's review folder) that is only staged, while the disk is as at `HEAD`, both lacking the file included, or holds the run's own text, which is not seen because only the disk is compared with `HEAD`: the run unstages a document or the `INDEX` when it starts on it, and replaces the staged version of the list, the register or a review file with what the disk holds at its next commit that names the file, or unstages it when that commit is refused or the list is put back; an edit of a document while its writer is out, or after an interrupted writer left it half done; a line added to `needs_review.md` in the run's own form; a file named `review_<n>.md` added to the folder of a target that is done, or any edit in the folder of the target being worked on.

**Verification:**

- `test_docs_phase_changes.py`, over a planted repository, one case per rule and per answer: a draft at an open target's path, untracked and tracked; a document edited after its review passed; one edited between its tick and its commit; an `INDEX` edited before any document is written; a half-written document with `agent_out`; a register line of the user's, and one the run left; a user's note in a review folder; a review file left by a refused commit.
- An edited file the phase does not touch is named nowhere: a source file, a document no target names, the review folder of a slug outside the section, the run summary.
- A box ticked by hand while the record of its target is at `open` names the list in `target_list`.
- Each of the target list, a target's document, the `INDEX`, `needs_review.md` and a review file of a target, staged with another text while the disk holds `HEAD`'s, is named nowhere, as the docstring says. So is a new document, and a new review file, that is staged and then deleted from the disk, at a path `HEAD` does not hold.
- A headless leftover names nothing: the files on disk after `save` wrote the list and before its commit, and after `close` had its commit refused twice.

**Deviations from plan:**

- The plan names three of Task 2's cases that cannot be told apart. The docstring of `host/docs_list_changes.py` lists a fourth, an entry added by hand exactly as the run adds the index or a missed document, so the docstring of `host/docs_phase_changes.py` lists it too, with what happens to it.
- `host/docs_files.py` is changed although the targets do not list it: the Work asks for the test of one register line beside the templates, which are read there (`opens_as_entry`).
- **Assumption:** "the record names that target" compares the slug and the path and not the `surveyed` commit, so a target taken over from an earlier section keeps its own review files; reversible, one comparison in `_is_users_review_file`.
- **Assumption:** a `review_<n>.md` in a subfolder of a review folder is the user's, since the run writes none there; reversible, one condition in `_is_users_review_file`.
