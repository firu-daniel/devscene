# Review plan meta-review — iteration 0

## Nice to Have
1. **The reason given for deleting two roster lines is not exact** — refers to review finding #2, step 5. File: `finding_2.md`.
   The step deletes two lines from `docs/instruction-files.md` "since neither suite names the file any more". After the fix, the header of `cli/test/main-repo-resolution-corpus.test.mjs` still names `plugin/instructions/prompt_injection_screen.md` in three dated notes ("RED ONCE (watcher-supplied)", "RED ONCE (pipeline)", "RED ONCE (sentence alone)"). The deletion itself is right: the two lines describe `inheritedRowFiles` and `OPTIONAL_CITER`, and neither names the file after the fix. This was confirmed by reading the suite and the document; no suite was run.
   **Fix:** in `finding_2.md` step 5, write "since `inheritedRowFiles` no longer names the file and `OPTIONAL_CITER` is gone" in place of "since neither suite names the file any more". The dated notes in the suite's header stay as they are.
