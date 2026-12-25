### Task 21 — Update this repository's own copies of the shipped files

**Goal:** This checkout runs its own harness from `scripts/` and `harness-runs/`. Bring those copies to what Tasks 12 and 14 made of their templates.

**Depends on:** Tasks 12 and 14, which own the templates. This task changes no template.

### Targets

- `scripts/flow-walker.sh`
- `scripts/flows/task_setup.graph.json`
- `scripts/flows/task_plan_writing.graph.json`
- `scripts/lib/harness-run-lib.sh`
- `scripts/prompt-injection-screen.sh`
- `harness-runs/flow_progress/README.md`
- `harness-runs/clarification_digests/README.md`

**Work:**

- [ ] Copy each of the five script files from its template under `cli/templates/scripts/`, byte for byte, with its file mode unchanged.
- [ ] Apply to each of the two READMEs the change its template under `cli/templates/state-dir/` took, with `<state_dir>` spelled as that copy already spells it. Leave a README alone when its template did not change.

**Verification:**

- `cmp` finds each of the five script files equal to its template.
- `git diff --stat` for this task names no file outside the targets.
