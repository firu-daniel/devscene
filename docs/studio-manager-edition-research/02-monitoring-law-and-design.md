# Studio manager edition research — monitoring law and design

**Who reads this:** the maintainer deciding whether a manager edition of Studio can be sold in the EU, and whoever later designs its views. **It owns:** what GDPR and works-council law make of a view over DevScene's records; whether the vendor of a local desktop app is a controller or processor; how engineering-intelligence vendors handle the problem; and design rules that keep the view sellable. **It does not own:** the market and prices (fork 01), what other tools already show managers (fork 03), or the licence and form of Studio (fork 04). This is not legal advice; points that need a lawyer are marked **Lawyer**.

## How this was researched

All sources were retrieved on 2026-12-03. Statements are marked **Documented** (a source states it), **Inference** (my conclusion) or **Unverified** (only secondary sources, or sources disagree). Law-firm and database summaries are named as such; they count as secondary.

- **Repository.** I grepped `scripts/run-analytics.sh`, `scripts/lib/run-analytics.jq`, `scripts/remote-run.sh`, `plugin/agents/statistics-plan-writer.md`, `docs/github-issue-trigger.md` and `DEVSCENE_RUN_ACTORS`, and listed the key paths of one real `harness-runs/run_analytics/*/run-analytics.json`.
- **Primary legal texts.** GDPR Art. 4 and 88 and Recitals 26 and 78 (gdpr-info.eu); BetrVG §87 (gesetze-im-internet.de); BAG 1 ABR 20/21 (bundesarbeitsgericht.de); Conseil d'État no. 492830 (conseil-etat.fr); EU AI Act Annex III and Art. 26 (artificialintelligenceact.eu, an unofficial consolidation); Romanian Law 190/2018 Art. 5 (legislatie.just.ro); Austrian ArbVG §96 and §96a (ris.bka.gv.at); French Code du travail L1222-4 and L2312-38 (code.travail.gouv.fr).
- **Secondary.** Law-firm notes (CMS) and database excerpts (lexetius, anwalt24 via search snippets) for older BAG decisions and the CJEU cases.
- **Vendor pages.** DX docs and Swarmia help pages.
- **Failed or not opened.** wetten.overheid.nl (Dutch WOR) refused the fetch with a browser check. anwalt24.de returned 403. The CNIL page on the Amazon France Logistique fine is withdrawn. The WP248 DPIA criteria and the full WP249 text were not opened. No primary text of CJEU C-65/23, C-34/21 or C-683/21 was opened.
- **Searched, nothing found.** No court decision on Jira, GitHub or a developer-analytics tool under §87(1) no. 6; no works-council statement from Jellyfish or LinearB.

## 1. The question, answered in one paragraph

The maintainer asks: "We will be watching AI / DevScene work results and costs, not individuals, right? Though that work's branch can lead to the individual."

**Inference:** in law, the second half decides it. A branch that leads to a starter makes the run's figures personal data (§3), and German co-determination asks what a tool is *objectively suitable* for, not what it is said to watch (§4). So "we watch the AI" is a good product stance and purpose statement, not a legal exemption. The edition sells as a tool customers introduce under their own works agreement and GDPR assessment, with defaults that make agreement easy.

**This is not a burden peculiar to DevScene** (maintainer question, 2026-12-03). The GitHub data a team already keeps (commits, PRs, reviews, labels) is personal data in its own right. Claude Code, Copilot and Cursor admin analytics already report activity and spend per user and per day (`03-existing-manager-views.md` → its vendor table, Documented). **Inference:** the trigger is not that the data is new but that a new purpose and a new system arrive: GDPR purpose limitation (Art. 5(1)(b)) asks for a basis for reusing version-control data to give managers an overview, and German co-determination attaches to introducing a system that can monitor (§4), even when every record it reads already sits in GitHub. A company that has agreed GitHub and Copilot with its works council still needs that agreement extended to cover a new analytics tool. Every engineering-intelligence vendor sells under the same condition (§6), so the design rules in §7 are the category's price of entry, not a handicap. As a local app the edition is lighter than SaaS here: the data never reaches the vendor, who on the planned facts is neither controller nor processor (§3.2, **Lawyer**).

## 2. What DevScene's records carry that points to a person

