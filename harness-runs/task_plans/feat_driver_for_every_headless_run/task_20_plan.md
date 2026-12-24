### Task 20 — Update the architecture document and the roadmap

**Goal:** `ARCHITECTURE.md` and `ROADMAP.md` describe the run driver as how every headless run works.

**Depends on:** Task 6, which makes every headless launch take the driver when it is ready.

**The facts to write from.** Every headless run, local or in a GitHub Actions job, starts with `devscene-run-driver`, and no setting turns it on. An engine session still follows where the driver could not start or handed over; a later branch removes that. The pilot (#159) shipped as an opt-in and is finished; the driver became the standard path on 2026-12-24.

### Targets

- `ARCHITECTURE.md`
- `ROADMAP.md`

**Work:**

- [ ] `ARCHITECTURE.md`, the paragraph on the sites that launch the agent CLI: the sentence opening *"The opt-in script-driven planning pilot added the run driver's, in local and job mode alike under `execution.scriptDrivenPlanning`"*. Say that the run driver, which starts every headless run in local and job mode alike, launches each node session, and keep the rest of the sentence. The table row it points to does not change.
- [ ] `ROADMAP.md`, the row *Script-driven planning pilot*: it stays **Done** and keeps its name, which other documents cite. Say in the past tense that it shipped as an opt-in, measured pilot, and that since 2026-12-24 every headless run starts with the driver.
- [ ] `ROADMAP.md`, the row *Script-driven autonomous flow*: it says the work follows the pilot *"if its cost comparison favours it"*. Say what is left instead: removing the engine session that still runs where the driver cannot start or hands over. It stays **Open**.

**Verification:**

- `git grep -n -i "scriptDrivenPlanning\|opt-in script-driven" -- ARCHITECTURE.md ROADMAP.md README.md llms.txt` prints nothing.
- `ROADMAP.md`'s only remaining use of *opt-in* for the driver is in the past tense, beside its date.
