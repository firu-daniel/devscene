End-of-run check `<name>` still fails, so the run cannot finish. The main checkout's `<check>` is the check and its `<fix>` is the fix.

<fix_result>
<notes>
The check's output, at most its last <limit> lines:

<output>

Correct the files and commit them to the branch: in the run's working copy for a local run, or pushed to the branch for a GitHub job. Commit and push a file under `.github/workflows/` by hand in both cases: no unattended run may commit one.

## Q1 — Are the files `<name>` reports corrected?

Any answer runs the checks again. The run finishes only when they pass.
