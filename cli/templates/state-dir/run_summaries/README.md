# run_summaries/

Two files per branch. `<state_dir>/run_summaries/<branch>.md` is the run summary: one file per **branch**, to which each run on it appends one section, and a section once written is never rewritten. `<state_dir>/run_summaries/<branch>_reports.json` is the reports record the summary is built from: what the plan writer, `branch-reviewer` and `skeptic-reviewer` reported as `corpus_staleness`, kept as each return arrives.

A script writes both, never an agent. An agent reports through the fields of its return, and those fields are what reach the record; an agent that wants something in the summary puts it in its return rather than in this directory. The summary's readers are whoever comes to the branch afterwards: a reviewer asking what a run found out of date in the documents it read, and the human deciding which of those reports to act on.

Both files are committed and pushed by the run itself, best-effort and never a gate: a write, commit or push that fails is logged while the run finishes unchanged. So an **absent** record means no report reached it — which is why the summary then reads "not reported", rather than claiming the agents found nothing.

The mistake worth naming is hand-editing a written section of the summary. A section describes the run that wrote it, and a later correction belongs in the next run's section. Rewriting one instead leaves the branch describing a run that did not happen.
