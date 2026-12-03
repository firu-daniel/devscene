# Review — 02-monitoring-law-and-design.md
verdict: PASS

Checked: 12 repository claims and 14 web claims, 2026-12-03. Most of the repository claims hold. `scripts/lib/run-analytics.jq:263` (cost) and `:276` (`rate_limit_peak`) are exact. `scripts/remote-run.sh:280` (the provenance sentence naming the labeller) is right. `docs/github-issue-trigger.md:81`, `:117` and `:169` (`DEVSCENE_RUN_ACTORS`, the snapshot step) are right. `plugin/agents/statistics-plan-writer.md:8` is right. `docs/paid-team-layer-research.md` lines 206–210 and 232 (per-member attribution, budgets, seats counted from run starters) are right. `07-hosting-reconsidered.md` → `### 4.2 GDPR` exists. The real `harness-runs/run_analytics/chore_devscene_adopter_layout/run-analytics.json` has no login, user, author or email key, as claimed. Most of the web claims hold too:
- BAG 1 ABR 20/21, Rn. 30–31: the "objektiv geeignet" wording, "Auf die subjektive Überwachungsabsicht des Arbeitgebers kommt es nicht an" and Office 365 are verbatim. The Gesamtbetriebsrat holding is in Rn. 32–35, so it is primary, not a search summary.
- Romanian Law 190/2018 Art. 5 a)–e): all five conditions, including "nu mai mare de 30 de zile". The page shows no amendment to Art. 5.
- ArbVG §96(1) Z 3, L1222-4 and L2312-38: wording right.
- DX: "The default threshold is 3 individuals", the "requires DX support to re-enable" wording, and de-identification to "Hidden" for a Works Council agreement are all verbatim on docs.getdx.com/ic-metrics/.
- 1 ABR 46/15 matches the CMS note, including the sample-based milder means.
- 1 ABR 6/94: the anwalt24 excerpt carries "wenn der Überwachungsdruck auf die einzelnen Gruppenmitglieder weitergeleitet wird", and the court granted co-determination.
- C-65/23 (19 December 2024) and the follow-on EUR 200 award (BAG 8 May 2025, 8 AZR 209/21) match the commentary.
- C-683/21 (5 December 2023) matches its case details.
- EDPB 07/2020's "not necessary that the controller actually has access" is in the final executive summary.

No Must Fix. The verdict's legal spine holds: personal data, "objectively suitable", co-determination in DE, consultation in FR and RO.

## Must Fix

None.

## Should Fix

