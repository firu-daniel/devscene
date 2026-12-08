### Task 3 — Restate gate 6a's report-only contract in docs/development.md and the check's header

**Goal:** Make every durable statement of gate 6a's grading say what Task 1 built. 6a still runs in every Run gates round and prints each hit. `scripts/run-gates.sh` prints its output under a `REPORT` line, counts it among neither the passes nor the failures, and names it in the closing `run-gates:` line. A hit is a finding for whoever is committing to fix before they commit, and it never changes the round's verdict. 6b and 6e are still read from their output and still fail on it.

**Depends on:** Task 1, which makes `scripts/run-gates.sh` grade 6a through `gate_report`. That helper prints `  REPORT 6a no machine paths — printed <n> line(s); report-only, never fails the round (<s> s)` followed by the output, records the unit `ok` in `<label>.gates.tsv`, and adds `reported, not graded: 6a no machine paths (<n> line(s))` to the closing summary: on the green `run-gates:` line, and as its own `run-gates:` line on stderr on a failing round. Quote those strings as Task 1 defines them. This task changes no script code.

**Story-wide constraints this task acts on.**
- **What 6a searches for does not change**, and `scripts/check-machine-paths.sh`'s code, exclusions and filters stay byte-identical. Its header's *"a pre-commit self-check rather than an audit"* sentence stays as written, because the change does not alter it.
- **No deferral citation.** Do not name a planned follow-up branch in `docs/development.md`. A deferral there must cite a numbered roadmap row (`.claude/context/conventions.md` → `## Documents of record`), and this branch adds none.
- **Measured records stay measured.** Where a paragraph records what a past run reported (*"Measured on the first self-adopting run … reports `FAIL 6a`"*), keep the measurement and add what the same hits print now. Never rewrite the observation.
- **Edit only the sites named under Work.** Every other prose mention of 6a in `docs/development.md` is deliberately unchanged. That covers the fenced `bash scripts/check-machine-paths.sh` block and the Gate 13 provision paragraph's *"and gate 6a skips all four"*. It also covers every dated record outside this file: `docs/sandbox-verification.md`, `docs/work-report-research/`, and `docs/analyze.md` → *"(g) Rejected: a gate tier for exact rows"*.

### Targets

- `docs/development.md` — §5's opening paragraph, the **Gate 6** section, the self-adoption paragraphs, the 6e paragraph, the *"mechanical half"* paragraph and the container-recipe paragraph.
- `scripts/check-machine-paths.sh` — its header comment only.

**Work:**

- [ ] `docs/development.md` → §5, the paragraph opening **"Nine of the sixteen run unattended"**. After the SKIPPED tool-leg sentences, add that gate 6a is **report-only**. Where it prints anything, the script prints its output under a `REPORT` line, counts it among neither the passes nor the failures, records it `ok`, and names it in the closing line as `reported, not graded: …`. A round's exit status never depends on it.
- [ ] `docs/development.md` → **Gate 6 — self-containment.**
  - Restate *"Those two must print nothing — and this is the one gate read from its **output**"* so it says three things: both commands are read from their output rather than their exit status, for the `grep` reason already given; the second (6b) must print nothing; and the first (6a) is a report — each line it prints is a hit to remove before committing, and in a Run gates round it is printed and never fails the round.
  - In the `bwrap` paragraph, change *"so an unreadable file still fails the gate"* to say that an unreadable file is still reported.
