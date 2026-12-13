### 3. `docs/watcher.md` cites every row's decision record except the new statistics row's

**File:** `docs/watcher.md` (**The sequence: the driver, then the engine session, in one launch subshell.**) — "`### Phase C2 — the skeptic review row`, `### Phase G — the Run gates row`)"

The paragraph now says the phase table has eight rows and describes `task_branch_statistics`. Its closing citation lists the `docs/flow-graph-walker.md` section of each row from Phase A to Phase G, and stops there. This branch adds that row's section, `### Phase D — the branch statistics row`, so the list is one short and a reader looking for why the driver hands off at `Dd` or `Do` is not pointed to it.

**Fix:** in that parenthesis, replace

```
`### Phase C2 — the skeptic review row`, `### Phase G — the Run gates row`)
```

with

```
`### Phase C2 — the skeptic review row`, `### Phase G — the Run gates row`, `### Phase D — the branch statistics row`)
```
