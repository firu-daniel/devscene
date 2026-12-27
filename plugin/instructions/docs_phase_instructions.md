# Docs phase — the prompts of its agents

The flow host fills the blocks below and dispatches `docs-writer` and `docs-reviewer` with them; the session never does.

## Resolved values

The tokens below resolve from the adopting repository's `devscene.config.json`. Every other `<…>` name in this file is resolved where it appears.

| Token | Class | How to resolve it |
|---|---|---|
| `<docs_root>` | config value | `docs.root` — the repo-relative directory holding the documentation corpus the docs phase writes into. Read **only** when `phases.docs` is `true`. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |

---

## What to survey

### The survey dispatch

`<names_command>` and `<diff_command>` are the two git commands that print the range to survey: the names of its changed files, then its content.

```
mode: survey
Branch diff: run both commands, the names first. Together they are the whole range to survey.
<names_command>
<diff_command>
Index: <docs_root>/INDEX.md, where it exists.
Docs tree: <docs_root>/
```

## Loop

**The tokens of the four blocks below:**

- `<action>`, `<slug>`, `<output_path>`, `<reason>` and `<hints>` are the values of the target's entry in the branch's target list. `<output_path>` is repo-relative.
- `<names_command>` and `<diff_command>` are the two git commands that print the names, then the content, of the range the target's survey covered, or of the whole branch for a target taken over from an earlier survey.

### The document dispatch

Every token has the value stated above.

```
mode: update
Target: action: <action>, doc_slug: <slug>, output_path: <output_path>
Reason: <reason>
Entry hints: <hints>
doc_type and doc_title: for action new, choose them from the change; for action update, keep the document's own.
Branch diff: run both commands, the names first.
<names_command>
<diff_command>
Current content, for action update: the file at output_path.
```

### The revision dispatch

`<findings_file>` is the findings file of the review that failed.

```
mode: update
Target: action: <action>, doc_slug: <slug>, output_path: <output_path>
Reason: <reason>
Entry hints: <hints>
doc_type and doc_title: for action new, choose them from the change; for action update, keep the document's own.
Branch diff: run both commands, the names first.
<names_command>
<diff_command>
Current content, for action update: the file at output_path.
findings_file: <findings_file>
```

### The review dispatch

`<findings_path>` is `<state_dir>/docs_catalog/reviews/<slug>/review_<i>.md` at the next free `<i>`, and `<iteration>` is the number of revisions made since the document was written.

```
mode: update
doc_path: <output_path>
Target: action: <action>, slug: <slug>
diff_ref: run both commands, the names first.
<names_command>
<diff_command>
findings_path: <findings_path>
iteration: <iteration>
```

### The INDEX dispatch

`<output_path>` is `<docs_root>/INDEX.md`, and `<written_documents>` is one line for each document written in this run, with its slug, action and path.

```
mode: update
Target: action: update, doc_slug: index, output_path: <output_path>
Fold these documents, written in this run, into the map:
<written_documents>
Fold in too any new entry of <state_dir>/docs_catalog/needs_review.md and <state_dir>/docs_catalog/parity_gaps.md, where they exist.
Branch diff: run both commands, the names first.
<names_command>
<diff_command>
Current content: the file at output_path.
```
