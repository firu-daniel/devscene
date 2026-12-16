### 1. Step (4a)'s flipped-default rule now reads as covering untouched skeletons, after the cut of its "Nothing else moves" edge case

**File:** `plugin/commands/analyze.md` (`## Steps`, step 4, **(4a) The conventions documents**) — "**After an accepted `layers` proposal, the asked default flips to `skip`.**"
**Class:** Wrong action from operative text
**Failure:** If `/devscene:analyze` runs with no argument and `--apply-layers --yes`, the `layers` proposal is applied, and the document set holds an untouched skeleton the proposal did not newly name, then the session follows "every document in the set that the proposal did **not** newly name is still asked, with **`skip`** its default answer … and `--yes` takes that default with the rest" and classifies that skeleton `skip`. The skeleton is never dispatched and is left unfilled, when the untouched-skeleton rule makes it `action: write` without asking.

Task 1 cut this sentence from the flipped-default paragraph:

> Nothing else moves — an untouched skeleton is still `action: write` without asking, a `conventions` path the accepted proposal newly names is still `action: write` by the absence of a file, and outside an accepted proposal the ask keeps `merge` as its default.

The sentence was an edge case, not an argument for a rule. The paragraph that remains quantifies over **every** document in the set the proposal did not newly name. Read literally, that set includes an untouched skeleton (both the `<!-- devscene:unfilled -->` marker and the `**What belongs here**` block still present). The earlier rule ("an **untouched skeleton**: `action: write`, without asking") and the flip rule now each claim that document. Only the cut sentence settled which one wins. Under `--yes` the flip rule's default is `skip`, and per (4a) "a **skip** answer means **no dispatch at all**". The task prompt's constraint ("every instruction, fact and edge case a reader needs to act stays, reworded or not") keeps this sentence. The other two clauses of the cut sentence are already covered: the newly-named path by the paragraph above it ("classifies as **`action: write` without asking**"), and the `merge` default outside a proposal by (4a)'s first paragraph.

**Fix:** append one sentence to the end of that paragraph, so that it reads:

```markdown
   **After an accepted `layers` proposal, the asked default flips to `skip`.** In a no-argument run whose
   proposal was applied, every document in the set that the proposal did **not** newly name is still asked, with
   **`skip`** its default answer instead of `merge`, and `--yes` takes that default with the rest. An untouched
   skeleton is still `action: write` without asking.
```

Change nothing else in the file. The edit sits between the `**(4a) The conventions documents**` and `**(4b) The \`project\` target` markers, which `cli/test/conventions-provenance-line.test.mjs` slices on. The phrases it pins there (`describing this pass only`, `at directory or area level`, `carrying no earlier pass forward`) are untouched. The fix edits no test file.