- [ ] `docs/development.md` → **"The `$HOME` half is a different matter"**. Keep *"Measured on the first self-adopting run … `scripts/run-gates.sh` reports `FAIL 6a`"*, and add one sentence: since 6a became report-only, the same hits print under `REPORT 6a` and the round's verdict does not move. In the **"Ignore the profile"** bullet, change *"Gate 6a then stays a print-nothing gate"* so it says that gate 6a then prints nothing again in this checkout. Keep the *"left open here"* conflict and both options as they are.
- [ ] `docs/development.md` → three more sites:
  - **The 6e paragraph ("A fifth command").** Change *"6a is red in a self-adopted checkout by design (above), so a new hit there is invisible to a "no new failure" reading"* so it says that 6a is report-only and prints in a self-adopted checkout by design (above), so a new hit there fails no round.
  - **"This gate is the mechanical half"**, whose closing clause is *"is what 6a and 6e hold the tree to"*. Change it so it says 6e holds the tree to it and 6a reports against it.
  - **"Why the recipe never spells the container user's home".** Change *"expected to pass gate 6a"* so it says that gate 6a is expected to print nothing there.
- [ ] `scripts/check-machine-paths.sh`, header comment only. Change three sentences that say 6a's output fails something:
  - *"so 6a would fail on its own output"* (`test_run_logs`) becomes: would report its own output on every round;
  - *"so 6a would otherwise fail on files that can never be committed"* (`scratch`) becomes: would otherwise report files that can never be committed;
  - the Output paragraph's *"which is output too, so the gate fails closed"* becomes: which is output too, so it is reported rather than read as silent.

  Leave *"the gate grades output, not status"* and every other line byte-identical.

**Verification:**

- Re-run `git grep -n -w -E '6a' -- '*.md' ':!harness-runs/**' ':!examples/**'` and `git grep -n -E 'self-containment gate|machine-paths|gate_silent' -- '*.md' ':!harness-runs/**' ':!examples/**'`. Every hit in `docs/development.md` is either one of the eight sites under Work, now reworded, or one of the two `docs/development.md` sites named as unchanged above. A hit outside that set is a site this plan missed: raise it, and do not edit it silently.
- `git diff -- scripts/check-machine-paths.sh` touches only lines that begin with `#`.
- `git grep -n 'pre-commit self-check rather than an audit' -- scripts/check-machine-paths.sh docs/development.md` still finds that sentence in both files.
- No sentence in `docs/development.md` still says that a 6a hit fails the gate or the round. Check with `git grep -n -E '6a.{0,40}(fail|red)|(fail|red).{0,40}6a' -- docs/development.md`. Any line it prints must be a measured record, such as the *"reports `FAIL 6a`"* measurement.

**Deviations from plan:**
- One clause in the Gate 6 paragraph was not named under Work and has been reworded: *"so without it a gate run would fail on its own log"* now reads *"so without it every gate run would report its own log"*. It is the prose twin of the `test_run_logs` header sentence Work rewrites, and it is the one remaining sentence saying that 6a output fails a run. The plan's `6a.{0,40}fail` grep does not catch it, because 6a is not named within 40 characters.
- The §5 sentence also quotes Task 1's `REPORT` line and its `reported, not graded: 6a no machine paths (<n> line(s))` summary item verbatim, and names `<label>.gates.tsv` as where `ok` is recorded. Plan wording was "names it in the closing line as `reported, not graded: …`".
- Verification bullet 3: `git grep -n 'pre-commit self-check rather than an audit' -- scripts/check-machine-paths.sh` matches nothing, at `HEAD` and after this change alike. The sentence is wrapped across two header lines (*"… a pre-commit self-check"* / *"rather than an audit …"*). Those lines are byte-identical to `HEAD`, so the claim rests on `git diff` (only the three planned header lines change) and not on that grep. The `docs/development.md` copy does still match.
- Verification bullet 4: the grep prints lines 165, 420 and 443, and none is a sentence saying a 6a hit fails. The matches are on *"failures"* (165), *"never fails the round"* (420) and *"credential passes it; and 6a"*, where "red" comes from "credential" (443). The *"reports `FAIL 6a`"* measurement does not match, because the grep is case-sensitive.
- Verification bullet 1: every `6a` hit in `docs/development.md` is one of the named sites or one of the unchanged sites (lines 165, 420, 430, 434, 443, 461, 2589, 2919). Line 3185 also matches, but only because the commit hash `0fdbf76a` contains `6a`. That is not a gate mention.