| Record | Personal field or link | Source |
|---|---|---|
| `run-analytics.json` | No login. It holds the branch name, session timestamps (`run.first_at`, `run.last_at`), cost and token totals, `rate_limit_peak`, and refused network calls with their command lines. | Key paths of `harness-runs/run_analytics/chore_devscene_adopter_layout/run-analytics.json` (Documented); `scripts/lib/run-analytics.jq:263` (cost) and `:276` (`rate_limit_peak`) |
| Task prompt from an issue | A provenance sentence "naming the issue, the labeller, the label and the time" | `scripts/remote-run.sh:280`; `docs/github-issue-trigger.md` → `## 1. What happens when an issue is labelled`, step 4 (line 117) |
| User-review round file | One `## Review by @<login>` section per review, with the body verbatim | `scripts/remote-run.sh:823` |
| `branch_statistics/<branch>/statistics.md` | No login. It holds a success rate per branch: story points minus severity-weighted user-review issues | `plugin/agents/statistics-plan-writer.md:8`, formula at `:129` |
| `DEVSCENE_RUN_ACTORS` | The logins allowed to start, command, answer and review runs | `docs/github-issue-trigger.md:81`, `:169` |
| Git and GitHub | Commit authors, issue and pull-request authors, label actors and comment authors, all readable with `gh` | Inference |

**Inference:**
- **Branch names are linkable.** Joined with the issue's author or labeller, a branch names a person, so every run record is about whoever started or reviewed it.
- **The "AI metric" is a human metric.** The success rate subtracts the cost of issues *a human reviewer* found from the size of the task *a human* prompted.
- **The paid layer already names people.** `docs/paid-team-layer-research.md` → `### The free / paid line` lists "per-member attribution on a shared API key" and "Budget limits per member" (lines 206–210), and counts seats as "the distinct GitHub users who start runs" (line 232). These are per-person features by design.

## 3. GDPR

### 3.1 Is it personal data?

