### Task 2 — Bring `conventions-writer.md` to the bar

**Goal:** Cut every line of `plugin/agents/conventions-writer.md` that no named reader needs: rationale, narrative about the run and about other components, and restatements of another section. Restate as a direct instruction any rule that is carried only by its argument. Every instruction, fact, edge case and quoted literal stays.

**Depends on:** Task 1, which rewrites five sentences of this file: the `<scripts_dir>` row's probe clause, the dispatch-wire sentence, the stop condition's opening, the build-output clause and the adopter-prose sentence in `## The fix dispatch`. Leave those as Task 1 left them.

**The bar you apply.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: an agent, command or instruction file carries only what its reader must do, the facts it needs to do that, and every edge case, each rule stated as a direct instruction, never the argument for it. For each line, ask: if it were deleted, which named reader would reach the wrong answer? The reader here is the dispatched conventions writer, and `conventions-reviewer.md`, which reads `## Scope`, `## The document`, `## The sweep document`, `## The fix dispatch` and `## House rules` as its contract. A sentence that settles which of two rules wins is a rule, and it stays.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every instruction, fact and edge case the writer acts on stays, reworded or not.
- **Literals stay byte-identical:** frontmatter; every heading; every dispatch key and value table; every `### Return fields` line; every `outcome` value; the wire strings `Reviewer finding not applied — ` and `Layer-writer divergence — `; `## Sweep rows` and the sweep table's header row; `Field names byte-stable.`; the `NO UNATTENDED PUSH CHANGES A WORKFLOW FILE` header literal; the bold labels the reviewer cites — **Never a census.**, **The carve-out — a claim that *is* a rule stays.**, **Never a restatement of the stack.**, **Reconciling `harvested_sources` against the code**, **The workflow-edit rule, in the document that owns `.github/workflows/`.**; the provenance-line bullet with `describing this pass only`, `at directory or area level`, `never a per-file list` and `carries no earlier pass forward`; and every `${CLAUDE_PLUGIN_ROOT}` citation and `<placeholder>` that stays.
- **Never edit** `## Minimal prose — every line carries a rule` (byte-identical in four files by decision), the `## Resolved values` lead-in paragraph, the `<app_dir>` row, or the `Where the auto-loaded `CLAUDE.md` routing table names a document this definition does not, this definition wins.` line.
- **The per-cut check.** Before you remove or reword a sentence, run from the checkout root: `git grep -n -F -e '<a distinctive substring of it>' -- plugin cli docs scripts .claude README.md ARCHITECTURE.md devscene-flow-host devscene-run-report graphscene docs-retrieval-service`. Ignore hits under `docs/work-report-research/`, a dated research record. A hit outside this file that quotes or cites the sentence means the sentence stays. A hit that carries its own copy of it means the cut is a shared-block change this plan did not foresee, so leave it out. A hit that shares only a fragment inside a different sentence does not count. Record under **Deviations from plan:** every cut the check made you leave out.
- **Tests.** No cut below removes a phrase a test pins; this was checked against `cli/test` and the Python suites. A hit in a test file means a cut this plan did not foresee: the phrase is not kept because a test pins it, and this layer cannot edit the test, so return an `outcome` of `blocker` naming the test file and the phrase.
- Make no cut that is not listed below.

### Targets

- `plugin/agents/conventions-writer.md`

**Work:**

- [ ] **`## Resolved values`.**
  - In the `<scripts_dir>` row's **Account for every omission:** sentence, cut ` — so a reader can tell a decision from a missed sweep`, so it ends `or a subject quoted as a worked example.` Keep `A subject the probe emits that no class covers belongs in the list.`
  - In the relaxation paragraph opening `**One relaxation, on a \`pass: corpus\` fix only:`, cut ` — because that sibling **is** the finding's evidence`. The next sentence, `You still resolve no value of your own from it`, follows the bold run directly.
- [ ] **`## Scope`.** Replace ``— a layer-profile change goes through `devscene config set layers`, the one writer that validates the result and takes a `.bak`.`` with ``— a layer-profile change goes through `devscene config set layers`.``
- [ ] **`## The document`.**
  - Replace ``**And never a census in `## Not determined`** — that section records what the code cannot settle, not what it settles today and unsettles tomorrow.`` with ``**And never a census in `## Not determined`.**``
  - Replace `- Write **one whole document**, never a document assembled in place, so an interrupted run lands on a document boundary.` with `- Write **one whole document**, never a document assembled in place.`
  - In the paragraph opening ``**On an `action: write` dispatch whose `document_path` names no existing file.**``, cut `This is a path a layer profile accepted during the run newly names, and nothing is on disk. ` and cut ` — the marker is a seeding artifact and this document was written rather than seeded`, so that sentence reads ``It carries **no `<!-- devscene:unfilled -->` marker**.``
- [ ] **`## The fix dispatch`.** Replace `and record every one you do not apply — that recording is a **duty, not a permission**, and it lands in both places:` with `and record every one you do not apply, in both places:`.
- [ ] **`## Output contract`.**
  - Replace `That object is your return value (not a human chat). Field names byte-stable.` with `Field names byte-stable.`
  - Replace ``The caller builds its report **from this return alone and does not re-read your document**, so every `## Not determined` line, prose/code conflict and sampling gap goes in it.`` with ``Put every `## Not determined` line, prose/code conflict and sampling gap in the return.`` Keep `Do not paste the document body.` and the fix-dispatch re-emit sentence after it.

**Verification:**

- `git diff HEAD -- plugin/agents/conventions-writer.md` changes no frontmatter line, no heading, no `### Return fields` line, no line of `## Minimal prose — every line carries a rule`, and none of the sentences Task 1 rewrote.
- For each literal in **Literals stay byte-identical** above, `git grep -n -F -e '<literal>' -- plugin/agents/conventions-writer.md` still prints a match.
- `git grep -n -F -e 'conventions-writer.md' -- plugin/agents/conventions-reviewer.md plugin/commands/analyze.md` prints the same citations as before. Every heading and bold label they name still resolves in this file.
- Against `git show HEAD:plugin/agents/conventions-writer.md`, every behaviour has a surviving statement: the dispatch values and stop condition, the write fence, the evidence and sampling rule, the census, stack, process and intent tests, the workflow-edit rule, provenance and counting, the divergence record, merge, compose-from-nothing, the two closing obligations, `## Not determined`, the sweep format, the fix pass and every return field. Name in your return any cut that removed one.
