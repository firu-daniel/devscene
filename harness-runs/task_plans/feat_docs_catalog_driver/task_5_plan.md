### Task 5 — Tick a checklist entry and undo a tick no commit holds

**Goal:** Change one entry's box in the checklist, and turn back every tick that was never committed, so that no later commit lands a tick without its document.

**Depends on:** Task 4, which gives `records/docs_checklist.py` → `checklist_entries(text)`, each `ChecklistEntry` with `line`, `ticked`, `text`, `digest` (which ignores the box) and `key` (the slug and path, which an edit to the rest of the entry does not change), and `records/branch_artifacts.py` → `DOCS_CHECKLIST`.

**Why it is needed.** A driver killed between the tick and the commit leaves the checklist ticked on disk. The start of the next launch commits an edited checklist that passes the screen, so it would commit that tick alone. Task 12 therefore calls `reopen_uncommitted_ticks` before the start.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/catalog_ticks.py` (new)
- `devscene-flow-host/tests/test_catalog_ticks.py` (new)

**Work:**

- [ ] Add `with_box(text, entry, *, ticked) -> str`. It changes the box on `entry.line` alone and keeps every other byte, line endings included. A line that no longer holds an entry with that digest is a `ValueError`.
- [ ] Add `reopen_uncommitted_ticks(repo_root, state_dir, branch) -> tuple[str, ...]`. It reads the checklist on disk and at `HEAD` (`records/git_tracked.py` → `committed_text`). An entry ticked on disk that no tick at `HEAD` vouches for is opened again. Every other edit stays. It writes once, through `replace_file`, only when something changed, and returns the box lines it opened.
- [ ] Each entry ticked at `HEAD` vouches for at most one entry ticked on disk: first for one with its digest, then for one with its `key` whose digest `HEAD` holds nowhere, which is an entry whose text was edited. Both passes go in checklist order. So a committed tick survives an edit to its entry's text, an edited entry that is open at `HEAD` or not there loses its tick, and of equal entries no more stay ticked than are ticked at `HEAD`.
- [ ] With no checklist on disk, or none at `HEAD`, do nothing and return `()`: the first is the start's fault to report, and with the second no commit says which ticks a person gave.
- [ ] Test each rule: a tick left by a killed drive, an edit beside it kept, committed ticks untouched, an entry ticked at `HEAD` whose title or `entry:` text was edited, which keeps its tick, an edited entry whose tick no commit holds, which loses it, two entries with one `key` of which only one is ticked at `HEAD`, a second call that changes nothing, equal entries, a CRLF file, and both missing files.

**Verification:**

- `devscene-flow-host/tests/test_catalog_ticks.py` passes over real git repositories under `tmp_path`.
- After `reopen_uncommitted_ticks`, every entry ticked on disk has its own entry ticked at `HEAD`, with the same digest or the same `key`, and no entry ticked at `HEAD` lost its tick to a text edit.

**Deviations from plan:**

- **Assumption:** the returned box lines read as they do after opening (`- [ ] …`), without blanks around them; reversible, since Task 12 only narrates them.
- **Assumption:** a checklist on disk that is not UTF-8 text is a `RecordError` worded as `committed_text` words it; reversible, since no caller exists yet.
