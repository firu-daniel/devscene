### Task 5 — Write the workflow-edit rule into the owning conventions document

**Goal:** Make `/devscene:analyze`'s `conventions-writer` write the supervised-only workflow-edit rule, as a rule of its own, into the conventions document of the layer that owns the repository root's `.github/workflows/` — so the planner reading that document learns the rule from the adopter's own standard instead of from a lessons-ledger stopgap.

**Source:** `plugin/agents/conventions-writer.md` → `## Resolved values` (the `<scripts_dir>` row) and `## The document`.

**What this task defines, for Task 6 to consume.** One bullet in `## The document`'s *On every dispatch* list, labelled **`**The workflow-edit rule, in the document that owns `.github/workflows/`.**`**, which is the one statement of:

- **which document owes it** — the one whose `document_path` is the `conventions` value `<layer_path_map>` pairs with the layer owning the repository root's `.github/workflows/`: the layer whose `path` is the longest of `.github/workflows`, `.github` and `.`; owed on every `pass: document` dispatch to that document, whether or not the directory exists yet, and never on `target: sweep`;
- **what the rule says** — an unattended run never commits a change to a file under `.github/workflows/`: the harness's push refuses one in every unattended run, local or in a job, and the run fails; a plan gives such a change a step of its own — the tasks commit everything else, the run parks at that step with a clarification question carrying the exact change, the owner applies and pushes it by hand in a supervised session, and the run resumes on the answer and checks the change on the branch tip. The rule is worded in the terms an adopter already has (*parks*, *clarification question*, *branch tip*), never the plugin's internal label *workflow park point*, per `harness-runs/lessons.md` → `## Adopter-facing documentation` (*"Name an adopter-facing surface with the term adopters already arrive with"*);
- **its provenance** — the `NO UNATTENDED PUSH CHANGES A WORKFLOW FILE` header of `push-branch.sh` in `<scripts_dir>`, with `<scripts_dir>` spelled as the adopter's configured value in the document the writer produces. **Required spelling in the agent definition:** exactly that phrasing — the directory placeholder named after the file, never joined to it — so `<scripts_dir>` never directly precedes `/push-branch.sh` anywhere in `plugin/agents/conventions-writer.md`. `cli/test/main-repo-resolution-corpus.test.mjs` → `CASES` row `main-repo-resolved-values-row` forbids `/(?<!<MAIN_REPO>\/)<scripts_dir>\/push-branch\.sh/` in every `.md` under `plugin/`, and it is a `treeGuards` entry covering this file, so `unit_loop_core.md` → `## The test-run rule` point 7 runs it on this unit;
- **what it is not** — never a pointer to `<state_dir>/lessons.md` in its place: on `action: merge`, a document carrying only such a pointer gets the rule itself.

The bullet's label, byte-for-byte — Task 6's check (17) cites it on its own line and Task 7's suite pins the pairing:

```
**The workflow-edit rule, in the document that owns `.github/workflows/`.**
```

**Where this task stops.** Grading the rule — its presence where owed, and the carve-outs the reviewer's provenance, path and process checks need for it — is **Task 6**, `plugin/agents/conventions-reviewer.md`. `plugin/commands/analyze.md` is unchanged: every write dispatch already carries `document_path` and the writer already reads `<layer_path_map>`.

### Targets

- `plugin/agents/conventions-writer.md` — the `<scripts_dir>` row of `## Resolved values`, the **Never a process rule.** paragraph and the *On every dispatch* bullet list of `## The document`.

**Work:**

- [ ] In `## Resolved values`, extend the `<scripts_dir>` row's *"no other rule may be derived from that directory"* with the one exception: the workflow-edit rule cites the `NO UNATTENDED PUSH CHANGES A WORKFLOW FILE` header of `push-branch.sh` in `<scripts_dir>` as its provenance (spelled exactly so — see **its provenance** above) — a harness fact the adopter's document must state, read from that header alone — and no other rule is derived from that file.
- [ ] In `## The document` → **Never a process rule.**, add the second carve-out after the commit-message-policy one: the workflow-edit rule constrains what an unattended run may commit, and it stays, in the one document its bullet below names.
- [ ] In the *On every dispatch* list, add the bullet labelled **`**The workflow-edit rule, in the document that owns `.github/workflows/`.**`** stating, as direct instructions, the four parts listed under **What this task defines** above — which document, what the rule says (restated in the project's own vocabulary, never weakened), its provenance (in the required spelling above, never `<scripts_dir>` joined to `/push-branch.sh`), and never a lessons-ledger pointer in its place.
- [ ] Keep every other obligation intact: the rule takes the document's per-rule provenance like any other, counts as no census and no intent claim, and on `mode: greenfield` still cites the header rather than `proposed`, because `init` writes `<scripts_dir>` before `/devscene:analyze` runs.

**Verification:**

- `grep -n 'The workflow-edit rule, in the document that owns' plugin/agents/conventions-writer.md` prints the new bullet inside `## The document`, and `grep -n 'NO UNATTENDED PUSH CHANGES A WORKFLOW FILE' cli/templates/scripts/push-branch.sh` resolves the header it names as provenance.
- `grep -n 'workflow-edit rule' plugin/agents/conventions-writer.md` prints the `<scripts_dir>` row, the process-rule carve-out and the bullet — and the bullet is the only one of the three that states the rule's content; the other two point at it.
- Walked by hand against this repository's `devscene.config.json` → `layers`: the bullet, read alone, names `.claude/context/conventions.md` (the `general` layer, `path` `.`) as the owing document and no other.
- `grep -n '<scripts_dir>/push-branch' plugin/agents/conventions-writer.md` prints nothing: the provenance never joins the directory placeholder to the file name, so the point-7 guard row `main-repo-resolved-values-row` stays green for this file.
- `grep -c 'NO UNATTENDED PUSH CHANGES A WORKFLOW FILE' plugin/agents/conventions-writer.md` is at least 1: the header literal Task 7's suite pins in this file is spelled byte-for-byte.
- `git diff -- plugin/schemas/conventions-writer.return.json plugin/commands/analyze.md` is empty: no return field or dispatch value changes.
