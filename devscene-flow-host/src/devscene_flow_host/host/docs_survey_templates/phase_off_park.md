The docs phase was found off at `<node>`, and the run's docs entry is still open:

```text
<detail>
```

The run goes on by the value of `phases.docs` in the run copy's `devscene.config.json`, never by the words of your answer. Pick one:

- **With the documents:** set `phases.docs` to `true` in that file, commit the change to the branch, then answer.
- **Without them:** leave `phases.docs` at `false`, then answer. The run records the phase as off, marks the docs entry as skipped and finishes without documents.

A value that is neither `true` nor `false` must be set to one of the two, and the change committed, before you answer; otherwise the run asks again. Commit in the run's working copy for a local run, or push the commit to the branch for a GitHub job.

## Q1 — Is `phases.docs` set to what this run should do?

Answering re-runs `<node>`, which reads the value again: `true` writes the documents, `false` finishes the run without them.
