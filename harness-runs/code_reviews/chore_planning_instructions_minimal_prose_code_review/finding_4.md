### 4. `AUTONOMOUS_FLOW.md` cites core sections for run-driver behaviour they no longer describe

**File:** `plugin/docs/AUTONOMOUS_FLOW.md`, two table rows — the one opening "| Routing of the planning loop: next node, counter, cap, escalation payload |" and the one opening "| Run gates phase — the Run gates wrapper"

Both rows describe what the run driver does on the script-driven path, and end that description with a citation of `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md`. This branch deleted the driver paragraph from each cited section (`## Phase A`, `A1.5`, `A2`, `B`, `C`, `C2`, `G` and `D`). The headings still resolve, but a reader who follows them finds nothing about the driver. Task 15's file records this under its left-alone list and no later task picked it up.

The driver's behaviour is recorded in `docs/flow-graph-walker.md` → `## 5. The two drivers`, one `###` section per ledger row, and the first row already cites that document.

**Fix:** change the two citations and no other text in the rows.

In the planning-loop row, replace the closing parenthesis after "launching none once `D` is ticked", which lists the eight core headings from `## Phase A — Task plan implementation` to `## Phase D — Done`, with:

```markdown
(`docs/flow-graph-walker.md` → `## 5. The two drivers`)
```

In the Run gates row, the citation after "hands the engine session off at `G` only on `in-session`" becomes:

```markdown
(`docs/flow-graph-walker.md` → `### Phase G — the Run gates row`)
```

Leave that row's earlier citation of `### G.1 Run the gates` alone: it supports the `<gate_launcher>` binding, which the core still states.
