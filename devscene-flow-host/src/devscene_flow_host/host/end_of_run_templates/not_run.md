`<name>` could not be run, so the run cannot finish.

- File: `<script>`
- Cause: <cause>

- For a local run, repair the main checkout's copy of `<script>`. The copy in the run's working copy is never used.
- For a GitHub job, land the repair on the default branch, then merge the default branch into this one and push it. A job refuses a branch whose own commits changed this file.

## Q1 — Is `<script>` repaired?

Any answer runs the checks again. The run finishes only when they pass.
