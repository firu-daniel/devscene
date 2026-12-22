### Task 8 — Hold a round's closing block in `Observations`, out of every commit but the step's own

**Goal:** Let the run driver's `Observations` write a round's closing observations under the round's label, after this drive's own section, once each, and make sure no commit but the observations step's own ever lands that block half-written: the drive-end commit leaves it out, a killed drive does not recover it, and the next drive drops an uncommitted one it finds on disk.

**Where this task stops.** Which entries and which label text the step writes are Task 9's (`host/round_closing_observations.py` → `round_closing_entries`, `round_closing_label`); calling `add_closing` and committing with `--flip R5o` is Task 10's (`host/observations_step.py`). A task run's file behaves exactly as today: nothing here acts on a file holding no line opening `ROUND_LABEL_PREFIX`, and nobody calls `add_closing` on a task run.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/observations.py`
- `devscene-flow-host/tests/test_observations.py`

**Work:**

- [ ] **The label prefix and `add_closing`.** `ROUND_LABEL_PREFIX: Final = "# User-review fix round "`, the one spelling of the round label's opening; Task 9 imports it. `add_closing(self, label: str, category: str, problem: str, evidence: str, cost: str) -> bool` holds one entry under `label`, a line opening `ROUND_LABEL_PREFIX`. It refuses a label that does not, with `ValueError`, and builds the entry as `add` does, through `_block`. It adds nothing and returns `False` when the entry's rendered `## <problem>` line already sits in the label's block, which is either the lines after the line equal to `label` in what the file held before this drive, up to the next line opening `# `, or this drive's held entries under the same label. The same heading anywhere else in the file — a task run's block, an earlier round's, this drive's own section — does not count.
- [ ] **Where a held entry is written.** The file is what it held before this drive, then this drive's section, as today. Then each label's held entries, under that label's line where the earlier text holds it, at the end of its block as `_appended` inserts, and otherwise after this drive's section, as the label line, a blank line and the entries. Then the target's `closing_label`, as today. A held entry passes the same machine-path rewrite and scrub as every entry, and so does the label line.
- [ ] **What a held entry never reaches.** `_save_record` writes no held entry to the record, so a killed drive's next `start` recovers none. `finish` first drops every held entry not yet committed and rewrites the file without it, then commits as today, so the drive-end commit never holds a block the step did not commit. `commit(flip=…)`, the step's own, lands held entries like any other and marks them committed; `put_back` treats them like any other.
- [ ] **What `start` drops.** When the file on disk holds a line opening `ROUND_LABEL_PREFIX` that the file `HEAD` holds does not hold as a line (`records/git_tracked.py` → `committed_text`, `None` counting as no line), that line and every line after it up to the next line opening `# ` are dropped before the text becomes this drive's base, and the file is rewritten without them. Each drop is one log line, `DROPPED_LINE: Final = "observations: '{rel}': the uncommitted block '{label}' was dropped"`. A failure to read `HEAD`'s file is one `observations: ` log line and drops nothing. The docstring's rule states all of this, and *"Deliberately not covered"* adds: an engine session's own round block that a killed session left uncommitted is dropped as well, since a resumed session writes its own block again; and a label whose text changed between two drives is a second block.
- [ ] **`test_observations.py`**, each expected text a literal. `add_closing` puts the label and the entries after this drive's section and before a `# Task run (Phase D)` closing label when the target has one; a second identical call adds nothing and returns `False`; the same heading under `# Task run (Phase D)` and under an earlier `# User-review fix round 1 — earlier` block does not stop it; a label already in the committed text gains the entry inside its block. `finish` with a held, uncommitted entry commits a file without the block; after the step's `commit` lands, `finish` keeps it. The record never holds a held entry. `start` over a working file whose uncommitted round block `HEAD` does not hold drops it and logs `DROPPED_LINE`; a block `HEAD` holds is kept byte for byte; a label not opening `ROUND_LABEL_PREFIX` is a `ValueError`. Every existing case passes with its expectations unedited.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_observations.py` passes.
- `git diff -- devscene-flow-host/tests/test_observations.py` removes or changes no existing assertion.

**Deviations from plan:**

- **Assumption:** when `finish` drops an uncommitted held entry and the rewrite without it fails, `finish` commits nothing, since the file on disk may still hold the block; the record keeps the drive's own entries for the next drive, whose `start` drops the block. Reversible: one condition in `finish`.
- **Assumption:** the `add_closing` refusal reads `'<label>' is not a round label`; the plan names the `ValueError` but not its text. Reversible: one string.
- **Assumption:** the `HEAD` read failure's log line reads `observations: cannot read '<rel>' at HEAD: <cause>`; the plan fixes only its `observations: ` prefix. Reversible: one string. No case plants that failure; the plan's test list names none.
