### Task 1 — Create `docs/instruction-files.md` with the citer rosters and the mode-contract notes

**Goal:** Later tasks cut maintainer notes out of the plugin's instruction files. Give those notes a home first: one developer document, written for a person who edits `plugin/instructions/`.

**Where this task stops.** It edits no file under `plugin/` and no test. Task 2 adds sections 3 to 6 of the same document. Task 3 points three tests at the rosters written here. Tasks 4 to 15 make the cuts.

### Targets

- `docs/instruction-files.md` (new)
- `devscene.config.json` — `treeGuards` entries only

**Work:**

- [ ] **Opening.** H1 `# The plugin's instruction files — notes for whoever edits them`, then who reads it (a maintainer editing a file under `plugin/instructions/`, never an agent running one) and what it owns (who cites each shared module, the mode contract's authoring rules, and the design notes behind the unit loop, the ledger, the pause protocol, main-checkout resolution, the dispatch policy and the clarification digest).
- [ ] **`## 1. Who cites each shared module`.** First the rules, once for every module: a citer points at a section and never copies its text; a new citer joins the module's list; a document not on a closed list does not point at the module; an edit that rewords or moves a heading updates every listed document in the same change. Then one `### ` section per module, its heading exactly the module's path in backticks, such as ``### `plugin/instructions/agent_return_contract.md` ``, and one line per citer in the exact form ``- `plugin/<path>` `` (repo-relative, never `${CLAUDE_PLUGIN_ROOT}`). Copy the members from the source lists as they stand:
  - `agent_return_contract.md`, `run_reports.md`, `probe_route.md`, `main_repo_resolution.md`: each file's `## Who may cite this`. For `main_repo_resolution.md`, keep the five entries outside the plugin with their descriptions, and say the list is closed.
  - `unit_loop_core.md`: the list under `**Who may cite this.**`, which is for `## The test-run rule` alone. Say it is closed and that the file's own sections are not entries.
  - `dispatch_discipline_instructions.md`: its `## Activation` section, whole: the five documents, `unit_loop_core.md` as the sixth, the sentence *"no document beyond the six named above may activate it"* word for word (`docs/analyze.md` quotes it), that an activating document may carry the pointer at several sites, and why a fork that supplies `<terminal_handoff>` is not a seventh.
- [ ] **`## 2. The mode contract`.** From `plugin/instructions/mode_contract.md`, rewritten for a maintainer: rule (3) (mint a binding only where the core cannot state the behaviour mode-free or the value is a mode-specific literal) and rule (4) (what a core may not contain, checked per family by its referrer sweep); the scope of the cross-fork citation ban in rule (5); the transitional clause for a family with no core, with *"A coreless family reaching a shared file whose path placeholders no `## Setup` owns is a Must Fix"*; the five files that declare bindings (`## Which files use this`); and the whole of `### Sanctioned cross-fork anchors`: its classes (i), (i-b) and (ii), each reason, the two moves not to make, the sweep commands, and that a fork-to-fork citation outside the classes is a Must Fix.
- [ ] **`devscene.config.json`.** Add two `treeGuards` entries with `covers` `docs/instruction-files.md`: one for `test/agent-return-schemas.test.mjs`, one for `test/main-repo-resolution-corpus.test.mjs`, each beside that test's existing entries. Task 3 makes both tests read the document.

**Verification:**

- For each of the six modules, the members under its section equal the members of the source list, compared entry by entry.
- Every `plugin/…`, `cli/…` and `docs/…` path the document names exists.
- `jq empty devscene.config.json` exits zero, and `git diff HEAD -- devscene.config.json` shows only two added `treeGuards` entries. Each has exactly the keys `test` and `covers`; `covers` is `docs/instruction-files.md` in both, and `test` is `test/agent-return-schemas.test.mjs` in one and `test/main-repo-resolution-corpus.test.mjs` in the other.
- `git diff HEAD --stat` names no file under `plugin/` or `cli/`.

**Deviations from plan:**

- The reasons of classes (i) and (i-b) are corrected, not copied. `mode_contract.md` says `override 2` has no hit outside `plugin/instructions/` and `plugin/commands/`, and that no shipped out-of-scope file names a class (i-b) anchor by file or heading. `git grep -n -i "override 2" -- cli` shows the label in comments of `cli/templates/scripts/autonomous-watcher.sh` and `cli/templates/scripts/prompt-injection-screen.sh`, and a comment in the second names the clarification channel's file and heading. The document states this, and adds `plugin/instructions/prompt_injection_screen.md` to the sites that use the label.
