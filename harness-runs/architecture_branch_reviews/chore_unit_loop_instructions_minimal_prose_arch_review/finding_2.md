### 2. State in `docs/instruction-files.md` which modules keep their own citer list

**Site:** `docs/instruction-files.md` → `## 1. Who cites each shared module`, the sentence *"These rules hold for every module below:"* and the four rules under it

**Grade:** Should Fix. The document describes the corpus, and no step in it fails today.

**Problem.** This branch cut the closing sentence of every citer list (*"A citer points and never restates, and no plugin asset beyond this list points at this file. A new citer joins this list."*) and moved the rule to `docs/instruction-files.md`. The rule there covers only "every module below", and the six modules below it do not include the five whose lists stayed in their own files:

- `plugin/instructions/finding_grades.md`
- `plugin/instructions/plan_review_rounds.md`
- `plugin/instructions/prompt_injection_screen.md`
- `plugin/instructions/review_files.md`
- `plugin/instructions/untrusted_input.md`

Each still has its list under `## Who may cite this`, now with no rule beside it. The only statement left that covers them is `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule`, **A shared module is pointed at and never restated, and names its citers itself.** The story index's **Owed after the merge, by hand.** replaces that bullet with one that covers only the modules `docs/instruction-files.md` lists. After that edit, no document says a new citer of these five joins the list.

The section is also titled as the place that says who cites each shared module, and it does not say that five of them are listed elsewhere.

The rule at stake is the shared-module rule of `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule`, with its row *A shared instruction module* under `## What accompanies a new unit of each kind`.

**Fix.** Edit `docs/instruction-files.md` → `## 1. Who cites each shared module` only. Edit no plugin file, and no conventions document.

- [ ] Change the lead-in so that the rules cover both groups: the modules listed below, and the modules that keep their list in their own file.
- [ ] After the four rules and before the first `### ` heading, add one short paragraph that names the five modules above by repo-relative path and says each one's list is its own `## Who may cite this` section.
- [ ] Say which of those lists are closed, as the cut sentences did: `finding_grades.md`, `plan_review_rounds.md` and `review_files.md` for plugin files, and `untrusted_input.md` for every document. `prompt_injection_screen.md`'s list was never closed: a new citer joins it.
- [ ] Do not copy any of the five lists here, because a copy would be a second list to keep up to date. Add no `### ` heading for these modules, and write their names in running text, not as `` - `plugin/…` `` lines: two suites read entries of that form from the sections below.

**Verification:**

- `grep -n 'Who may cite this' docs/instruction-files.md` prints the new paragraph.
- `git diff HEAD -- docs/instruction-files.md` changes no line at or below the first `### ` heading.
