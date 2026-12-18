### Task 17 — Bring the autonomous orchestration fork's Overrides I to L and commit-point list to the bar

**Goal:** Override I explains at length how its inputs are named, and the commit-point list restates 21 commits that their own overrides already specify. Keep what this session does and the one list of points. Cut the rest.

**Depends on:** Task 16, which owns the file above Override I.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: keep what the reader must do, the facts it needs, and every edge case.

**How to edit.** Apply the edits below and no other. Before each cut, run `git grep -n -F -e '<a distinctive part>' -- plugin cli devscene-flow-host devscene-run-report docs .claude`, ignoring dated records under `docs/*-research/`. The known copies are under **Targets**; a further plugin copy gets the same edit here too, recorded under **Deviations from plan:**. A file quoting the text as a literal keeps it in both places, recorded the same way. A test that pins it is a `blocker` naming the test.

**Literals that stay byte-identical:** every heading, Override K's and the clean-tree section's included, because other files cite them; every command in Override L; the label **The reviewers' reports.**; `--flip Do`, `--flip Dc`; the two `📋` bullet forms.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md`, from `## Override I` to the end
- **FA** `plugin/instructions/user_review_fixes_instructions_autonomous.md`: Overrides I and J, which repeat this file's sentences, and the closing section

**Work:**

- [ ] **Override I, what the step does.** Make the same cuts in FA, which has no `Do` entry and no corpus-staleness bullet: keep there that the step runs before `R5`, that a resumed round appends only its own entries, and that an earlier task run's dispositions are never re-derived. Here keep: skip it when `Do` is resolved; where it runs; best-effort; one write per run; skipped with `Do` flipped alone when nothing was observed and no file is tracked; corpus staleness as one entry, with what it names per type; dispositioned units as entries, with the two inputs this fork supplies; a reviewer's questions never written here; when `Do` rides the commit and when it is flipped alone; and the findings-read exception as a pointer to the module. Cut the reasons, the comparisons with other overrides, and the sentences on which document words the summary bullet.
- [ ] **Override I, what to count.** In FA, make the same cuts and keep its own roots (a) and the four after it, which round folders and which `<gate_key>` belong to this cycle, and that its per-unit reviewers are measured. Here keep the unit definition and each root by placeholder: the four plan-review folders from the planning core's paths table, with the plan's round count taken as the distinct indices across the first three; the four review indices; the two meta folders, countable only while their index has no suffix; the QA round folders; the test fix plans. Say once that roots are named by placeholder and never spelled out. Keep that the per-unit reviewer roots stay empty in this fork, so the two trip-wires that measure per-unit reviewers do not apply to them.
- [ ] **Overrides J, K and L.**
  - Override J: keep the skip when `Dc` is resolved, where it runs, best-effort, and when `Dc` rides or is flipped alone. In FA, keep where it runs, best-effort, that the digest is per branch and not per round, and that it runs before `R5`.
  - Override K, in this file only; FA's Override K is live and stays: ``Retired: the run summary of `## Override L` reports the headless QA skip.``
  - Override L: no cut beyond Task 7's. Its steps are for a session that reaches the end of the run and must commit, run, commit and report in that order; its fallback arm is for one whose summary script failed; **The reviewers' reports.** is for one that received a reviewer's return itself.
- [ ] **The clean-tree section.** Keep the heading and the invariant in the blockquote, without its parenthesis. Replace the paragraph before the list and the 21 entries with one line per commit point, in run order for the task flow and then for the user-review-fix flow. Each line gives the point and the document and heading that specify it, plus `gate` where a refusal stops the run. Before removing an entry, find each fact it states in the document it names. A fact with no other home stays on its line. Replace the closing paragraphs with: ``Every point pushes in the same call as its commit. The exception is the docs flows' free-form commits, which push with `bash <MAIN_REPO>/<scripts_dir>/push-branch.sh <repo_root>` right after. No failed push undoes a commit or is escalated.``
- [ ] **`## What this file does NOT redefine`.** Replace the bullets with ``Everything else is canonical in the core and in `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md`. Three changes apply: Override G's PAUSE check follows the STOP check, Override L replaces D.2's bullet list, and Override I may read findings files at Phase D.`` In FA: ``Everything else is canonical in the core and in the two files it cites, `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` and `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md`. Four changes apply: Override G's PAUSE check follows the STOP check, Override K replaces D.2's QA bullet when the ledger records `remote-skipped: qa`, Override L commits after QA.0, and Override I may read findings files at Phase D.``

**Who needs the commit-point list:** `autonomous_pause_and_ledger.md`, `dispatch_discipline_instructions.md` and `prompt_injection_screen.md` send their readers here. An orchestrator about to pause or launch reads it to tell whether a dirty tracked file is expected.

**Deviations from plan:**

- The `gate` mark follows the old list's own wording: only its entries 15 to 19 were called gates. A sentence above the new list sends the reader to the cited heading for what a refusal does on any other point.
- The section's opening paragraph, above the blockquote, is cut too. The plan names only the heading and the blockquote as kept, and it stated no rule.
- Kept in Override I although the plan's keep list does not name them, because the module or the core reads them from the fork: the cap's owning `## Setup`, the failed-round test (`verdict: FAIL`), the **Rework after resume** source, the exemption of corpus staleness from the rule-3 cap, and the hand-over of dispositioned units to D.2 (on Override L's fallback arm only, in the task fork).
- Facts with no other home, kept on their commit-point lines: the two `<state_dir>/run_summaries/` paths, and that a planning pause never honours a dirty tree.

**Verification:**

- `git grep -n -F -e 'omit-when-zero rule are' -e 'A baked-in literal would' -- plugin` prints nothing.
- Every literal listed above is still present.
- `git grep -n -F -e 'the clean-tree invariant' -- plugin cli/templates` shows no citation of an entry number this task removed.
- For each of the 21 old entries in `git show HEAD:plugin/instructions/plan_orchestration_instructions_autonomous.md`, the new list has its line, and the cited heading exists.
