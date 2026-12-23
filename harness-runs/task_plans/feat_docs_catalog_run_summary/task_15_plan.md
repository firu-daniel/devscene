### Task 15 — Have the engine session write, commit and show the section

**Goal:** Have the engine session of a docs catalog run that does not take the driver, a run typed in a terminal included, end by writing the section through the script, committing and pushing it, and closing with it.

**Depends on:** Task 5, whose verb is `run-summary.sh write-docs <branch>`: exit `0` prints `written: <path>` or `unchanged: <path>` and then the section; a non-zero exit prints one `run-summary: <cause>` line on stderr and writes nothing, as it does while an entry is open. The same script's `put-back <branch>` returns a summary that could not be committed to what `HEAD` holds.

**Background for the implementer, not text for the file.** The script reads the registers from the commits that carry the checklist and lists each line the run added, so a register entry must be one line. The driver cuts its prompts from this file's dispatch blocks (`devscene-flow-host/tests/test_catalog_dispatch.py`), so those blocks and their headings must not change. The model for the new section is `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Override M — the round's section of the run summary (autonomous fork only)`.

### Targets

- `plugin/instructions/docs_orchestration_instructions_autonomous.md`

**Work:**

- [ ] Add `## The run's section of the run summary`, after `` ## Final entry — `INDEX` ``, run once no entry is open. In order: the dispatch-additions record step where a block is owed; `bash <scripts_dir>/run-summary.sh write-docs <branch>` as one plain foreground command; on exit `0`, `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact run-summary --push`, alone, repeated once on exit 4; on any other exit but 0 or 3, log the `error:` line, then run `put-back`. No exit stops the flow, asks a question or changes the outcome.
- [ ] `## Resume`: with no open entry left, go to that section. It adds the section when the branch has none, and `unchanged` means it was there already.
- [ ] `## Hard boundary` → **Done summary**: the closing message is the section the script printed, verbatim, followed only by what this session alone saw: a section commit that did not land, a failed dispatch-additions step, a push that failed. When `write-docs` exits non-zero, the closing message is today's list, after one line quoting the `run-summary: <cause>` line. Keep the dispatch-additions disclosure line in that fallback.
- [ ] `## Per-entry loop`, steps 1 to 3: every line added to `needs_review.md` is one line, `` - `<slug>` on `<branch>` · <cause> ``, its findings file named in the cause where there is one. State the form once and have the three steps cite it.
- [ ] Step 4: each parity gap is one line starting `- ` under the entry's `## <slug>`.

**Verification:**

- The diff changes no line inside a dispatch block and no existing heading.
- Each command in the new section is one literal call with no `$`, as `## Commit mechanics (single source of truth)` requires.
- Reading the file as the engine session, each of these has one stated next step: a finished run, a resume with every box ticked, a run stopped with an entry open, a refused section commit, and a script that is not provisioned.
