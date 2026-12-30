### 4. A test comment cites the deleted §2.5 of the ledger module

**File:** `cli/test/flow-walker-ui-and-reentry.test.mjs` (case `(10) current re-prints the pending set byte-identically and changes no state`) — "§2.5 → **Trigger.**: a dispatch that died on an API overload is"

The comment gives `autonomous_pause_and_ledger.md` §2.5 → **Trigger.** as the source of the rule the case rests on. The branch deleted `### 2.5` from `plugin/instructions/autonomous_pause_and_ledger.md`, so the citation resolves to nothing. The rule itself still holds and needs no source in that file.

**Fix:** replace the two comment lines

```js
  // `autonomous_pause_and_ledger.md` §2.5 → **Trigger.**: a dispatch that died on an API overload is
  // re-dispatched and advances no iteration cap.
```

with

```js
  // A dispatch that died on an API overload is re-dispatched and advances no iteration cap.
```
