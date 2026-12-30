# improvement_observations/

One `<state_dir>/improvement_observations/<branch>.md` per branch, holding the harness and workflow problems the runs on that branch actually hit. One file per **branch**, not per run: a later hands-on-review fix round on the same branch adds its own sections and round label rather than overwriting, and a resumed run adds only what is not in the file yet, so a branch that went through a fix cycle carries several blocks in one file. On a headless run, the driver creates the file when the run starts, and the delivery run's part is the driver's own sections, headed `# Run driver — <UTC time>`, one per drive (one launch of the driver) that noticed something, followed by the label `# Task run (Phase D)`, with nothing under it. A delivery run typed in a terminal has the same sections and the same label, written by the harness's flow host, one section per typed start of the run that noticed something, a start after an answered question included; there the file appears at the end of the run, not at its start. On a hands-on-review round the driver starts, it writes its sections under the same heading; once it has run the round's closing step, the observations it derives from the round's committed files and commits, if any, follow them under the round's label, `# User-review fix round <n>`. A hands-on-review round typed in a terminal has the same sections and the same label, written by the flow host at the round's observations step: one section per typed start that noticed something, then the derived entries, if any, under that label. Before that step nothing the typed round noticed is in the file.

Each block is written by the run driver as it happens, on a headless run, or by the flow host at the run's observations step, in a run typed in a terminal. No session writes a block of its own. On a headless run, the driver adds each observation when it notices it, in every phase it drives, and on a delivery run or a hands-on-review round it runs the closing step itself when it reaches it. In a delivery run or a hands-on-review round typed in a terminal, the flow host keeps what it notices outside this file until the run's observations step, and there writes it all. That includes what went wrong in the interactive tests and their fixes: each blocked test, a dev server it could not check, three or more failed rounds, and each finding closed without a fix. No session writes notes. A notes file under `<state_dir>/scratch/session_observations/`, `<branch>.md` for a delivery run or `<branch>/user_review_<n>.md` for hands-on-review round `<n>`, is there only when a session of an earlier version fixed the findings of a failed round itself; the run or the round adds its notes too and then removes it. **No agent reads it back.** A human folds each intake into the triage ledger at the root of this tree, `<state_dir>/improvement_suggestions.md`, on the default branch; that fold is this directory's only reader, and nothing in the flow keys off the file.

The file is committed and pushed by the run itself, on the run's own branch. On a headless run that happens each time a drive ends, so the file can be tracked well before the closing phase. In a delivery run or a hands-on-review round typed in a terminal the flow host commits it at the observations step, with the ledger entry `Do` or `R5o`, and again when that call or a later one ends with something new to add. On every kind of run the step is best-effort and never a gate: a write, commit or push that fails is logged while the run finishes unchanged. A headless run creates its file at the start, so there a file with **no entry** means nothing was observed, and an **absent** file does not. After a delivery run or a hands-on-review round typed in a terminal, an absent file means the run has not reached its observations step, or that the step failed; it never means that nothing was observed, since the flow host notes every agent session of the run.

The mistake worth naming is reading the per-branch split as an accident and consolidating it into one shared file. Every parallel run appending to one target at the end of its work is among the most reliable merge-conflict generators there is, and it would re-serialise exactly the parallel runs this tree exists to allow. The intakes are meant to come together at triage — shared, human, and on the default branch — and nowhere earlier.

One block, illustrative rather than real, in the shape every entry takes — as the intake file for the branch `feat/recent_searches_panel` would carry it. What belongs here is a harness or workflow problem the run hit, never a defect in the work the run was shipping. Its heading's run copy is the working copy the watcher prepares for one run:

```markdown
## The type-check wrapper is gated in a sibling run copy, so two tasks shipped unverified
- **category:** tooling-gap
- **evidence:** the profile entry for the wrapper matches the main checkout's path only, so both dispatches that ran it were denied; both tasks were committed on a review reading alone.
- **cost this run:** two of five tasks carry no type-check result.
- **hypothesis:** (guess) the entry predates runs executing outside the main checkout.
```

The heading states the problem in one line, and four fields follow it:

- **category** — one of the seven names below.
- **evidence** — what actually happened: the command, the agent session or the file, or a count and the files it was taken from. It holds no guess.
- **cost this run** — what the problem cost this run, such as a skipped phase, work done twice or a stall.
- **hypothesis** — optional: one line on the possible cause. It is a guess, not a finding.

The seven categories:

- **tooling-gap** — something the run needed and could not use or do: a command it could not run, a write it was refused, a test the environment blocked.
- **silent-failure** — a step that failed, was skipped or lost its result while the run went on or reported success: a phase skipped with no error, a file left out of a commit.
- **flow-efficiency** — redundant or wasted work: work done again after a resume, a reviewer that repeats another's findings.
- **optimization** — a measurement over the run's own work: a unit that needed three or more review rounds, a reviewer that ran and changed nothing, a commit that held no work file.
- **agent-contract** — an instruction that made an agent do the wrong thing, an agent's answer the run could not use, or a unit closed without a fix.
- **shared-state** — one branch's run touching what belongs to another: a file written in the wrong checkout, two runs colliding on a shared file.
- **convention** — a project convention that costs more than it gives, such as line numbers in a maintained document, which every edit above them makes wrong.

Every path an entry names — quoted command output included — is repo-relative: written relative to the checkout it sits in, never with the machine's home directory or a checkout's root in front of it, because this file is committed and merged into the default branch, where a path from one machine means nothing to any other reader and discloses that machine's layout. The flow host, on a headless run and on one typed in a terminal alike, takes this machine's paths out of the text as it writes the file.
