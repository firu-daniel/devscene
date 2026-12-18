### 4. Two recorded-failure comments name the roster's old heading

**File:** `cli/test/main-repo-resolution-corpus.test.mjs`, the file header — "entry deleted from `## Who may cite this` in the working tree only", in the paragraphs **RED ONCE (roster check)** and **RED ONCE (roster-derived expected set)**.

Both paragraphs record how the roster check was once made to fail, by deleting an entry from `## Who may cite this`. This branch moved that roster to `docs/instruction-files.md`, and the top of the same header now says so. Someone repeating either experiment from its own paragraph would look for an entry that is no longer there.

**Fix:** keep both dated records and add where the roster is today.

In **RED ONCE (roster check)**, end the paragraph with:

```
 * check failed its `deepEqual`, `plugin/commands/branch-status.md` missing from the roster. The
 * roster has since moved to `docs/instruction-files.md`.
```

In **RED ONCE (roster-derived expected set)**, end the paragraph with:

```
 * the carriers. The roster has since moved to `docs/instruction-files.md`.
```

Change no code.
