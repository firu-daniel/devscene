### 1. Name the entry a round ticks in the `DocsDocumentCommits` docstring

**File:** `devscene-flow-host/src/devscene_flow_host/host/docs_document_commits.py` (module docstring, under *"Deliberately not covered"*) — "- Ticking the docs entry `Dd`: the `tick` node's."

The module now serves both docs graphs, `task_docs_survey` and `user_review_docs_survey`, and its class takes the ledger entry as the parameter `entry`. The docstring's first paragraph and its rule say so (*"A pushed commit is reported under `entry`"*), but its last line still names `Dd`, the task run's entry, as the one the `tick` node ticks. On a user-review round that node ticks `R5d`, so the line is false for one of the two graphs the module is written for.

**Fix:** replace the line

```
- Ticking the docs entry `Dd`: the `tick` node's.
```

with

```
- Ticking `entry`: the `tick` node's.
```

Change nothing else in the file. The change is to a docstring alone, so it needs no new test.
