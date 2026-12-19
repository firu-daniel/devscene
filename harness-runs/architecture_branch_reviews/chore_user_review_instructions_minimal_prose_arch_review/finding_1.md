### 1. Point at the ledger creation rule instead of restating it

**Site:** `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → `## Override 4 — pause/resume + flow-progress ledger (fix-planning half)`, from the paragraph opening *"**Create OR re-seed the R-ledger at Setup.**"* to the line opening *"The block's shape, the three markers"*.

**Problem.** This branch rewrote the block as two bullet lists, and both lists state again what `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.4 Creation` already states for the user-review engine:

| In the fork | In `### 1.4 Creation` |
|---|---|
| *"**same round** → resume"*, *"**older round** → re-seed"*, *"**no ledger** → create"* | the three arms under **User-review engine**, in the same order |
| *"write the `## Run mode` block … never from the ledger being replaced"* | *"A create and a re-seed each write, in one write, the `## Run mode` block …"* |
| *"seed `R4` `[-]` when `phases.qa` is `false` or the `remote-skipped:` line names `qa`"* | the closing clause of that same paragraph |
| *"lay `R0` down `[x]` with … every `screened:` line of the ledger being replaced"* | **The screen entry.** → **User-review engine** |

`.claude/context/plugin.md` → `## Cores, forks and the single-owner rule` says *"A shared module is pointed at and never restated"*, and its `## Writing agent prose` says *"Each rule is stated once"*. The ledger module is the one definition of the ledger (`docs/instruction-files.md` → `## 4. The ledger and the pause protocol`). The duplication predates this branch, but this branch rewrote the block and kept it.

The two copies agree today, so no step fails now: this is a Should Fix. A later change to §1.4 would have to be repeated here.

**Fix.** Replace the whole range named under **Site** with the text below. It keeps what only the fork states: when the step runs, which ledger file and round it takes, and the spelled commit call.

```markdown
**Create OR re-seed the R-ledger at Setup.** As this fork's first Setup act (alongside the dispatch-counter reset in **Safety scaffolding**, on every entry — fresh or resumed), apply canonical-doc §1.4's **User-review engine** rules, **The screen entry.** included, to `<state_dir>/flow_progress/<branch>_progress.md`, with the **active round `<n>`** the core's steps 1–3 resolve. Commit a create or a re-seed with canonical-doc §1.6's creation call, `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact ledger --push`. A same-round resume commits nothing here.
```

- [ ] Leave the paragraph above the range (*"The mechanism is canonical in …"*) and the **Flip the `## Fix planning` entries** list below it unchanged. The `R0` bullet there covers the later-launch record lines.
- [ ] Do not edit `plugin/instructions/autonomous_pause_and_ledger.md`: it already states every rule the range loses.

**Verification:** read `### 1.4 Creation` beside the new paragraph and confirm that each row of the table above is still stated there.