1. **Austria is understated: ArbVG §96a is missing.** The table says the consent right applies "only where dignity is touched" and that "Team-level defaults argue it is not". §96a(1) Z 1 separately requires works-council consent for "Systemen zur automationsunterstützten Ermittlung, Verarbeitung und Übermittlung von personenbezogenen Daten des Arbeitnehmers" beyond general personal and professional data. §96a(1) Z 2 covers "Systemen zur Beurteilung von Arbeitnehmern". Under §96a(2) the Schlichtungsstelle can replace that consent (https://www.ris.bka.gv.at/NormDokument.wxe?Abfrage=Bundesnormen&Gesetzesnummer=10008329&Paragraf=96a, fetched 2026-12-03). So a manager view over run records needs consent in Austria even if dignity is not touched. Unlike §96, the consent is replaceable. Fix the Austria row and drop "Team-level defaults argue it is not". The verdict's "likely in Austria" gets firmer, not weaker.

2. **The Amazon France Logistique outcome is now known, and it cuts against the inference drawn from it.** In Conseil d'État decision no. 492830 of 23 December 2025, the fine was cut from €32 million to €15 million (https://www.conseil-etat.fr/fr/arianeweb/CE/decision/2025-12-23/492830). The court annulled the Art. 6(1)(f) findings on the real-time "stow machine gun", "idle time" and latency indicators. It upheld the Art. 5(1)(c) minimisation breach for keeping every indicator for 31 days, plus the Art. 12, 13 and 32 breaches. Three changes follow:
   - Replace "I did not confirm this" with the decision.
   - Soften the inference that "granular, near-real-time per-person indicators … are the regulator's target". The highest French administrative court found those indicators lawful in that context.
   - Cite the upheld retention breach as direct support for rule 6 (short retention). Open question 7 can then close.

3. **1 ABR 22/99 is stretched.** That case concerned mystery-shopping tests by a third party at randomly chosen counters. There was no technical device, and the reports could not be linked to anyone (lexetius headnote and reasons). The file writes "Co-determination is denied only where …" and relies on the case for "a strictly aggregated view over teams large enough … may fall outside". That generalises a non-technical, untraceable case into a rule for team dashboards. State the facts of the case, and present the team-aggregate point as an analogy (Inference). Open question 3 should be reworded the same way.

4. **The verdict's confidence overclaims for German law.** It says "high on the GDPR and German law, which rest on primary texts". One of the verdict's load-bearing sentences, "Even team aggregates count when pressure reaches small teams (1 ABR 6/94)", rests on a headnote the body labels Unverified. My search found the same anwalt24 excerpt and the court's grant of co-determination, but no full reasons. Either keep that sentence with an explicit "Unverified" in the verdict, or say "high on §87(1) no. 6 and 1 ABR 20/21; medium on the group-pressure test".

5. **The vendor-role conclusion is labelled right in the body but stated flatly in the verdict.** §3.2 labels it correctly: Inference, Lawyer, with the EDPB 07/2020 and C-683/21 cautions. The verdict sentence "a local app with no data path keeps the maintainer out of the controller and processor roles" reads as fact, and its conditions are dropped. "Medium" confidence is right; the sentence should carry the conditions. Those are: no telemetry carrying record data, an offline key, no support exports, and no purpose fixed by the vendor. One more tension to name: rule 11 has the vendor state the purpose "in the product and the licence". §3.2 says that is exactly what raises the risk of controllership, so rule 11 points against §3.2's own caution. The file flags rule 11 for a Lawyer, but the verdict should name the tension too.

6. **The EU AI Act is missing.** Annex III point 4(b) makes "AI systems intended to be used … to monitor and evaluate the performance and behaviour of persons in such relationships" high-risk (https://artificialintelligenceact.eu/annex/3/). Deployers then have duties to inform workers. A Studio view computed deterministically from records is probably not an "AI system" (Inference). But any LLM-written summary, ranking or "insight" over a team's runs could make it one. Add a line that says so, and add a design rule: no model-generated evaluation of people. Without it, one plausible feature turns the edition into a high-risk system. **Lawyer.**

7. **Three repository citations are off.**
   - `docs/github-issue-trigger.md → ## 2., step 4`: step 4 ("The branch and the snapshot", line 117) sits under `## 1. What happens when an issue is labelled`. `## 2.` is "The branch name".
   - `scripts/remote-run.sh:825`: the `## Review by @<login>` comment is at line 823.
   - `plugin/agents/statistics-plan-writer.md:120` is the Trivial severity weight. The success-rate formula is at `:129`.

## Nice to Have

1. **Use the primary source for the Gesamtbetriebsrat point.** It is in 1 ABR 20/21 Rn. 32–35 on the BAG page the file already cites. Mark it Documented from that page, not from a "search summary". Rn. 35's reasoning matters for §4's last bullet. Central administration made monitoring across sites possible, so rule 4's signed *org-wide* policy may itself re-centralise competence. Say so beside open question 4.
2. **Add the attendance fields to rule 7.** `run.active_ms`, `idle_ms` and `host_suspended_ms` (present in the same `run-analytics.json`) carry an attendance signal and belong on the excluded-by-default list.
3. **Upgrade the Netherlands row with secondary sources.** Rendement, CMS NL and privacy-web.nl agree that WOR Art. 27(1)(l) covers systems "geschikt voor waarneming van of controle op aanwezigheid, gedrag of prestaties". Sub k (employee personal data) is a separate consent ground. Keep the row Unverified until the official text is read, but cite these.
4. **Name the source of 1 ABR 46/15's agreement.** The restrictions came from an Einigungsstelle-set Gesamtbetriebsvereinbarung. "despite a works agreement" is right but loses that detail, and the detail strengthens the point.
5. **Verify Recital 26.** It is one fetch from the same gdpr-info.eu site; the file leaves it Unverified.
6. **Note that L2312-38 is a ≥50-employee CSE attribution.** Smaller French companies owe the individual notice (L1222-4), not the CSE consultation.
7. **Trim to fit the brief.** The verdict has 9 sentences against the brief's 8 at most. The file is about 4,200 words; trimming §6's Swarmia detail or §3.3's enforcement paragraph would bring it under 4,000.
