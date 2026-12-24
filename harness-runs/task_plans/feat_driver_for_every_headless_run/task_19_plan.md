### Task 19 — Update the maintainer notes on instruction files

**Goal:** `docs/instruction-files.md` tells a maintainer which files to edit together without a condition on the removed setting.

**Depends on:** Task 6, which makes every headless launch take the driver when it is ready.

**The facts to write from.** On a headless user-review round or docs catalog run the run driver does the work these notes describe. The engine session still follows the same instruction files where the driver could not start or handed over, so each instruction file keeps both readers, and every "is therefore also an edit to …" list stays as it is.

### Targets

- `docs/instruction-files.md`

**Work:**

- [ ] The four bullets that open **With `execution.scriptDrivenPlanning` on, the run driver runs …** (Phase A; QA.0; the round's Phase G; its docs phase, D.1, observations, digest and completion): open each with *On a headless round, the run driver runs …*.
- [ ] In the same bullets, *"With the setting off, the engine session runs … from the core"* becomes the case where the driver could not start. Where a bullet already says when the engine session takes over (`in-session`, or `R5d` left open), keep that text.
- [ ] The passage on the docs catalog loop that opens *"With `execution.scriptDrivenPlanning` on, the run driver does this loop for every entry"*: the same change.
- [ ] Change no file path, heading or quoted commit subject. Tests read this document for the headings and the files it lists.

**Verification:**

- `git grep -n -i "scriptDrivenPlanning\|setting off\|setting on" -- docs/instruction-files.md` prints nothing.
- `git diff --word-diff -- docs/instruction-files.md` shows only the conditions changed.

**Deviations from plan:**

- The sentence before the docs catalog loop's second list also carried a condition on the removed setting (*"have readers with the key on or off"*), which the plan does not list and its verification grep does not match. Changed to *"have readers either way"*, for the task's goal.
