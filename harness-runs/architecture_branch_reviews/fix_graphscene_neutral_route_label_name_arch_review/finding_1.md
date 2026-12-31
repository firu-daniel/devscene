### 1. Six graph descriptions still name format 6 and the ledger edge

**Site:** the top-level `description` value of these six files under `cli/templates/scripts/flows/`, and of the same six file names under `scripts/flows/`:

| File | Text to change |
|---|---|
| `docs_catalog_documents.graph.json` | "in format 6"; "no node carries a ledger edge" |
| `docs_catalog_setup.graph.json` | "in format 6"; "no node carries a ledger edge" |
| `task_plan_writing.graph.json` | "in format 6" |
| `task_setup.graph.json` | "in format 6"; "No node carries a ledger edge" |
| `user_review_fix_planning.graph.json` | "in format 6" |
| `user_review_setup.graph.json` | "in format 6"; "No node carries a ledger edge" |

**Problem:** the branch raised `formatVersion` to 7 in each of these files and replaced the edge key `ledger` with `milestone`, but left the descriptions as they were. Each file now declares format 7 and describes itself as format 6, and four of them name an edge key the schema no longer has. `init` ships these graphs to adopters.

**Rule:** `harness-runs/lessons.md` → `## Adopter-facing documentation`: "A rename declared breaking ships no compatibility path: … and no sentence that names the old value or says a name changed". Graded by `plugin/instructions/finding_grades.md`: a descriptive sentence that has become false, with no step that fails, is a Should Fix. The graphs still load and route correctly.

Task 3 told the implementer to leave the descriptions alone because they "belong to DevScene's own ledger". That holds for the sentences about the ledger itself, not for the format number or the edge key, which are GraphScene's.

**Fix:**

- In all six files under `cli/templates/scripts/flows/`, change "in format 6" to "in format 7" in `description`.
- In the four files listed with it, change "carries a ledger edge" to "carries a milestone", keeping the rest of the sentence.
- Leave every other mention of the ledger in the descriptions unchanged: "No ledger is written", "a setup row owns no ledger entry", `write_ledger`, `commit_ledger` and "commit, ledger and push points" are about DevScene's own ledger.
- Make the same edits in the six copies under `scripts/flows/`, so that each stays byte-identical to its template.
- Change nothing else in the graphs.
