# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **Agent text that UTF-8 cannot encode ends the drive or the phase** — `task_9_plan.md`
   A return is parsed with `json.loads` (`devscene-flow-host/src/devscene_flow_host/host/session_stream.py`), which accepts a lone surrogate such as `\ud83d`. `one_line` replaces only line breaks, and `machine_path_cleaner` changes only paths, so the kept `cause`, `summary` and `reports` still hold it. Three writes then fail:
   - the log line Task 9 asks for, because the driver's narrator opens the log as UTF-8 (`commands/run_driver.py` → `_narrator`), and the error leaves the executor;
   - the target list in Task 11's `close()`, which then answers `stopped` with the other targets open;
   - `needs_review.md` in Task 11's `save()`, which turns a written document into a refused one.

   The survey's note reporting and `host/observations.py` already replace such characters, with the comment "A lone surrogate, which a session's JSON can carry, would make the log write fail". Task 6 covers this case for a missed slug only. The verification bullet "No path through the executor raises for anything an agent returned" covers the first write alone, and no work bullet or test names the case. `harness-runs/lessons.md` asks for it: "When code deliberately produces an edge value (a lone surrogate, NaN, an oversize integer), add a case that carries it through every transport's serializer to the client".
   **Raised against:** "Flatten every kept text with `one_line` and pass it through `machine_path_cleaner`, since it ends up in committed files."
   **Must hold:** every text the executor logs or keeps in the progress record can be encoded as UTF-8, so no agent's wording can end the drive, stop the phase or keep a document from being committed.
   **Class:** Wrong behaviour
   **Failure:** If `docs-writer` returns a `blocker` whose text holds a lone surrogate, then the running driver raises `UnicodeEncodeError` at the failure's log line, or at the list write in `close()`, so the target is not closed with its cause and the next target is not written.
   **Fix:** In `task_9_plan.md`, extend the flattening bullet: every text taken from an agent's return is also made encodable, as `host/docs_survey_dispatch.py` → `_report_notes` does with `encode("utf-8", errors="replace")`, before it is logged or put in `cause`, `summary`, `missed` or `reports`. Add cases to `test_docs_documents_dispatch.py`: a `blocker`, a `FAIL` summary and a writer's note that each hold a lone surrogate, with the record's text encodable and the log line written.

## Should Fix
1. **A committed cause can name a path of this machine** — `task_11_plan.md`
   Task 9 cleans only text from agents. The causes Task 10 and Task 11 write themselves come from exceptions: an `OSError` from writing the list or `needs_review.md` quotes the absolute path, and the wrapper's own refusals can quote the main checkout (`refusing to commit: cannot resolve '<main>/devscene.config.json'`). `close()` writes that cause into the committed target list. Pass every cause through `machine_path_cleaner` before it is written to the list.
2. **The scope register misses a document that states where a commit subject comes from** — story index, `## Scope register`
   No derivation entry reaches `docs/sandbox-record.md` (**The trailer rests on the commit point.**). It says every `--artifact` commit's subject is built "from the plan and its artifact table", and Task 1 makes `docs-document` take its subject from the document's first heading. No step there fails. A wider second entry that reaches it: `git grep -lE "docs-targets|docs_targets|DOCS_TARGETS|needs_review\.md|artifact table" -- '*.md' '*.txt' ':!harness-runs' ':!examples'`. Each further file it prints needs a row.
3. **The constructor of `DocsDocumentCommits` is stated on neither side** — `task_11_plan.md`, `task_12_plan.md`
   Task 12 writes `DocsDocumentCommits(...)` and "Follow the landed names where they differ", and Task 11 does not list the arguments. Task 10 states its own in full; Task 11 should do the same, and Task 12 should restate them.

## Nice to Have
1. `task_10_plan.md`: case 3 names `put_back` before the path check. State the check first, so a path outside `docs.root` is never restored or deleted.
