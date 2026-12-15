### 2. `layer-implementer`'s `outcome` field repeats the no-file-changed condition its own admission test already states

**File:** `plugin/agents/layer-implementer.md` (`### Return fields`, the `outcome` bullet) — "; `park_point_landed` is returned only by a layer that changed no file."
**Class:** Broken contract
**Failure:** If `layer-implementer` loads its definition, then it reads "; `park_point_landed` is returned only by a layer that changed no file.", which changes nothing it does, because the same bullet's admission test already requires "and this layer changed no file".

This branch extends the `outcome` bullet with the admission test for `park_point_landed`: *"`park_point_landed` only when the unit is a park point — … — that change is on `HEAD`, and this layer changed no file: return it in place of whatever outcome the detail file names for that case, `implemented` included; a unit that changed any file returns `implemented`"*. The same bullet then ends by appending the condition again to the mutual-exclusion sentence: *"…which covers both admitted classes; `park_point_landed` is returned only by a layer that changed no file."*

That trailing clause adds no case, fact or edge case. It repeats a condition stated a few lines earlier in the same bullet. `.claude/context/plugin.md` → `## Writing agent prose` says *"An agent's growth is paid for by behaviour … no restatement of a rule another file owns"*, and the branch reviewer's **Prose volume** trigger grades any such addition to an agent file as Must Fix. Nothing replaces it.

**Fix:** in the `outcome` bullet of `### Return fields`, change

> The two non-`blocker` stops are mutually exclusive on one return: a layer both refused and already passing returns `prohibited`, which covers both admitted classes; `park_point_landed` is returned only by a layer that changed no file.

to

> The two non-`blocker` stops are mutually exclusive on one return: a layer both refused and already passing returns `prohibited`, which covers both admitted classes.

That restores the sentence `origin/dev` carries. Change nothing else in the bullet.

Verification: no test file is created or edited; the full suite runs in the Run gates phase.
