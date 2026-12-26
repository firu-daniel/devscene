### 1. The orchestration fork restates the `G` resume rule that the ledger document it applies already gives

**File:** `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override G — pause/resume + flow-progress ledger (autonomous fork only)` → **Resume-from-ledger.** — "Where that first `[ ]` entry is `G`, return to the calling command, whose steps start the flow host."
**Class:** Broken contract
**Failure:** If the session of a typed task run loads `plan_orchestration_instructions_autonomous.md`, then it reads "Where that first `[ ]` entry is `G`, return to the calling command, whose steps start the flow host.", which changes nothing it does.

This branch added the same rule in two files that the same session reads for the same step:

- The fork's **Resume-from-ledger.** paragraph, quoted above.
- `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.7 Resume-from-ledger (every fork, on every (re-)entry)` → **The Run gates entries.**: "`G` is the flow host's: a task run's session that finds it the first `[ ]` entry runs no gate and returns to its calling command, whose steps start the flow host."

The fork's paragraph opens by telling the session to "apply canonical-doc §1.7", so the session has the rule from its owner before it reaches the copy. The fork's opening section also covers the one moment the rule is needed, the end of Phase E: "flip `E` as `## Override G` states and return to the calling command, whose steps start the flow host again. Run no step of the core's Phase G."

The symptom is a second owner: a later change to who runs `G`, or to where the session returns, has to be made in both files, and a missed one leaves the session with two rules for one ledger state.

Confirmed by reading both files and `plugin/commands/branch-start-plan-autonomous.md` steps 5 to 7. A search of `cli/test` for the sentence's words found no test that pins it.

**Fix:** in `plugin/instructions/plan_orchestration_instructions_autonomous.md` → **Resume-from-ledger.**, delete this one sentence and the space after it:

```
Where that first `[ ]` entry is `G`, return to the calling command, whose steps start the flow host.
```

The paragraph then reads:

```
**Resume-from-ledger.** On **every** (re-)entry, before doing any Implementation phase work, apply canonical-doc §1.7: read the ledger, jump to the first `[ ]` Implementation entry, and **skip every `[x]` phase and every `[-]` phase** — no reviewer re-dispatch, no regeneration, no re-commit. Within the resume-point phase, resume from that phase's detail index.
```

Change nothing in `autonomous_pause_and_ledger.md`, and leave the fork's opening section as it is.
