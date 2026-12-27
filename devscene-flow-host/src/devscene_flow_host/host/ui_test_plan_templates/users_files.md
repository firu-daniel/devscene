The UI-test plan's writer starts from the last commit, and that would discard your uncommitted changes in these files:

<files>

No writer was started, and the files are as you left them.

## Q1 — Are your changes in these files committed?

Commit them, then answer. A file that no commit holds yet can be moved away instead. The next run looks at the files again before it starts the writer, and does not hand your answer to it.
