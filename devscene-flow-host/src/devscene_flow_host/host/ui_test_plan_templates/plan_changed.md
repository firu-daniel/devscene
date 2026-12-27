The UI-test plan update stopped:

```text
summary: <summary>
last cause: <cause>
```

Nothing was committed, and the writer is not started again until this question is answered.

## Q1 — Has whatever edits the UI-test plan been stopped?

1. Stop whatever edits `<index>` or the files in `<files>`.
2. Commit any edit you want to keep. A headless run drops an uncommitted one. A round typed in a terminal asks about it before it starts the writer.
3. Answer this question.

The next run starts the writer from the committed plan. It does not hand your answer to the writer.
