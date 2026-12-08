### 3. The `records/review_park.py` docstring points at this branch's plan task numbers

**File:** `devscene-flow-host/src/devscene_flow_host/records/review_park.py` (module docstring, `Deliberately not covered:`) — "`host/loop_entry.py`'s (Task 11)"

Two bullets under `Deliberately not covered:` attach plan task numbers to the modules they name: "`host/loop_entry.py`'s (Task 11)" and "`host/loop_prompts.py`'s (Task 10) and `host/loop_answers.py`'s (Task 12)". Those numbers belong to `feat_branch_review_driver`'s story plan. Once the branch merges they resolve to nothing in the package, and every other module of the package names its neighbours by path alone. The module paths already locate each responsibility, so the task numbers add nothing.

**Fix:** delete the three parenthesised task references. The two bullets then read:

```
- Deciding the drive's entry from the pairs: `host/loop_entry.py`'s.
- Delivering the pairs in the reviewer's prompt, and consuming them: `host/loop_prompts.py`'s
  and `host/loop_answers.py`'s.
```

Keep the 100-column line limit (`ruff` `line-length = 100`). The change is to a docstring only and alters no behaviour. It edits no test file, so the fix runs only the tree guards its `devscene-flow-host/src/devscene_flow_host/**` path triggers, per `devscene.config.json` → `treeGuards`.
