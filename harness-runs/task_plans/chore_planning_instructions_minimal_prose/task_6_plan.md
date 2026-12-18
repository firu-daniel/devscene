### Task 6 — Cut the binding-table blocks the forks share

**Goal:** Every mode fork opens its binding table with two paragraphs about how the file is built, and four of them close with one about who may put what in it. An orchestrator acts on none of that. Cut them, and the rationale in the shared `<gate_launcher>` rows, in every copy.

**Depends on:** Task 5, which edited `<app_dir>` and `<app_root>` rows of the same files.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: keep what the reader must do, the facts it needs, and every edge case.

**How to edit.** Apply the edits below and no other. Before each cut, run `git grep -n -F -e '<a distinctive part>' -- plugin cli devscene-flow-host docs`, ignoring dated records under `docs/*-research/`. Another plugin copy gets the same edit here, recorded under **Deviations from plan:**. A file quoting the text as a literal keeps it in both places, recorded the same way. A test that pins it is a `blocker` naming the test.

### Targets

Under `plugin/instructions/`:

- `plan_orchestration_instructions_autonomous.md`, `plan_orchestration_instructions_semi_autonomous.md`
- `task_plan_writing_instructions_autonomous.md`, `task_plan_writing_instructions_semi_autonomous.md`
- `user_review_fixes_instructions_autonomous.md`, `user_review_fixes_instructions_semi_autonomous.md`
- `user_review_fix_plan_writing_instructions_autonomous.md`, `user_review_fix_plan_writing_instructions.md`

And `plugin/docs/AUTONOMOUS_FLOW.md`, for one sentence.

**Work:**

- [ ] **Binding-table opening, all eight forks.** In the paragraph opening `One row per binding declared in`, cut the sentence that says the core supplies no defaults, that these values complete it, and that both read orders converge. Keep the first sentence. In the two user-review-fixes forks, also keep the sentence that the table covers the sections the core cites, and the autonomous one's sentence about `<planning_command>`. In `AUTONOMOUS_FLOW.md`, in the paragraph opening `Across the **four instruction families**`, cut the last sentence whole, from `Neither file is complete alone` to `rather than by pointer.` The sentence before it already says what the core owns and what a fork carries.
- [ ] **`**Values only.**`, all eight forks.** Cut the whole paragraph. Each long value's own row already says which subsection states it in full; check that before cutting, and add `Stated in full in … below.` to a row that does not.
- [ ] **`**Ownership.**`.** Cut the paragraph wherever it stands: `plan_orchestration_instructions_semi_autonomous.md`, `task_plan_writing_instructions_semi_autonomous.md`, `user_review_fixes_instructions_semi_autonomous.md`, `user_review_fix_plan_writing_instructions.md`.
- [ ] **`<gate_launcher>`, the two autonomous orchestration forks.** Make the row read exactly this in both:

  ```
  | `<gate_launcher>` | **By entry point** — the two the engine command's `## Two entry points, one engine` names. **Headless / watcher entry point:** `bash <MAIN_REPO>/<scripts_dir>/launch-sandboxed-gates.sh <repo_root> <gate_key>_round_<gate_round>` — `<MAIN_REPO>` and `<repo_root>` each spelled as the literal absolute path it resolves to, with no `$` anywhere in the command. **Manual / interactive entry point:** `none` — the core's G.1 issues the run form directly. Never issue the launcher here, in the main checkout or in a run copy. |
  ```

- [ ] **`<gate_launcher>`, the two semi-autonomous orchestration forks.** Make the row read exactly: `` | `<gate_launcher>` | `none` — the core's G.1 issues the run form directly. | ``

**Kept, and who needs it:**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| `One row per binding …, carrying this flow's value.` | An orchestrator that meets a `<…>` name in the core and does not know this table holds its value. |
| `<gate_launcher>` headless arm: the command, the literal spelling, no `$` | A headless orchestrator whose launcher call is refused. |
| `<gate_launcher>` manual arm: `none`, never issue the launcher | A hand-started session in a run copy, which has no per-run profile and would be refused. |

**Verification:**

- `git grep -n -F -e 'both read orders converge' -e '**Values only.**' -e '**Ownership.** This fork' -e 'writes no sandbox block' -- plugin` prints nothing.
- The two autonomous `<gate_launcher>` rows are byte-identical, and so are the two semi-autonomous ones.
- Every binding each core declares still has its row in each fork over that core.
