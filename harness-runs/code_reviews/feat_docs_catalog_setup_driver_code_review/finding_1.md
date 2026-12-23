### 1. The watcher document says every retry is written to the observations file, which a docs catalog run does not keep

**File:** `docs/watcher.md` → `### Script-driven planning (opt-in pilot)`, the paragraph **What parks or pauses the driver, and what it retries.**, at "each retry adds one `flow-efficiency` entry to the observations file"

**Problem.** The sentence reads:

> While attempts remain, each retry adds one `flow-efficiency` entry to the observations file (`host/node_sessions.py` → `NodeSessions`), and nothing is parked, paused or notified;

This branch makes the paragraph cover docs catalog runs too: it added `docs run start dispatches` to the `paused` notification's wording and the graph-change gate's docs exception to the same paragraph. The retry sentence got no such exception. On the `docs` engine, `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` → `_drive` skips `observations.bind`, so `NodeSessions` adds the entry to an `Observations` object with no target, and no file is written. The sentence also contradicts **The sequence for a docs catalog run.** in the same document, whose step 1 says the driver writes "no observations file".

A reader looking into a retried reviewer session on a docs catalog run would look for an entry that is never written. The sentence gives no step that fails, so this is a Should Fix.

Confirmed by reading `run_driver.py` → `_drive`, `host/node_sessions.py` and `host/observations.py` (`_changed` writes only with a bound, started target); no probe was run for a retried session.

**Fix.** In that sentence, replace

```
each retry adds one `flow-efficiency` entry to the observations file (`host/node_sessions.py` → `NodeSessions`), and nothing is parked, paused or notified;
```

with

```
each retry adds one `flow-efficiency` entry to the observations file (`host/node_sessions.py` → `NodeSessions`), except on a docs catalog run, which keeps no such file, and nothing is parked, paused or notified;
```

Change nothing else in the paragraph.
