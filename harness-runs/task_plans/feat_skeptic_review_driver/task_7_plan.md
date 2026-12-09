### Task 7 — The canonical block gains the clean-pass meta-reviewed generator; hold `task_skeptic_review.graph.json` to it

**Goal:** `devscene-flow-host/tests/entry_loop_graph.py` → `entry_loop_document` builds the skeptic review's shape, and `tests/test_entry_loop_graph.py` holds the shipped `cli/templates/scripts/flows/task_skeptic_review.graph.json` to it, as it holds `task_branch_review.graph.json` to the `meta_review=` variant. GraphScene has no include construct, so this generator is the one place the loop is built.

**Depends on:**
- Task 1, which ships `task_skeptic_review.graph.json`. Its shape is restated in **The variant** and **The generator inputs** below, which together produce it byte for byte; Task 1's file states the same inputs.
- Task 6, which adds `PASS_QUESTIONS_OUTCOME: Final = "pass_questions"` to `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py`. Import it from there; never retype the literal.

**The variant.** A new keyword `verdicts: bool = False`, valid only with `meta_review` (a `ValueError` otherwise, worded like the existing `meta_review needs generator` refusal). With it, the `meta_review=` variant changes in exactly these ways:
- `vocabulary.outcomes`: no `returned`; after `FAIL` come `questions` then `pass_questions`.
- `vocabulary.functions`: `flip_review_entry` (`FLIP_REVIEW_ENTRY`) sits between `commit_review` and `commit_questions`.
- `generate` and `answer` route `PASS` to `pass_flip`, `FAIL` to `meta`, `questions` to `commit_questions`, `pass_questions` to `<review_ask>` resuming at `answer`, then `blocker` and `error` to `<escalate>`, in that order. `revise` routes `PASS` and `FAIL` to `meta`, `questions` to `commit_questions`, then `blocker` and `error`; it has no `pass_questions`.
- A `pass_flip` node (`flip_review_entry`) sits after `commit_review` and before `meta_flip`: `committed` → `meta_flip`; `landed_wrong` and `error` → `<ask>` resuming at `pass_flip`.
- Everything else — `commit_questions`, `questions_push`, `commit_review`, `meta_flip`, `review_push`, the loop from `pick` to the terminal, the counters, the entries and the bindings — is the `meta_review=` variant's, unchanged. The `meta` node is the `meta_review=` variant's too, except for the one field **The meta node's cap summary** below sets.

**The meta node's cap summary.** A second new keyword, `meta_cap_summary: str | None = None`, valid only with `meta_review` (a `ValueError` otherwise, worded like `meta_review needs generator`). `_meta_generator_nodes` takes it and writes it as `nodes.meta.outcomes.FAIL.onCap.summary`; `None` writes today's literal, `"the review plan did not pass its meta-review in {cap} iterations"`, so `task_branch_review.graph.json` stays byte-identical. It is independent of `verdicts`.

**The generator inputs** that produce the shipped skeptic graph — every field of it that differs from `task_branch_review.graph.json` comes from one of these:
- `generator=("skeptic-reviewer", "[C2 · skeptic-review · iter {iteration}] → skeptic-reviewer", "instructions/plan_orchestration_instructions_core.md → ## Phase C2 — Adversarial skeptic review of the implemented branch → ### C2.1 Generate the skeptic review")` — `generate`, `answer` and `revise`'s `agent`, their heartbeats (`answer`'s derived as `[C2 · skeptic-review · answers · iter {iteration}] → skeptic-reviewer`) and `generate`'s `promptSource`;
- `meta_review=("review-plan-reviewer", "[C2 · meta-review · iter {iteration}] → review-plan-reviewer", "instructions/plan_orchestration_instructions_core.md → ## Phase C2 — Adversarial skeptic review of the implemented branch → ### C2.2 Meta-review the skeptic review")` — `meta`'s `agent`, `heartbeat` and `promptSource`;
- `meta_cap_summary="the skeptic review did not pass its meta-review in {cap} iterations"` — `meta`'s `FAIL` `onCap` `summary`;
- `verdicts=True` — **The variant**'s outcome, function and edge changes and the `pass_flip` node;
- `flow` and `description` — not generated; the equality case copies them from the file.

**Where this task stops.** The test-support generator and its test. These belong to other tasks; do not edit their files:
- the shipped graph: Task 1;
- the agreement checks over it: Task 9.

### Targets

- `devscene-flow-host/tests/entry_loop_graph.py`
- `devscene-flow-host/tests/test_entry_loop_graph.py`

**Work:**

- [ ] `entry_loop_graph.py`: add `verdicts` and `meta_cap_summary` to `entry_loop_document` and `entry_loop_graph` (passed through), implementing **The variant** and **The meta node's cap summary**. Keep the `meta_review=` variant's output byte-identical when `verdicts` is `False` and `meta_cap_summary` is `None`. Add a docstring bullet for each in the shape of the `meta_review=` one.
- [ ] `test_entry_loop_graph.py`: add `task_skeptic_review`'s `generator` and `meta_review` triples and its `meta_cap_summary` string, exactly as **The generator inputs** states them, beside `task_branch_review`'s. Add a case that the shipped file equals `entry_loop_document(review=False, already_passing_closes=False, closes_row=True, generator=…, meta_review=…, meta_cap_summary=…, verdicts=True)` with its `flow` and `description` replaced by the file's.
- [ ] Same file: a case that `verdicts=True` without `meta_review` is a `ValueError`, one that `meta_cap_summary` without `meta_review` is one too, and one that `task_branch_review.graph.json` still equals the variant with `verdicts` and `meta_cap_summary` left at their defaults. Update the file's header to name the new shipped graph.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_entry_loop_graph.py` passes.
