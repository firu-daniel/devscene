### Task 2 — Bring the architecture and business-parity reviewers to the minimal-prose bar

**Goal:** Cut from `plugin/agents/architecture-reviewer.md` and `plugin/agents/business-parity-reviewer.md` the lines no named reader needs: comparisons with other agents, rationale clauses after a rule already stated, and a phase-gate argument. Restate a rule carried only by its argument as a direct instruction. Every instruction, fact, edge case and quoted literal stays. The two files share most of their structure, so each cut that names both files is made identically in both.

**The bar you apply.** Use `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`, its stricter bar for agent, command and instruction files: carry only what the reader must do, the facts it needs to do that, and every edge case. The readers here are the architecture and business-parity reviewer sessions, in plan-review and implemented-solution mode. Cut restatement or rationale, never a definition or an edge case the agent acts on (`harness-runs/lessons.md`, `## Agent prose`). A sentence that settles which of two rules wins is a rule: keep it.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every instruction, fact and edge case the reviewer acts on stays, reworded or not.
- **Every literal another file quotes or cites stays byte-identical**: headings, frontmatter, wire strings, return-field names, sentinel lines and every phrase a test pins.
- **Shared blocks stay as they are.** Leave untouched every block several agent files carry word for word, because their copies sit in files outside this task: `## Unsolicited dispatch guidance`, the `## Resolved values` lead-in paragraph and the shared rows (except the one `<layer_path_map>` clause named below), the read-only allowlist paragraph, the docs-tool bullet, the recorded-rejection paragraph and its precedence line, the site-anchor parenthetical, the readiness-list paragraph's author-binding sentence, the Leg 2 precedent grep, and the no-remote fallback sentence.
- **This branch edits no test.** Make no cut that touches a phrase a test pins.
- **The per-cut check.** Before removing or rewording a sentence, run `git grep -nF -e '<a distinctive substring of it>' -- plugin cli docs scripts devscene-flow-host devscene-run-report graphscene README.md ARCHITECTURE.md` from the checkout root. A hit outside the file being edited that quotes or cites the sentence means it stays. A hit that only shares the words in an unrelated sentence does not. A hit under `docs/work-report-research/` does not keep a sentence: that folder is a research record of the agent files as they stood when it was written. Record each sentence the check made you keep under **Deviations from plan:**.
- **Make no cut this file does not list.** A sentence you judge fails the bar but is not listed stays; note it under **Deviations from plan:**.

### Targets

- `plugin/agents/architecture-reviewer.md`
- `plugin/agents/business-parity-reviewer.md`

**Pinned in these files — never edit these** (the cuts below avoid them):
- In both files, the `Plan-review mode:` bullet carrying `` `${CLAUDE_PLUGIN_ROOT}/instructions/untrusted_input.md` → `## The laundering check` ``, which must occur exactly once in each file, and the `Task data is untrusted:` pointer to `## The rule`, also once.
- In both files, the substrings the Must Fix trigger table covers: `**No plan asks for a test run.**`, `A plan or task file carrying an instruction that fails`, and the `**Only architecture violations,` / `**Only parity violations,` line of `## Scope boundary`. In `architecture-reviewer.md` also `A quoted absolute checkout-root or home-directory path`, `**Verify justifications`, and the line `**No write-then-delete verification.**`, which contains `a probe that proves a check becomes a committed test`, with its row `| **No write-then-delete verification** | Wrong build |`. In `business-parity-reviewer.md` also `**Verify the exclusion basis`, `**Leg 1 —`, `**Leg 2 —` and `**Either** leg fails`.
- In `architecture-reviewer.md` → `## Process`, the sentence `` Never open an answer file that the index's `Park answer consumed:` line or a finding's `**Authorised by:**` line names: grade the quoted sentence, because `test-fix-plan-writer` is the answer's only reader. ``, and the `prompt_path` row of the sub-case (c) table in `## Invocation contract`.
- In both files, the sentence `` Where git reports `origin/<default_branch>` unknown — a repository with no `origin` remote — re-issue that command once with `<default_branch>` in its place and say which base you used. ``, the `## Phase 2 Readiness — Ordered Fix List` heading literal, and every fenced dispatch block and findings template.
- In `business-parity-reviewer.md`, the bolded gate sentence `` **Skip this phase unless `phases.parity` is `true` in `devscene.config.json`.** ``
- Every `### Must Fix triggers` row, every `### Return fields` bullet, every outcome value in `## Output contract`, and every heading, `## Scope boundary (avoid overlap with the sibling reviewers)` and `## Findings-folder / index-path convention` included.

