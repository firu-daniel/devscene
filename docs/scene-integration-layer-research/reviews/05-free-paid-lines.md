# Review — 05-free-paid-lines.md
verdict: FAIL

Checked on 2026-11-29 against the working copy (`e0d47737`, cut from `39db386a`).

**Repository citations checked (18). All hold:**
- `.github/FUNDING.yml` (`github: firu-daniel`), and `gh api repos/firu-daniel/devscene`, which gives 2 stars and 2 forks.
- `devscene-flow-host/README.md:7` (the "own `devscene`-prefixed package" rule, and no bash walker) and `.claude/context/conventions.md:51`.
- PTL:
  - `## Decision` item 4: services first, and the accepted key-patch risk.
  - `### F5`: 281 commits.
  - `### The free / paid line` rule.
  - `### Enforcement without hosting` item 1, the Sustainable Use / FSL lead.
  - **Rejected: PolyForm.**, which gives no reason (`:271`).
  - "Move to B only if real leakage appears" (`:259`).
  - `## Each idea, assessed`: paid sandboxing dropped, and the Postgres adapter "Dropped as paid".
  - **One-way dependency.** (`:274`).
  - Roadmap #21.
- #425:
  - **Script-driven autonomous flow**: the headless default, decided 2026-11-23.
  - **Check node output and the stall watchdog**.
- `git rev-list --count 39db386a` gives 300, all by the maintainer.
- `harness-run-lib.sh`: 7,996 lines and 196 `hr_*` functions.
- 11 agents name `search_docs` in `tools:`.
- `devscene--v0.7.1` ships `run-analytics.sh`, `plugin/agents/statistics-plan-writer.md`, `cli/src/retrieval/` and `docs-retrieval-service/`.
- 0.7.1's `flow-walker.sh` is 629 lines, and its graph is `formatVersion: 1`.
- `docs/second-runtime-port-decision.md` headings `## 3.`–`## 5.`.

**Check 2, adapted: claims taken from forks 01–04 (23 checked against the revised forks).** These are faithful, with number and caveat intact:
- F02:
  - 1 / 6 / 35 modules;
  - the empty grep;
  - the 629-line format-1 walker;
  - "one hard coupling of fourteen".
- F03:
  - Neo4j ran 2018 to at least 2024, for $597,000 plus interest;
  - the PySimpleGUI quotes and the $150 a month;
  - Sidekiq's $50 × 33 (the "optional" caveat is kept) and Pro's roughly 140 copies;
  - Sponsors: about 40% from organisations, about 15×, a $1,430 cumulative mean (skew noted);
  - Babel at about half of $333k;
  - Borges and Valente: 3 of 4 of 791;
  - Marlow and Dabbish: "small 2013 sample" is kept;
  - three .NET relicensings with outcome unknown.
- F01: "probably small to none"; SQLite first, Postgres later.
- F04:
  - 300 of 300 commits;
  - PG 15–19 and advisory locks;
  - PLD and CRA, both still Unverified;
  - the DMCA window of 10–14 days.

No number appears that no fork sourced; the stars and forks figure was re-run above. No claim needs a web check, because the file makes no web claim that some fork does not hold. Four claims drift from their fork; they are under Should Fix.

## Must Fix

