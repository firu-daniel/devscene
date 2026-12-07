### Task 3 — Trim the sample story index's Context and restate self-containment in the samples

**Goal:** Make the sample story index model a story-level `## Context`, and make the sample per-task files and the split-format reference describe a per-task file as self-contained on its own.

**Depends on:** Task 1. It rewrites `plugin/agents/task-plan-writer.md` → `## Process` step 7 (a) so that its `## Context` bullet opens `` - `## Context` — **story-level background only.** ``. That bullet holds Context to what the story delivers, the constraints binding every task, ship-order exceptions, a 2–3-sentence `Top risks:` paragraph and `Manual setup required:`, within a 500-word cap. A task may be named by number only in `Top risks:`, `Manual setup required:` and a ship-order exception. This task's sample must conform to that bullet and cite it by its label, without restating the cap or its command.

**Fixture constraints.** The samples are one worked branch (`plugin/samples/README.md`). Change no task title, `_(points: …)_` tag or readiness entry. Keep the sample's three `Top risks:` entries in their current order and substance: `plugin/samples/sample_code_review.md` cites "the story index's second `Top risks:` entry", and `sample_story/task_1_plan.md`, `task_2_plan.md` and `task_3_plan.md` cite the first, third and second.

### Targets

- `plugin/samples/sample_story_plan.md`
- `plugin/samples/sample_story/task_1_plan.md`
- `plugin/samples/sample_story/task_2_plan.md`
- `plugin/samples/sample_story/task_3_plan.md`
- `plugin/samples/sample_task_plan.md`

**Work:**

- [ ] `sample_story_plan.md` → `## Context`: delete the second paragraph ("The stored record is `RecentSearchRecord` …") and the third ("Two cross-cutting rules apply to Task 2 …"). Before deleting, check that each sentence's content is already in a sample task file. The stored keys and "nothing above the data layer restates the stored keys" are in `task_1_plan.md` → **Where this layer stops.** Task 2's ownership boundary is in `task_2_plan.md` → **Depends on:**. "Components stay small" is the `SearchPanelRecentLabel.tsx` Work bullet of `task_2_plan.md`. The reference screenshot as visual target is `task_2_plan.md` → `### Sources of truth`. Add to the owning task file any sentence that has no home there. Keep the first paragraph and `**Top risks:**` unchanged. In the header blockquote, describe `## Context` as story-level background, citing `${CLAUDE_PLUGIN_ROOT}/agents/task-plan-writer.md` → `## Process` → step 7 (a), the **story-level background only.** bullet.
- [ ] `sample_story/task_1_plan.md` blockquote: change "The implementer reads only this file plus the story index's `## Context` — never the other per-task files." to say that the implementer reads only this file, never the other per-task files, and needs nothing from the story index's `## Context`, which is background.
- [ ] `sample_story/task_2_plan.md` blockquote: the same change, the same wording as `task_1_plan.md`, plus any sentence the first Work bullet moved here.
- [ ] `sample_story/task_3_plan.md` blockquote: the same change, the same wording.
- [ ] `sample_task_plan.md` → `## The split: thin index + self-contained per-item files`. In item 1, describe the story index's `## Context` as story-level background (what the story delivers, the constraints binding every task, ship-order exceptions, `Top risks:`, `Manual setup required:`) instead of "what the story delivers and the architecture constraints". In the paragraph after the list, replace "the story index's `## Context` plus the one per-task file" with the one per-task file, with Context as background. Leave the per-family table and the other families' wording unchanged.

**Verification:**

- `awk '/^## Context/{c=1;next} /^## /{c=0} c{n+=NF} END{print n+0}' plugin/samples/sample_story_plan.md` prints a count within the cap stated in `plugin/agents/task-plan-writer.md` step 7 (a).
- `grep -n 'Task [0-9]' plugin/samples/sample_story_plan.md` hits inside `## Context` only on the `**Top risks:**` paragraph. Hits in the readiness list and the register are expected.
- `grep -rn 'plus the story index\|plus the index\|Context. plus the one per-task file' plugin/samples` finds no hit describing a per-task file's reading.
- `grep -n 'Top risks' plugin/samples/sample_code_review.md plugin/samples/sample_story/*.md`: each ordinal those lines cite ("first", "second", "third") still names the same risk in the sample index.
- Run the sample-pointer sweep in `plugin/samples/README.md` (`grep -rno 'samples/[A-Za-z0-9_<>/]*\.md' plugin/` against `find plugin/samples -type f`). No pointer is added or broken.