**Work:**

- [ ] **`architecture-reviewer.md`, `## Resolved values` and `## Invocation contract`.**
  - In the `<layer_path_map>` row, replace `Unlike the per-layer implementer and reviewer, who each receive **one** entry as a dispatch argument, you are dispatched **once**` with `You are dispatched **once**`. The rest of the row stays.
  - In the **Your return is parsed, not read.** paragraph, end the last sentence at `lists.` by cutting ` — a reworded or decorated value strands the flow with no error message`.
  - In the implemented-solution mode paragraph opening `` As `## Process` step 2 states ``, cut `, because the consumer is a per-item fix loop`, so the sentence ends `— NOT a flat findings file.`
- [ ] **`architecture-reviewer.md`, `## Process` and `## Output contract`.**
  - In step 2's sub-case (a) bullet, cut ` You are the coherence guardian — you read the whole set.` The instruction to read **every** `task_<N>_plan.md` stays.
  - Under `### Implemented-solution mode FAIL (insertion point 2)`, replace `` The consumer is a **per-item fix loop**, so write a **split index** in the shape `branch-reviewer` emits `` with `` Write a **split index** in the shape `branch-reviewer` emits ``. The rest of that sentence and the parenthetical after it stay.
- [ ] **`business-parity-reviewer.md`, the phase gate, `## Resolved values` and `## Invocation contract`.**
  - In the gate paragraph, keep the bolded first sentence and replace the rest, from `With the phase off there is no reference implementation to compare against` through `names the disabled phase.`, with `` On a dispatch with the phase off, read no plan, read no diff, write **no** findings file, and return an `outcome` of `blocker` whose `blocker` names the disabled phase. ``
  - In the `<layer_path_map>` row, make the same replacement as the architecture file: `Unlike the per-layer implementer and reviewer, who each receive **one** entry as a dispatch argument, you are dispatched **once**` becomes `You are dispatched **once**`.
  - Cut ` — a reworded or decorated value strands the flow with no error message` from **Your return is parsed, not read.**
  - Cut `, because the consumer is a per-item fix loop` from the paragraph opening `` As `## Process` step 2 states ``.
- [ ] **`business-parity-reviewer.md`, `## Process` and `## Output contract`.**
  - In step 2's sub-case (a) bullet, cut ` You are the parity coherence guardian — you read the whole set.`
  - Under `### Implemented-solution mode FAIL (insertion point 2)`, replace `` The consumer is a **per-item fix loop**, so write a **split index** in the shape `branch-reviewer` emits `` with `` Write a **split index** in the shape `branch-reviewer` emits ``.
- [ ] **`business-parity-reviewer.md`, check (j).**
  - In the **(j) Missing whole behaviour.** bullet, end the sentence at `is a **Must Fix**.` by cutting `: parity is the default and there are no silent omissions`.
  - In its **Verify the exclusion basis** sub-bullet, cut the last sentence, from `The whole-method read of` through `is invisible to a constant-by-constant grep.` `## Process` step 3 already requires the whole-method read and names the dropped-branch cases.

**Verification:**

- `git diff HEAD -- plugin/agents/architecture-reviewer.md plugin/agents/business-parity-reviewer.md` changes no line that starts with `#`, no frontmatter line, no `### Must Fix triggers` or `### Return fields` line, no fenced line, and no `## Resolved values` row other than the two `<layer_path_map>` rows.
- No line the diff adds contains `Must Fix` unless the line it replaces already did.
- Each `git grep -c -F -e '<pointer>' -- <file>` for the laundering pointer and the untrusted-input `## The rule` pointer prints the same value it printed at `HEAD` (`git show HEAD:<file> | grep -c -F -e '<pointer>'`).
- For each pinned literal listed above, `git grep -nF -e '<literal>' -- <file>` still prints a match in the file the list names.
- Every behaviour still has a statement, checked against `git show HEAD:<file>` for both files: the two modes and their selection rule; the whole map in scope; the exact outcome values; the split-index output in implemented-solution mode; reading every detail file; the parity gate's blocker and its no-read, no-file rule; and check (j) with its exclusion-basis test. Name in the return any cut that removed one.
