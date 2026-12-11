### 2. docs/cli.md says a supervised flow binds `<gate_launcher>` to `none`, and leaves out the semi-autonomous flows that do

**File:** `docs/cli.md` → §6 `### The sandbox block and the permission mode`, the **What a host needs.** paragraph — "whether a supervised flow or an autonomous engine started by hand"

Task 3 added this sentence:

> A session under its own settings, whether a supervised flow or an autonomous engine started by hand (its manual / interactive entry point), never issues the launcher: its `<gate_launcher>` binding is `none`, so Phase G runs the gates in that session through `run-test-suite.sh`, with whatever sandbox those settings give it (`plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Mode contract — bindings`).

The supervised flows bind no `<gate_launcher>`. They are not cores, and the binding is declared only in `plugin/instructions/mode_contract.md`, the two `*_core.md` files and the four semi-autonomous and autonomous forks (`git grep -l gate_launcher -- plugin/instructions`). A supervised flow runs the gates by calling `run-test-suite.sh` directly, for example `plugin/instructions/code_review_fixes_instructions.md` → `## Phase 3 — Write branch statistics once all fixes have landed`, step 1, **Run the gates**. It has no Phase G.

The flows that do bind `none` under the session's own settings are the semi-autonomous ones: `plugin/instructions/plan_orchestration_instructions_semi_autonomous.md` and `plugin/instructions/user_review_fixes_instructions_semi_autonomous.md`, whose row the new manual arm copies word for word. The sentence never names them.

What a supervised session actually does is still right: it runs the gates in-session and never calls the launcher. What is wrong is which flow carries the binding, and that is the fact a maintainer would follow to find the rule. This is a describing sentence with no failing step, so it is a Should Fix.

**Fix:** in `docs/cli.md`, replace

```
A session under its own settings, whether a supervised flow or an autonomous engine started by hand (its manual / interactive entry point), never issues the launcher: its `<gate_launcher>` binding is `none`, so Phase G runs the gates in that session through `run-test-suite.sh`, with whatever sandbox those settings give it (`plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Mode contract — bindings`).
```

with

```
A session under its own settings never issues the launcher, and runs the gates in that session through `run-test-suite.sh`, with whatever sandbox those settings give it: a supervised flow runs that wrapper directly (`plugin/instructions/code_review_fixes_instructions.md` → `## Phase 3 — Write branch statistics once all fixes have landed`, step 1), and a semi-autonomous flow and an autonomous engine started by hand (its manual / interactive entry point) bind `<gate_launcher>` to `none`, so Phase G issues the run form (`plugin/instructions/plan_orchestration_instructions_semi_autonomous.md` and `plugin/instructions/plan_orchestration_instructions_autonomous.md`, each → `## Mode contract — bindings`).
```

Change nothing else in the paragraph. This fix touches no test file, so it runs no test.
