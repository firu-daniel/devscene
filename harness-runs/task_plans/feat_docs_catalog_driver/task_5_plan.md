### Task 5 — Tick a checklist entry and undo a tick no commit holds

**Goal:** Change one entry's box in the checklist, and turn back every tick that was never committed, so that no later commit lands a tick without its document.

**Depends on:** Task 4, which gives `records/docs_checklist.py` → `checklist_entries(text)`, each `ChecklistEntry` with `line`, `ticked`, `text` and `digest` (the digest ignores the box), and `records/branch_artifacts.py` → `DOCS_CHECKLIST`.

**Why it is needed.** A driver killed between the tick and the commit leaves the checklist ticked on disk. The start of the next launch commits an edited checklist that passes the screen, so it would commit that tick alone. Task 12 therefore calls `reopen_uncommitted_ticks` before the start.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/catalog_ticks.py` (new)
- `devscene-flow-host/tests/test_catalog_ticks.py` (new)

**Work:**

- [ ] Add `with_box(text, entry, *, ticked) -> str`. It changes the box on `entry.line` alone and keeps every other byte, line endings included. A line that no longer holds an entry with that digest is a `ValueError`.
- [ ] Add `reopen_uncommitted_ticks(repo_root, state_dir, branch) -> tuple[str, ...]`. It reads the checklist on disk and at `HEAD` (`records/git_tracked.py` → `committed_text`). Each entry ticked on disk that `HEAD`'s checklist does not hold ticked, matched by digest, is opened again. Every other edit stays. It writes once, through `replace_file`, only when something changed, and returns the box lines it opened.
- [ ] Where two entries have the same digest, count them: no more of them stay ticked on disk than are ticked at `HEAD`, the first ones keeping their tick.
- [ ] With no checklist on disk, or none at `HEAD`, do nothing and return `()`: the first is the start's fault to report, and with the second no commit says which ticks a person gave.
- [ ] Test each rule: a tick left by a killed drive, an edit beside it kept, committed ticks untouched, a second call that changes nothing, equal entries, a CRLF file, and both missing files.

**Verification:**

- `devscene-flow-host/tests/test_catalog_ticks.py` passes over real git repositories under `tmp_path`.
- After `reopen_uncommitted_ticks`, no entry is ticked on disk that is open at `HEAD`.
