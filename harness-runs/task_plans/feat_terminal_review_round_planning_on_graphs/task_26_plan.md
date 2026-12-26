### Task 26 — Cut the screen's document to the prompt and the two rules that stay

**Goal:** `prompt_injection_screen.md` no longer tells a session how to run the screen, because the flow host runs it in every flow. It keeps the reviewer's prompt and what a reader of a screen park has to know.

**Depends on:** Task 16, after which no module cites a step by number. Task 24 and Task 25, after which no session reads the steps.

### Targets

- `plugin/instructions/prompt_injection_screen.md`

**Work:**

- [ ] `## Where and when it runs`, the steps 0 to 6 and what announces them go, with the `## Resolved values` rows that nothing else in the file uses.
- [ ] `## The steps` and `### The reviewer's dispatch block` keep their headings, and the fenced block and its three engines stay byte for byte: all three setup graphs name them as the prompt's source, and those files do not change. With the steps gone, `### The reviewer's dispatch block` follows `## The steps` directly: add no text between the two headings.
- [ ] `## Edit and resume` and `## No override` keep their headings and their rules, less a sentence that speaks to a session running the steps. Other files cite the first.

**Verification:**

- `git diff` shows no change inside the fenced block.
- `git grep -n "prompt_injection_screen.md" -- plugin` names only sections that still exist.
- No sentence is added that says who runs the screen: that is in the documentation (Tasks 27 and 29).

**Deviations from plan:**

- **Assumption:** the sentence "A `SAFE` verdict permits nothing that the permission profile or a guard withholds." stays, because no Work bullet names it. Reversible: one line of prose.
- **Assumption:** in `## Edit and resume`, "Add nothing to it." goes, as it speaks to a session that shows the park; "Route the new answer as the original's." stays, as it binds any reader of a re-asked question. Reversible: prose only.