- **Documented.** Personal data is "any information relating to an identified or identifiable natural person". A person can be identified "directly or indirectly", including by an "online identifier" (Art. 4(1), https://gdpr-info.eu/art-4-gdpr/). A GitHub login is such an identifier (Inference).
- **Documented.** Pseudonymised data is still personal data. Under pseudonymisation the data "can no longer be attributed to a specific data subject without the use of additional information" (Art. 4(5), same page). Recital 26 says such data "should be considered to be information on an identifiable natural person", taking into account "all the means reasonably likely to be used" (https://gdpr-info.eu/recitals/no-26/).
- **Inference.** Replacing logins with "Developer A" in Studio is pseudonymisation, not anonymisation, as long as the same machine can call `gh` and see who opened the issue. Only aggregates that cannot be traced back to a person, or to a group small enough to identify one, leave GDPR. A team of three with one run in a week does not.

### 3.2 Who is the controller?

- **The customer is.** A controller "determines the purposes and means of the processing" and a processor "processes personal data on behalf of the controller" (Art. 4(7), 4(8), https://gdpr-info.eu/art-4-gdpr/, Documented). The company whose manager opens Studio decides why the data is read (oversight of AI-assisted delivery) and with which tool. **Inference:** the company is the controller, and its manager acts for it.
- **The vendor of a local app is, on the facts planned, neither controller nor processor.** Studio reads `gh` and `git` with the manager's own login and holds no backend (`_brief.md` → `## The idea under research`). Nothing reaches the maintainer, so the maintainer processes nothing "on behalf of" anyone. **Inference**, needing a **Lawyer** to confirm.
- **Two cautions keep that from being automatic.**
  - Commentary on the EDPB Guidelines 07/2020 says a controller does not need access to the data to be one (Unverified; law-firm summaries found by search, guidelines not opened).
  - In CJEU C-683/21 (5 December 2023), commentary reports that a body which commissioned an app could be a controller although it processed no data itself (Unverified; same kind of source).

  **Inference:** a general-purpose product sold to many customers, with no customer-specific purpose set by the vendor, is far from the commissioning case. The risk grows if the vendor fixes the *purpose* in the product, for example a built-in "low performer" report.
- **Where the vendor becomes a processor (Inference).** Each of these makes the maintainer a processor needing an Art. 28 contract, as `docs/scene-integration-layer-research/07-hosting-reconsidered.md` → `### 4.2 GDPR` already describes for hosting:
  - crash reports or telemetry that carry record content or logins;
  - a licence check that sends logins home (the offline signed key in `docs/paid-team-layer-research.md` → `### Enforcement without hosting` avoids this);
  - support sessions where the customer sends exported reports;
  - a hosted web dashboard or report sharing.
- **Producers are only encouraged.** Recital 78 says producers "should be encouraged to take into account the right to data protection" so that controllers can comply (https://gdpr-info.eu/recitals/no-78/, Documented). **Inference:** Art. 25 binds the buyer, who will ask: "can your tool be configured so that we comply?"

### 3.3 Lawful basis, transparency, DPIA

- **Basis.** Employee consent is weak (WP249, Unverified via law-firm summary), and §26(1) BDSG is widely read as inapplicable after CJEU C-34/21 (Unverified, commentary). **Inference:** the realistic basis is legitimate interest (Art. 6(1)(f)) or a works agreement under Art. 88.
- **Art. 88.** Member States "may, by law or by collective agreements, provide for more specific rules", and those rules "shall include suitable and specific measures to safeguard the data subject's human dignity, legitimate interests and fundamental rights, with particular regard to the transparency of processing … and monitoring systems at the work place" (Art. 88(1)–(2), https://gdpr-info.eu/art-88-gdpr/, Documented).
- **A works agreement is not a free pass.** In CJEU C-65/23 (19 December 2024) the Court is reported to have held that a works agreement must still meet Art. 5, 6 and 9 GDPR and is subject to full judicial review. Commentators also report a later BAG award of EUR 200 in damages for a test of HR software under a works agreement (Unverified, CMS and Heuking summaries via search).
- **Transparency.** Employees must be told before collection; Art. 13 and 14 apply (Inference from the GDPR's structure). France puts it in labour law (§5).
- **DPIA (Art. 35).** **Inference:** a view that scores people's work across repositories is likely to need one. The DPIA criteria commonly cited from WP248 include systematic monitoring, evaluation or scoring, and employees as vulnerable data subjects (Unverified; WP248 not opened). **Lawyer** for whether a team-level-only configuration falls below the threshold.
- **Enforcement: retention, more than granularity.** The CNIL fined Amazon France Logistique €32 million in December 2023 for its warehouse performance tracking. The Conseil d'État cut the fine to €15 million (decision no. 492830, 23 December 2025, https://www.conseil-etat.fr/fr/arianeweb/CE/decision/2025-12-23/492830, Documented). It annulled the finding that three real-time per-person indicators ("stow machine gun", "idle time", latency) lacked an Art. 6(1)(f) basis. It upheld the minimisation breach for keeping "chacun des indicateurs litigieux sur une durée longue de 31 jours", and the Art. 12, 13 and 32 breaches. **Inference:**
  - Per-person indicators are not unlawful as such when they meet a real need.
  - Long retention and weak information are what was upheld. This supports rule 6 (short retention) and rule 10 (notices) below.

### 3.4 The EU AI Act

- **Documented.** Annex III point 4(b) lists as high-risk "AI systems intended to be used … to monitor and evaluate the performance and behaviour of persons in such relationships" (work-related relationships) (https://artificialintelligenceact.eu/annex/3/). Employer deployers must "inform workers' representatives and the affected workers" before putting such a system into use at the workplace (Art. 26(7), https://artificialintelligenceact.eu/article/26/). The site is an unofficial consolidation, and I did not check when the Annex III duties apply.
- **Inference.** A Studio view computed deterministically from records is probably not an "AI system". An LLM-written summary, ranking or "insight" about people or teams over the runs could make it one, and so a high-risk system with provider duties for the maintainer (**Lawyer**). Design rule 12 below excludes this.

## 4. Germany: works-council co-determination

- **The rule.** The works council co-determines on "Einführung und Anwendung von technischen Einrichtungen, die dazu bestimmt sind, das Verhalten oder die Leistung der Arbeitnehmer zu überwachen" (BetrVG §87(1) no. 6, https://www.gesetze-im-internet.de/betrvg/__87.html, Documented). Without its agreement, or a ruling of the conciliation committee, the employer may not introduce the tool. CMS reads this as use being "unzulässig" without a works agreement (https://cms.law/de/deu/legal-updates/ki-transformation-und-betriebsrat-mitbestimmung-richtig-gestalten, 21 July 2026, law-firm note).
- **"Objectively suitable" is what counts, not intent.** "Zur Überwachung „bestimmt" sind technische Einrichtungen, wenn sie objektiv geeignet sind …; auf die subjektive Überwachungsabsicht des Arbeitgebers kommt es nicht an." Office 365 was held to be such a device because the data it generates "können für eine Leistungs- oder Verhaltenskontrolle der Arbeitnehmer genutzt werden" (BAG 8 March 2022, 1 ABR 20/21, Rn. 30–31, https://www.bundesarbeitsgericht.de/en/entscheidung/1-abr-20-21, Documented). The same decision gave competence to the *central* works council (Gesamtbetriebsrat), because central administration of the tool made monitoring across sites possible (Rn. 32–35, same page, Documented).
- **Evaluating existing data counts.** Later courts cite BAG 14 September 1984, 1 ABR 23/82, as holding that the mere technical *processing* of behaviour and performance data is monitoring (Unverified, via search). **Inference:** a view over data already in GitHub is still a new technical device; an agreement covering GitHub does not cover it.
- **Team-level data is not automatically safe.** Evaluating performance data of a work group "in ihrer Gesamtheit" is monitoring when "der Überwachungsdruck auf die einzelnen Gruppenmitglieder weitergeleitet wird" (BAG 26 July 1994, 1 ABR 6/94, headnote via search excerpt, Unverified). In BAG 18 April 2000, 1 ABR 22/99, co-determination was denied for mystery-shopping tests run by a third party at random counters, with no technical device. The reason given was that the employer "die Ergebnisse nicht mit einzelnen Arbeitnehmern oder Gruppen von Arbeitnehmern in Verbindung bringen kann" (https://lexetius.com/2000,4332, database copy). **Inference, by analogy only:** truly untraceable aggregates may fall outside. That case involved no technical device, so it is not a rule for team dashboards.
- **Proportionality caps what even an agreement can allow.** In BAG 25 April 2017, 1 ABR 46/15, a "Belastungsstatistik" compared each claims handler with the group average. It was unlawful despite a central works agreement set by the conciliation committee, anonymised comparison data and restricted access, because "ein Rückschluss auf die Leistung jedes einzelnen Arbeitnehmers möglich" remained. A sample-based analysis would have been a milder means (https://cms.law/de/deu/legal-updates/unzulaessige-technische-ueberwachung-durch-eine-belastungsstatistik, law-firm summary).
- **The AI-tool exception is narrow.** ArbG Hamburg (16 January 2024, 24 BVGa 1/24) found no §87(1) no. 6 right where staff used ChatGPT on *private* accounts in a browser: the employer gained no access to the usage data (LTO, CMS and beck-aktuell summaries via search, Unverified). **Inference:** the opposite holds for the manager edition. Its whole point is to give the employer access to agent-usage and outcome data.

**Inference, for the maintainer's question:**
- A manager edition that can show runs by branch, and a branch by starter, is objectively suitable to monitor performance. In a German company with a works council, it is co-determined. No wording ("we watch the AI") changes that.
- A strictly aggregated view over teams large enough that no pressure reaches a single member *might* fall outside, by analogy with 1 ABR 22/99. Few DevScene teams are that large, and the drill-down to a branch is the edition's value.
- So the product should assume co-determination and make agreement cheap, not try to escape it.
- Per-machine installs suggest local works councils are competent per site. A signed *org-wide* policy (rule 4) may itself re-centralise competence under Rn. 35's reasoning (**Lawyer**).

## 5. Romania and other markets

| Country | Rule | What it means for the edition | Status |
|---|---|---|---|
| **Romania** | Law 190/2018 Art. 5 applies "În cazul în care sunt utilizate sisteme de monitorizare prin mijloace de comunicații electronice și/sau prin mijloace de supraveghere video la locul de muncă". Processing for the employer's legitimate interests is then allowed only if: a) the interests are "temeinic justificate" and prevail; b) the employer gave "informarea prealabilă obligatorie, completă și în mod explicit"; c) it "a consultat sindicatul sau, după caz, reprezentanții angajaților" before introduction; d) less intrusive means were tried and failed; e) storage is proportionate, "dar nu mai mare de 30 de zile", except where law provides or in "cazurilor temeinic justificate" | Consultation, not consent. A 30-day retention ceiling applies *if* reading GitHub records counts as "monitoring by electronic communications" | Documented (https://legislatie.just.ro/Public/DetaliiDocument/203151, base form, amended 2019). Scope: **Lawyer** |
| **Austria** | ArbVG §96(1) Z 3 needs works-council consent for control systems "sofern diese Maßnahmen (Systeme) die Menschenwürde berühren". Separately, §96a(1) needs consent for "Systemen zur automationsunterstützten Ermittlung, Verarbeitung und Übermittlung" of employee personal data beyond general personal and professional data (Z 1), and for "Systemen zur Beurteilung von Arbeitnehmern" (Z 2). Under §96a(2) the Schlichtungsstelle can replace that consent | §96a consent is needed even where dignity is not touched, and the Schlichtungsstelle can replace it. §96 adds itself only if drill-down touches dignity | Documented (ris.bka.gv.at, `…&Paragraf=96` and `…&Paragraf=96a`) |
| **France** | "Aucune information concernant personnellement un salarié ne peut être collectée par un dispositif" not first disclosed to him (L1222-4). The CSE "est informé et consulté, préalablement à la décision de mise en œuvre dans l'entreprise" of means of monitoring employees' activity (L2312-38, a duty of the CSE in companies with at least 50 employees) | Prior notice to each employee everywhere. Prior CSE consultation from 50 employees. No veto | Documented (https://code.travail.gouv.fr/code-du-travail/l1222-4, …/l2312-38); the 50-employee threshold comes from the section heading cited by preventionbtp.fr (Unverified) |
| **Netherlands** | WOR Art. 27(1)(l): works-council consent for arrangements aimed at, *or suitable for*, observing or checking attendance, behaviour or performance. Sub (k), employee personal data, is a separate consent ground | A consent right with a suitability test like Germany's | **Unverified**: the official page refused the fetch. Practice notes agree (rendement.nl, cnv.nl, dirkzwager.nl, via search) |
| **Italy** | Statuto dei lavoratori Art. 4 on remote monitoring | Not checked | Not researched |

**Inference:** across the large EU markets the pattern is the same. Employees must be told in advance, and representatives must be consulted (FR, RO) or must agree (DE, AT, and NL by secondary sources). None of these bans the tool. Each makes the buyer do paperwork before switching it on, and the vendor that hands over that paperwork shortens the sale.

## 6. How engineering-intelligence vendors handle it

- **DX** documents a "system metrics anonymity threshold": "The default threshold is 3 individuals". Individual-contributor breakdowns are limited by role, with an option where "No users can view IC metrics. Once selected, this setting requires DX support to re-enable". It also offers de-identification "for organizations that need to de-identify individual metrics based on region or policy requirements (such as a Works Council agreement)": "DX replaces all identifying information for protected users with the label "Hidden" across reports" (https://docs.getdx.com/ic-metrics/, Documented).
- **Swarmia** positions itself against individual ranking. Yet it ships a per-person "Developer Overview" that "combines activity from issues and PRs to visualize what each developer has worked on". An organisation that does not want individual views must email the vendor to switch it off (https://help.swarmia.com/coach-software-developers, Documented).
- **Jellyfish and LinearB.** No works-council or anonymisation material was found (searched in English and German).
- **Inference:**
  1. The market's answer is configuration, not avoidance. Vendors keep individual views and add a locked "off" switch, a minimum group size and de-identification, aimed at works-council agreements.
  2. A hosted vendor can lock the switch on its server. A desktop app can lock it only through a policy the manager cannot edit.
  3. No vendor found publishes a ready "works-council pack". That is a gap a small vendor could fill (**Unverified** that none exists; I searched only the five named vendors).

## 7. Design rules that keep it sellable

Each rule is an **Inference** from §3–§6 unless marked.

1. **The run is the unit; the person is never a column.** No leaderboards, no per-person success rate, no per-person cost ranking. Aggregate by repository, team and time. 1 ABR 46/15 shows that ranking individuals against a group average fails even with an agreement.
2. **Minimum group size, enforced.** Suppress any aggregate covering fewer than *k* distinct starters, with *k* set by policy. DX's default is 3; a works agreement may ask for 5 or more.
3. **Drill-down is a policy switch, off by default.** Branch, starter and reviewer names appear only if the org policy allows it. With drill-down off, show branch-level outcomes without logins, and do not link to the issue or pull request.
   Offer hashed branch labels in that mode, since titles identify people; this is pseudonymisation, still personal data (Art. 4(5)).
4. **Policy that the manager cannot quietly change.** Read the policy (k, drill-down, retention, which metrics) from a signed file or from a protected file in a repository whose changes the works council can see. Show the active policy on every screen. DX answers the same question with a support-only re-enable.
5. **No vendor data path.** No telemetry carrying record content or logins, an offline licence check, and crash reports scrubbed of record data. This keeps the maintainer out of the controller and processor roles (§3.2). A hosted dashboard or report sharing breaks it and brings the duties in `07-hosting-reconsidered.md` → `### 4.2 GDPR`.
6. **No own store; short-lived exports.** Compute views from GitHub on demand. Cached or exported reports expire under a configurable retention, 30 days by default, to match Romania's Art. 5(e) ceiling where it applies. The Conseil d'État upheld a minimisation breach for 31-day retention of per-person indicators (§3.3).
7. **Exclude person-revealing operational fields by default.** These are `rate_limit_peak` on personal subscriptions, refused-command lines, the attendance-like `run.active_ms`, `idle_ms` and `host_suspended_ms`, and session timestamps at minute resolution. Weekly buckets carry the delivery signal without the attendance signal.
8. **Symmetry.** Anything a manager can see about runs, the people who started them can see too, in the free Studio. This lowers the "Überwachungsdruck" 1 ABR 6/94 turns on.
9. **Per-member cost and budgets are a separate, opt-in module.** The paid line's "per-member attribution" and "budget limits per member" (`docs/paid-team-layer-research.md:210`) are individual monitoring by design. Ship them behind their own flag, so a works council can agree to the team view without them.
10. **Ship the paperwork.** Each piece maps to a buyer duty in §3–§5:
    - a functional description listing every field read and every evaluation possible;
    - a DPIA template;
    - an employee notice (Art. 13, L1222-4, Law 190/2018 Art. 5(b));
    - a model works-agreement annex covering purpose, *k*, drill-down, retention, access roles and the prohibition on individual appraisal.

    **Lawyer** to draft; the vendor publishes it, the customer signs it.
11. **Restrict use in the licence without fixing the customer's purpose.** A clause forbidding use for individual performance appraisal cannot be enforced technically, but it gives the works council a hook. It pulls against §3.2, where a vendor that fixes the purpose moves toward controllership, so it should restrict use rather than define purpose (**Lawyer**).
12. **No model-generated evaluation of people.** No LLM summary, ranking or "insight" about individuals or teams. This keeps Studio out of AI Act Annex III 4(b) (§3.4). LLM help that explains a single run's record to its own starter is a different case, and needs a **Lawyer** before it ships.

**Inference on sellability:** rules 1–12 give a works council what an agreement needs (CMS recommends framework agreements for IT and AI tools). Rule 4 is the hardest for a desktop app and the one a works council will test first.

## Open questions

1. Does a desktop app with no data path back to the vendor make the vendor neither controller nor processor, given EDPB 07/2020 and CJEU C-683/21? Who answers: **Lawyer** (EU data protection).
2. Is reading GitHub records through `gh` "monitoring by electronic communications" under Romanian Law 190/2018 Art. 5, so that its 30-day ceiling applies? Who answers: **Lawyer** (Romanian), or an ANSPDCP opinion.
3. Can a team-level-only configuration with *k* ≥ 5 fall outside BetrVG §87(1) no. 6? 1 ABR 22/99 is only an analogy (no technical device), and 1 ABR 6/94's pressure test may still catch small teams. Who answers: **Lawyer** (German labour law).
4. With per-machine installs, is the local or the central works council competent? Does a signed org-wide policy re-centralise competence under 1 ABR 20/21 Rn. 35? Who answers: **Lawyer**; a pilot customer's works council.
5. Will a works council accept a signed policy file as a sufficient lock, compared with a hosted vendor's server-side switch? Who answers: a test with two or three German companies that have works councils.
6. Does any engineering-intelligence vendor already publish a works-council pack, and what does it contain? Who answers: asking DX, Swarmia and Faros sales directly.
7. When do the AI Act's Annex III duties apply, and would any planned Studio feature be an "AI system"? Who answers: a check of the Official Journal text and any later amendment, then a **Lawyer**.
8. Dutch WOR Art. 27(1)(l) and Italian Statuto Art. 4: exact text and application to developer analytics. Who answers: a re-fetch of the official texts, then a **Lawyer** for each.

## Fork verdict

The maintainer's framing does not hold in law. Every run links to a branch, a labeller, a reviewer and logins, so its figures are personal data, and a view that can drill from a run to its branch is "objectively suitable" to monitor performance under BetrVG §87(1) no. 6, whatever it is said to watch (BAG 1 ABR 20/21). Team aggregates may still count when pressure reaches the members of small teams (1 ABR 6/94, from a headnote excerpt only). So the edition needs works-council agreement in Germany and Austria (ArbVG §96a), probably in the Netherlands, and prior notice and consultation in France and Romania. None of this blocks a sale: the customer is the controller, and the maintainer likely stays out of the controller and processor roles only while there is no telemetry carrying record data, the licence key is checked offline, no support exports are taken and the vendor fixes no purpose; that last condition pulls against rule 11's appraisal clause. DX's de-identification and anonymity threshold show the market sells through these constraints by configuration. The edition stays sellable if the team is the unit, a minimum group size is enforced, drill-down and per-member cost sit behind a lockable policy, no model evaluates people (AI Act Annex III 4(b)), and a works-council pack ships with it; the lockable policy is the open design risk for a desktop app. Confidence: high on GDPR, §87(1) no. 6 and 1 ABR 20/21; medium on the group-pressure test, the vendor role and Romania's scope; low on the Netherlands and the markets not checked.

## Review response

| Finding | Outcome |
|---|---|
| SF1 Austria §96a missing | Applied. §96a(1) Z 1–2 and (2) verified on ris.bka.gv.at; Austria row rewritten, "team-level defaults argue it is not" dropped; verdict says Austria needs agreement |
| SF2 Conseil d'État Amazon ruling | Applied. No. 492830 verified: fine cut to €15 million, indicator findings annulled, 31-day retention and Art. 12/13/32 upheld. Inference softened, rule 6 cites it, open question 7 replaced |
| SF3 1 ABR 22/99 stretched | Applied. Facts of the case stated; the team-aggregate point is now an analogy (Inference); open question 3 reworded |
| SF4 German-law confidence | Applied. Verdict marks 1 ABR 6/94 as a headnote excerpt; confidence split into high (§87, 1 ABR 20/21) and medium (group-pressure test) |
| SF5 Vendor role stated flatly; rule 11 tension | Applied. Verdict carries the four conditions and names the rule 11 tension; rule 11 now says the clause should restrict use, not define purpose |
| SF6 EU AI Act missing | Applied. Annex III 4(b) and Art. 26(7) verified (unofficial consolidation); new §3.4, rule 12 and open question 7; application date left open |
| SF7 Three repository citations | Applied. `## 1.` step 4, `remote-run.sh:823`, formula at `statistics-plan-writer.md:129` |
| NH1 Gesamtbetriebsrat from primary source | Applied. Rn. 32–35 cited as Documented; Rn. 35 re-centralisation point added to §4 and open question 4 |
| NH2 Attendance fields in rule 7 | Applied. `run.active_ms`, `idle_ms`, `host_suspended_ms` added |
| NH3 Netherlands secondary sources | Applied in part. Practice notes cited (rendement.nl, cnv.nl, dirkzwager.nl via search) and sub (k) noted; row stays Unverified |
| NH4 Source of the 1 ABR 46/15 agreement | Applied. Central works agreement set by the conciliation committee |
| NH5 Verify Recital 26 | Applied. Fetched and quoted |
| NH6 L2312-38 threshold | Applied in part. The 50-employee point is added, but marked Unverified: the official page's section heading was not opened, only a secondary copy |
| NH7 Trim to fit | Applied. The verdict is 8 sentences. §1, §3.2's Recital 78, §3.3's basis, the 1984 case, Swarmia's and Jellyfish's detail and the Romanian Labour Code row were cut to make room for Austria, the AI Act and the Conseil d'État |
