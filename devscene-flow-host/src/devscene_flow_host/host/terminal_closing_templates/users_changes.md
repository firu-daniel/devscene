The agent at `<node>` writes `<path>` anew, and it was not started:

```text
<reason>
```

Nothing was written or committed.

## Q1 — May the run write `<path>` now?

Answering checks the file again and then starts the agent; with nothing changed the run asks again.
