### Task 12 — Bring the ledger's opening, outcomes and templates to the bar

**Goal:** Reduce the first part of `autonomous_pause_and_ledger.md` to the ledger's file, its marks, its templates and the rules a fork applies to them.

**Depends on:** Task 2, which recorded who parses the templates, why the third marker exists and why the entries are split as they are, in `docs/instruction-files.md` → `## 4. The ledger and the pause protocol`.

**Where this task stops.** It edits from the first line to the end of `### 1.3 Templates …`. Task 13 owns `### 1.4` to `### 1.8`, and Task 14 owns `## 2.` and `## 3.`

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. Keep every instruction, fact and edge case it acts on.

**Fixed text.** Every heading. Both fenced templates, byte for byte: the flow host ships a copy, and its tests and the watcher's library parse them. The `screened:` line form, which `prompt-injection-screen.sh plan` reads back. The sentence `Which switch reaches which entry:` with items 1 to 4, for the agent named below.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`

**Work:**

- [ ] **Opening and `## Resolved values`.** Replace everything from the first paragraph to the rule line with: `This file states the flow-progress ledger and the pause/resume protocol of the autonomous forks. Supervised and semi-autonomous flows use neither.` Shorten the table's lead-in to one sentence. `<scripts_dir>` row: keep what the key is, and that `commit-on-branch.sh` and `push-branch.sh` are invoked as the main checkout's copies. `<worktree_glob>` and `<protected_branches>` rows: leave them; Task 14 decides both when it edits their last uses.
- [ ] **`### 1.1` and `### 1.2`.** 1.1: the path, in the run copy, committed and pushed. 1.2: the ledger says which phase the run is in, and the detail index says which item; then the rule for flipping an entry, with its three cases (a review's `*g` entry, the Phase D entries before `D`, every other entry), that a flip with an artifact lands in the commit of the phase's last artifact, that a step that writes nothing flips alone, and that a failed `Dd`, `Ds`, `Do` or `Dc` is resolved, never blocks and is never retried. Cut the reasons.
- [ ] **`### 1.3`, the marks and their provenance.** After the templates keep: an existing ledger may hold lines these templates do not write, and you act on none of them; `P0` and `R0` carry one `screened:` line per file, and those lines are not entries. Then the three marks in one line each, with `[x]` saying an admissible outcome was reached and not which one, and `[-]` set only when the ledger is created or re-seeded, from a `phases.*` flag that is `false` or from the headless-run exclusion. Keep the switch list. Name the entries that may carry `[-]` (`A1.5g`, `A1.5f`, `P2`, `E`, `Dd`, `R4`) and say no other may; cut the reasons entry by entry. Keep that `P1` and `R1` still flip `[x]` when the parity gate is off, because a gate passed by exclusion counts as passed. Cut the paragraphs on who reads the templates.
- [ ] **`### 1.3`, the run-mode block.** Keep: write both data lines even when nothing is excluded; `remote-skipped:` carries `phases` keys, today only `qa`, never entry ids; treat a missing line as `none`; leave a `graph-hash:` line alone and never write one. From **Planning entries are coarse**, keep what each of `*g`, `Bm` and `C2m` asserts, that a review committed before a question park leaves its entry `[ ]`, and that after a meta-review `PASS` both flip, `*g` first. From **Keep the three provenances apart**, keep one sentence: `no_ui`, a flag and the headless-run exclusion each take their own wording in the Done summary.

**Kept, and who needs it:**

| Kept text | Agent that goes wrong without it |
|---|---|
| The `<repo_root>` row: the run copy's root, not the main checkout's, from a bare `git rev-parse --show-toplevel` | A fork that writes the ledger or `PAUSE_ACK` into the main checkout, where its own run never reads it. |
| The same row: never nest the `$(…)`, never carry it in a shell variable | An unattended fork whose commit call with a substitution is refused, or whose variable is empty in the next Bash call. |
| The templates' title lines, with the engine and the round | The fix-plan fork, which compares the header's round with the active one to resume or re-seed. |
| The templates' two `## Run mode` lines, with the notes in parentheses | The creating fork, which copies those lines into the ledger: it would leave an unset flag blank, or not know that the headless-run clause supplies `remote-skipped:`. |
| The templates' section headings | The fork that inserts a missing `P0` or `R0` as the first line of its section. |
| The templates' entry lines, with the outcomes in parentheses | The driving fork, which ticks from the ledger: it would leave `E` open on `no_ui`, or `A1.5g` open because the review had findings. |
| `Which switch reaches which entry:` and items 1 to 4 | The fork that creates or re-seeds a ledger and must know which entries to write as `[-]` for each switch. Without the sentence, the items are arrows with nothing to say what they map. |
| A failed Phase D step is resolved and not retried | A resumed orchestrator that repeats the docs phase on every entry. |
| `[x]` does not say which outcome was reached | An orchestrator that reads `E` `[x]` as proof that QA ran. |
| `remote-skipped: qa` reaches `E` and `R4`, never `P2` | A headless planner that skips the UI-test plan a later terminal run needs. |
| `P1` and `R1` flip with parity off | A planner that leaves `P1` `[ ]` and plans again on resume. |
| `[-]` is set only at creation or re-seed | A fork that marks a phase skipped to pass the completion check. |
| `Bg` stays `[ ]` before a question park | A resumed orchestrator that skips the review whose question was just answered. |

**Verification:**

- `git diff HEAD -- plugin/instructions/autonomous_pause_and_ledger.md` touches no line from `### 1.4 Creation` on, no heading and no line inside either fence.
- `git grep -n -E -e 'autonomous_pause_and_ledger.md. (→ .### 1.3|§1.2)' -- plugin` — each citing sentence still finds what it cites.
- Each removed note is in `docs/instruction-files.md`, section 4.
