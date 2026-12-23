### Task 4 — Give the INDEX its own dispatch blocks in the docs loop

**Goal:** `## Final entry — ` `` `INDEX` `` in the docs loop states its three dispatches and the index's entry text as fenced blocks, so the engine session and the run driver send the same words. The facts are today's.

**Who reads the blocks.** The engine session, on a run with the driver off, fills them itself. Task 7's `CatalogPromptBuilder` cuts each block by its heading and fills its tokens, so the section heading, the four `### ` headings and the tokens below are a contract: spell them exactly. Each heading carries exactly one fenced block.

### Targets

- `plugin/instructions/docs_orchestration_instructions_autonomous.md` — the section `## Final entry — ` `` `INDEX` ``.

**Work:**

- [ ] Add `### The index entry`, with one block. Its four lines carry today's facts (a), (b) and (c), the last split in two:

  ```
  (a) Read <checklist> and every document under <docs_root>/features/ and <docs_root>/concepts/.
  (b) Write a grouped, linked map: the features by domain area, the concepts by area, every entry linking its document.
  (c) Fold in <state_dir>/docs_catalog/parity_gaps.md, where it exists, as a "<parity_vocabulary> parity gaps" section.
  (d) Fold in <state_dir>/docs_catalog/needs_review.md, where it exists, as a "Flagged for human review" section.
  ```

  State beside it: leave line (c) out unless `phases.parity` is `true`. "Where it exists" is needed because `docs-writer` returns a `blocker` for a named input it cannot read, and neither register exists on a run that recorded nothing.
- [ ] Add the three dispatch blocks:

  `### The index write dispatch`
  ```
  mode: catalog
  doc_type: concept
  doc_slug: index
  output_path: <output_path>
  doc_title: <doc_title>
  entry: <index_entry>
  ```
  `### The index review dispatch`
  ```
  mode: catalog
  doc_path: <output_path>
  entry: <index_entry>
  findings_path: <findings_path>
  iteration: <iteration>
  ```
  `### The index revision dispatch`
  ```
  mode: catalog
  doc_type: concept
  doc_slug: index
  output_path: <output_path>
  findings_file: <findings_file>
  doc_title: <doc_title>
  entry: <index_entry>
  ```
- [ ] State the tokens once: `<output_path>` is `$REPO_ROOT/<docs_root>/INDEX.md`; `<doc_title>` is `<project_name> Docs Index`; `<index_entry>` is the filled block of `### The index entry`; `<findings_path>` is `$REPO_ROOT/<state_dir>/docs_catalog/reviews/index/review_<i>.md`, and `<iteration>` that `<i>`, next-free as step 2 resolves it; `<findings_file>` is the last review's; `<checklist>` is the checklist's repo-relative path.
- [ ] Rewrite the section's prose around the blocks and keep every rule it holds: it runs when the only remaining `[ ]` entry is the `INDEX`; the returns route as step 1's and step 2's; step 3's fix cap applies; the box is flipped and the commit made as `docs: <project_name> Docs Index`, with `needs_review.md` staged too when it changed. The blocks carry no untrusted-data markers, since they quote no task data.

**Verification:**

- Each of the four headings stands under `## Final entry — ` `` `INDEX` `` with exactly one fenced block.
- `## Per-entry loop` and its three blocks are unchanged in `git diff`.
- Read the section before and after: every fact of the old dispatch field list is in a block or its token list, and the engine session's steps are the same.
- No sentence describes the driver or gives a reason: the section holds only what the session running it must do.
