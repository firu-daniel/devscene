### Task 18 — Correct the remaining operator and maintainer documents

**Goal:** No other standing document says the driver hands a run over, or that gates never run unsandboxed where a repository has turned the sandbox off.

**Depends on:** Task 14. The facts to write from:

- A run the driver starts ends with the driver. An engine session runs only a launch whose driver could not start, and that run gets no end-of-run checks.
- With `sandbox.optOut` taken, the main checkout's profile has its sandbox off, the gate launcher answers `in-session`, and the run driver runs the gates itself, unsandboxed: the code the run wrote then runs with the environment the launcher was given and no sandbox. With the sandbox on, nothing a run wrote runs unsandboxed in a headless run, and a launcher that refuses parks the run.
- A docs phase found off while its entry is open parks the run; a committed target list that cannot be read closes the entry; an open `E` or `R4` is skipped.

### Targets

- `README.md`
- `ROADMAP.md`
- `docs/config.md`
- `docs/cli.md`
- `docs/sandbox-record.md`
- `docs/remote-execution.md`
- `docs/instruction-files.md`

**Work:**

- [ ] `README.md` (*"or hands the run over"*), `ROADMAP.md`'s row *Script-driven autonomous flow* (*"or hands over"*; the row stays Open), and `docs/remote-execution.md`: step **5. The run.** and the paragraph opening *"A job takes script-driven planning on the same terms as a local run"*, which name a driver that handed over or an engine session taking over at an open entry.
- [ ] `docs/config.md`: the `sandbox.optOut` row says what the opt-out does to a headless run's gates; the `endOfRunChecks` row and **What an `endOfRunChecks` entry's scripts must do.** drop *"or handed over"*.
- [ ] `docs/cli.md` §6: where it says a run under the generated profile never runs its gates unsandboxed, and that no such gate does, limit both to a profile with the sandbox on, and state what the driver does with it off.
- [ ] `docs/sandbox-record.md`: in the paragraph opening *"All four entries are written on every host"*, say who acts on `in-session`; in residual 13, limit *"The gates never run unsandboxed there"* to a host with the sandbox on. State the cost of the opt-out in the document's own residual form.
- [ ] `docs/instruction-files.md`: the three bullets opening *"On a headless round, the run driver runs"* that name the engine session starting at a later entry, at `RG` after `in-session`, or at `R5d`; keep each bullet's list of files a change must also edit, and add `host/docs_phase_off.py` and `host/ledger_skips.py` where the docs phase and the ledger's skip rules are named.

**Verification:**

- `git grep -nE 'or (handed|hands) (the run )?over' -- README.md ROADMAP.md docs/config.md docs/remote-execution.md` prints nothing.
- `git grep -nE 'never runs? (its gates )?unsandboxed' -- docs/cli.md docs/sandbox-record.md` shows only sentences limited to a sandbox that is on.
- Each file's headings are unchanged.

**Deviations from plan:**

- `docs/instruction-files.md` has four bullets opening *"On a headless round, the run driver runs"* that named a later engine session, not three; all four are corrected.
- `docs/cli.md` §6, **Four scripts run outside the sandbox, each in one spelling.**: its sentence on the opt-out said only that *"the run form runs as before"*; it now names the run driver as who starts it.
