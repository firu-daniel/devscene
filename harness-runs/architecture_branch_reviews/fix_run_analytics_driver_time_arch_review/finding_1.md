### 1. Add no_session_ms to the fixed names branch-status reads

**Grade:** Should Fix

**Site:** `cli/templates/scripts/lib/run-analytics-report.jq` → the header's Mode `rollup` section, the sentence opening "branch-status reads wall_ms, active_ms, host_suspended_ms, idle_ms," and ending "slowest_subagent and network: fixed names."

**Problem.** That sentence is the producer's record of the `.run` keys the `plugin` layer depends on, and so of the keys that may not be renamed in `cli` alone. This branch makes `plugin/commands/branch-status.md` → step 4, **Run analytics**, read one more key: its `Time:` line is now built "from `wall_ms`, `active_ms`, `host_suspended_ms`, `idle_ms`, `no_session_ms` and `sessions`". The header documents `no_session_ms` as an output key but leaves it out of the fixed-names sentence. The list is therefore incomplete, and it presents `no_session_ms` as a key no other layer reads. `branch-status.md` drops the ` · no session open` part when the key is absent, so a later rename would remove the figure from the digest without an error.

**Rules.**

- `.claude/context/conventions.md` → `## The layers`: "The two halves are coupled by contract, not by import". This sentence is where the producing side states that contract.
- `.claude/context/cli.md` → `## What "done" means here`: "A reviewer holds a change to its module's own header."

It is a Should Fix because the sentence is a code comment and nothing fails today: the program emits the key and the digest reads it correctly.

**Fix.** In that sentence, add `no_session_ms` after `idle_ms`, and re-wrap the comment lines:

```
#   sorted. branch-status reads wall_ms, active_ms, host_suspended_ms, idle_ms,
#   no_session_ms, sessions, engine_sessions, node_sessions, total_cost_usd,
#   cache_hit_ratio, slowest_subagent and network: fixed names.
```

Change no program text. Leave this repository's rendered copy, `scripts/lib/run-analytics-report.jq`, as it is: the story index states that the maintainer re-renders it after the merge.