1. **Option 5 is ruled out beyond its evidence, and on two grounds the file itself contradicts** (§2 row 5, §3.5, Fork verdict).
   - **"Every flow on two execution paths … Two paths doubles that class of work."** #425 already keeps two paths. "Flows started from a terminal keep an orchestrator session that calls `flow-walker.sh` … unless a later milestone moves them" (`gh issue view 425`, **Script-driven autonomous flow**). §5 of this file says the same ("#425's split by start mode"). Option 5 changes *who* gets each path, not how many paths there are.
   - **"Removes GraphScene's public use" / "spends the showcase".** The orchestrated path walks GraphScene through `devscene-flow-walker` (F02 §3, and this file's own §3.5 premise), so the free path keeps GraphScene in public use.
   - **"The split withholds their engine" from solo headless users.** The watcher's default headless planning today is the orchestrator session. `scriptDrivenPlanning` is `"default": false` (`schemas/devscene.config.schema.json:373-376`, quoted in F02 §3). What option 5 withholds is the script driver, not an engine.
   - **"Conflicts with #425's decision."** #497 asks for option 5 to be weighed *as the alternative to* that decision, so citing the decision cannot rule it out.
   - **Change:** test the reading the file skips: free = orchestrator session plus `flow-walker.sh` over GraphScene; paid = the script-driven drivers that do not exist yet. Keep the costs that survive: the driver is the headless default in #425's plan; solo watcher and remote users would lose it; only future drivers can be closed; a fork can write a driver against the Apache host. Re-grade the option as **Open, weak** (or "disfavoured, on Inference"), and update the verdict's count of "four ruled out" to match.
2. **Option 6 is judged more harshly than outcome 10, on the same mechanism** (§2 rows 6 and 10, §3.6, Fork verdict).
   - Option 6 is "Ruled out" because "released wiring cannot be withdrawn" and "a fork restores it from 0.7.1".
   - Outcome 10 relicenses *every* future version, this wiring included. It is kept **Open**, with the same fork caveat ("Apache versions forkable for ever; new ones only by breach").
   - Both leave 0.7.x free and both charge only for later versions. "Reads as features taken back" is an Inference, and it applies to outcome 10 at least as much.
   - **Change:** grade option 6 like outcome 10, as open for future versions only and weak. Its costs: it reads as taking back, a fork restores the wiring from 0.7.1, and retrieval's TS backend must first be cut out of `cli/` (F02 §4). Alternatively rule out both on the same ground. Then fix the verdict's "four options outright".
3. **The verdict endorses a route this fork never assesses** (Fork verdict: "the 2026-11-24 order still stands: services first").
   - Services (PTL option C) gets no row, on the grounds that it "combines with every row" (§2, after the table). So it is never run through criteria (a)–(f), and no evidence is given for it.
   - What the forks hold on services:
     - Valsorda's retainers came with "an audience first" (F03 §3.2);
     - the CRA may count paid support as commercial activity (Unverified, F04 §5.1, noted only under outcome 9);
     - no fork measured demand for support (F03 open question 1);
     - the repository has 2 stars.
   - This is the scrutiny gap the brief names, applied to the route the verdict picks.
   - **Change:** add a services row, or a §3 entry, under the same six criteria. Or cut the verdict to "nothing here contradicts PTL's order", without endorsing it.
4. **"Licence revenue for a solo, self-hosted developer tool is unproven" (§3.9, verdict) contradicts F03.**
   - F03 §4.1 calls Sidekiq "the main documented success". It records Pro at $500 selling about $70,000 in a year (2012–13), "+75% in 2016", and "several thousand customers" now (Commercial FAQ, Documented). Sidekiq is a solo, self-run developer tool sold under a commercial licence.
   - What is unproven is narrower:
     - licence-required payment for the same code (PySimpleGUI failed; three cases unknown);
     - governance features;
     - any of it for an AI-agent harness with no audience yet.
   - As written, the sentence argues outcome 9 up beyond the evidence.
   - **Change:** "proven once, for features that save money at scale (Sidekiq); unproven for licence-required permission and for governance features".

## Should Fix

1. **Option 8's ground, "DevScene itself does not need it" (§3.8, verdict), is wrong for the RagScene half, which the file never treats.**
   - DevScene's opt-in Python retrieval backend already "keeps its index in a Postgres reached by connection string … a Postgres the operator runs" (`docs-retrieval-service/README.md:5`, `:7`). It ships in 0.7.1 (`git ls-tree devscene--v0.7.1` lists `docs-retrieval-service/pyproject.toml`).
   - So a customer-run Postgres already exists, free and Apache, and is DevScene's. That supports "not paid" on fact 3's ground, and shows the hosting answer working in practice.
   - **Change:** split the option. GraphScene store: DevScene does not need it, and it is a free extra after SQLite. RagScene index: already released free in a customer-run Postgres, so not sellable.
2. **The §2 row 8 claim "adapter trivially rewritten" contradicts F04 §5.2.** F04 calls the load "real but bounded": lock semantics behind poolers, migrations, CI on PG 15–19, two adapters kept equal. **Change:** "a fork may write its own against the open protocol".
3. **A caveat dropped (§3.10 item 1).** The item says "FSL, ELv2, Fair Core, Sustainable Use and SSPL do not charge internal team use". F04 §2.1 sorts ELv2 and FCL as unable to charge "outside key-gated code" and says they charge "only key-gated features". That is the EE-folder case. F04 also lists PolyForm Internal Use there. **Change:** restore "except key-gated features (ELv2, FCL)" and add PolyForm Internal Use.
4. **Labels promoted:**
   - §3.10 item 5 drops F04's "(Inference there, not re-checked)" on procurement and scanners making companies pay.
   - Item 4's "thin damages" is F04's Inference, but it sits under "(Documented, F04 §2.2)".
   - The "Evidence" bullet labels "went back to an OSI option within about one to four years" Documented, where F03 §2.1 has it under "Inference, for the large cases" (the dates themselves are Documented).
   - Item 2's relicensing right is stated by PTL `:272` (**No expiry.**), not F04 §1.

   **Change:** carry each label over as the fork gives it, and cite PTL `:272` for item 2.
5. **The Polar key check is filed under "Decision 1, no hosting" (§5 table).** F04 §4.5 files it under PTL's no-phone-home rule, not under hosting. **Change:** move it to its own row: "offline key only: Polar's online check breaks PTL's no-phone-home rule".
6. **Option 3's RagScene row, "configuration anyone can write: not sellable", is stricter than option 1's (d).** Option 1 also concedes "a renamed fork may lawfully write its own governance code against the Apache seams", and option 1 stays Open. **Change:** call the row "sellable only as shipped presets or evals, protected like option 1 by being first and better (Inference)", or give option 1 the same downgrade.
7. **Completeness: the one documented solo success sells scale and reliability features, and no option maps it.**
   - F03 §1.2 lists three kinds of thing the self-run precedents sell: governance, *scale and reliability* (Sidekiq), and integrations.
   - F03 §4.1 notes that Enterprise "paid for itself by cutting one $250-a-month dyno".
   - §3.1 cites only the governance kind ("mostly sell this").
   - **Change:** add one line on whether a "saves money at scale" line exists for DevScene. Candidates: per-repository budget caps and concurrency control from roadmap #21, which PTL already counts as team features. Say that no fork evidences it, if none does.
8. **Length: `wc -w` gives 4,705, against a target of about 2,000–4,000.** Cuts of about 800 words:
   - §3's (a)–(f) bullets restate the §2 table cell by cell. Keep each §3 entry to its grounds and its verdict.
   - §1's four facts are restated in §3.2, §3.6 and §3.10 item 3. Cite "fact n" instead of re-arguing them.
   - §5's PTL table: drop the rows that only say **Holds** with no new reason (decisions 3–4, "Move to B", the Postgres / TraceScene row).
   - The Fork verdict lists every option twice, once as ruled out and once as open. One list will do.

## Nice to Have

1. **§5 misses a second PTL lead that does not hold.** PTL → `### What a team pays for` says team use of the core can be made paid by relicensing "under PolyForm Small Business or FSL". On F04 §2.1, FSL cannot do that. **Change:** add it to the row that corrects `### Enforcement without hosting` item 1.
2. **Outcome 10 says "none of the charging forms is OSI".** One line on AGPL with a commercial exception would make the point complete. The forks mention it: Mattermost (F03 §1.2), and Redis and Elastic's return to AGPL (F03 §2.1). It is OSI-approved and the sole author needs no CLA for it. But it charges nothing for internal use, so it does not change the verdict.
3. **§3.11 says "It serves the job-search goal best of all eleven".** This is unlabelled, and options 7 and 9 also score "maximal" or "widens it" in column (e). **Change:** label it Inference and say "joint best with 9".
4. **Option 1's (e), "all code public", leaves out that the EE folder is source-available.** It carries part of the same "open-source label" cost that outcome 10 is marked down for (PTL decision 4: "never as 'open source'"). One clause would keep the two rows consistent.
5. **Option 2's "Ruled out as framed" was tested and holds.** The checks: F02's grep finds no link code; flow-walker on `dev` has no fallback (`devscene-flow-host/README.md:7`); the code is already Apache (F04 §4.3). No change.
