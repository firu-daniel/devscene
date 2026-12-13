### Task 17 — Resolve a review's ledger entry by its committed index only

**Goal:** The progress-ledger contract and the autonomous fork's flip points say that a review entry is resolved when its index is committed, whatever the verdict, and no longer describe a clean pass with no file.

**Depends on:** Task 5 — `plugin/instructions/review_files.md` → `## Reading a saved review`; Tasks 14 and 15 — the core commits the index on `PASS` and on `FAIL`.

**Who else reads the template.** `devscene-flow-host/src/devscene_flow_host/host/ledger_templates/task.md` is a byte-equal copy of the **Task engine** block, held by `tests/test_ledger_creation.py`; Task 29 makes the same edit there. Entry ids and the `- [ ] <id>.` form are read by scripts and must not change; only the parenthesised text does.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/plan_orchestration_instructions_autonomous.md` — `## Override G` only; Task 18 edits another section.

**Work:**

- [ ] `### 1.3 Templates`, task engine, these six lines exactly, spacing included:

  ```
  - [ ] A1.5g.  Branch parity review resolved (index committed, with or without findings)
  - [ ] A1.5f.  Parity findings fixed (findings index all [x], or listing none)
  - [ ] A2g.    Branch architecture review resolved (index committed, with or without findings)
  - [ ] A2f.    Architecture findings fixed (findings index all [x], or listing none)
  - [ ] C2g.    Skeptic review resolved (index committed, with or without findings)
  - [ ] C2f.    Skeptic findings fixed (findings index all [x], or listing none)
  ```

  `C2m` and every other line stay byte-identical: the meta-review is still not owed when C2.1 returned `PASS`.
- [ ] The prose around it — §1.2's *"the clean-pass outcome where it correctly produces none"*, the `[x]` marker's *"where the phase correctly writes no file"* and its example of a `*g` entry with two admissible outcomes, and §1.4's *"or the reviewer passed clean and wrote none"* — names the committed index as a review's one recorded outcome. In §1.4's sentence, cite `${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md` → `## Reading a saved review` for how that index is read; the module's roster lists `autonomous_pause_and_ledger.md`, so the citation is required. Keep the sentence true for phases that produce no artifact, such as a skipped QA phase.
- [ ] `## Override G`, the `A1.5g`, `A2g` and `C2g` bullets: flip after the index's commit, on either verdict. `A1.5f` / `A2f` / `C2f`: flip once no `[ ]` entry is left, which is at once when the index lists none. For `C2g` keep the question rule: a return carrying questions flips nothing, its committed index included, until the answer re-dispatch returns question-free and its index is committed. Keep the ride-on sentences for the script-driven path.
- [ ] The *"Each `*g` flip fires once …"* paragraph and **Zero-finding rounds**: rewrite the latter to its one remaining point — a review that found nothing commits an index whose readiness list has no entry, so its `*f` entry is flipped right after its `*g`, with no fix loop — by pointer to `${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md` → `## Reading a saved review`. Remove the two quoted literals *"Do not write any file when PASS"* and *"the agent wrote no file"*.
- [ ] A resume reads the ledger mark and the index's `[ ]` entries, never a file's existence: an index on disk whose `*g` is still `[ ]` is regenerated, unless an answered review question is pending for it.

**Verification:**

- `git grep -nE "no file written|wrote none|no findings index at all|writes no file, the clean|Do not write any file when PASS" -- plugin/instructions/autonomous_pause_and_ledger.md plugin/instructions/plan_orchestration_instructions_autonomous.md` returns no hit.
- `git grep -l "review_files.md" -- plugin/instructions/autonomous_pause_and_ledger.md plugin/instructions/plan_orchestration_instructions_autonomous.md` lists both files.
- The ledger block differs from its previous version in exactly the six lines above.
- The autonomous fork's workflow-park-point text is untouched.

**Deviations from plan:**

- The first `**Verification:**` grep returns one hit, not none: `plan_orchestration_instructions_autonomous.md` → `## Override J`, the **D.2 Done summary.** bullet, *"omitted entirely when this session wrote none"*. It describes the clarification digest, not a review, and sits outside `## Override G`, so it is left unchanged.
- **Assumption:** the zero-finding paragraph also names `C`, flipped right after `Bm`, because the rewritten text would otherwise drop the old paragraph's Phase B case — reversible, one clause of prose.
