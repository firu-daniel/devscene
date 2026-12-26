# Review — 02-infrastructure-and-regional-stories.md
verdict: FAIL
Checks run 2026-12-18: about 65 outside pages opened (over 40 of them cited in the file), 12 searches, 3 repository citations. GitHub star counts at past dates come from Wayback Machine copies.

## Must Fix

1. **Fork verdict: "The most relevant path is the one shown by SuperPlane, E2B and e2e: publish one focused open-source piece, get noticed by developers, then raise from CEE-focused funds".** Only E2B shows that order.
   - *SuperPlane:* the investor's published reason is the founders' record with Semaphore. The same article names Confluent as "lead design partner" and talks with over 100 companies ([IT Brief](https://itbrief.co.uk/story/superplane-raises-usd-2-6-million-for-ai-ops-platform)). No source says developer notice won the round. §2.5 itself says the record "was the ticket".
   - *e2e:* Y Combinator and a $1.2M pre-seed came first, with 50+ clients and a closed product. The open-source launch came after both.
   - **Change:** describe three paths: record plus a design partner (SuperPlane); adoption after years of failure (E2B); accelerator and clients, then open source (e2e). Say that only E2B's is open to someone with no record and no customers, and that it rests on one viral demo.

2. **Missing case that changes the verdict: Tolgee (Brno, open-source localization, open core).** Documented in [Seedstrapped](https://seedstrapped.substack.com/p/raised-500k-got-married-and-turned). The author is the investor who made the deal, so label it as his account.
   - Built from 2019 as Jan Cizmar's master's thesis; company since March 2021 with Marketa Cizmar; a third co-founder joined months later. First-time founders with no network.
   - Venture funds "ghosted them for almost 3 years", sceptical of open source. They paid themselves nothing and stopped trying at the start of 2024.
   - Flying Founders then wrote to them on LinkedIn. €500K in August 2024, at about €6K monthly revenue, about 70 paying customers and a team of 4. They had capped the equity sold at 20%. First customers came from Reddit and self-hosting; now profitable.
   - This is the closest CEE match in the review to a first-time founder with an early open-source tool. It cuts against "publish, get noticed, raise from a CEE fund", and adds a route the file lacks: paying customers first, then a small investor that wants profit.
   - **Change:** add it to §3, §4, §5 and the verdict. It was not solo.

3. **SuperPlane "Earns now: Hosted version planned", "Not yet earning on record" (§5); "Promised: a hosted version" (§2.5).** Out of date. The [live pricing page](https://superplane.com/pricing/) sells Team at $20 per seat a month plus usage, pay-as-you-go, and Enterprise with self-hosting. Hosted machines are billed "at our machine rates, no markup". The repository also has an `ee/` folder under a [commercial licence](https://raw.githubusercontent.com/superplanehq/superplane/main/ee/LICENSE), first committed 2026-10-06, so "Apache-2.0" alone is incomplete.
   - **Change:** record seats plus an enterprise licence, with compute passed through at cost. Revenue itself is still not on record. This is the nearest case to F2, and it answers the maintainer's compute question better than any row in the table.

## Should Fix

1. **"A regional fund was the usual first door" (verdict; §3.5).** Overstated.
   - The sample was picked for being CEE companies that raised, which makes regional funds likely. Say so beside the claim.
   - "Fund or angel" in §3.5 becomes "fund" in the verdict.
   - e2e's first money was Y Combinator. E2B had won a Pioneer accelerator competition, which led to its US company, by 2020. Tolgee was refused by venture funds for three years.
   - **Change:** "a regional fund or angel took part in the first named round of most of these five".

2. **E2B, §5: "1,000 stars five months before".** An earlier figure standing in for the state at the round. The repository had [5,390 stars on 2023-08-31](https://web.archive.org/web/20230831134732/https://github.com/e2b-dev/e2b), days before the September round, and a team of four ([CzechCrunch](https://cc.cz/umela-inteligence-bude-v-jadru-vsech-aplikaci-cesky-startup-s-ni-pracuje-a-ziskal-pres-50-milionu/)). **Change:** use these; they raise the bar the case sets.

3. **E2B, §5: "What decided it: Not published".** It is published. In the same CzechCrunch article, Kaya's Karel Zheng cites the potential of AI agents and a team able to find its way in a fast-changing field. Angel Juraj Masár cites the founder's skill, the right market and speed. **Change:** quote them.

4. **SuperPlane, §2.5: "Stars at the round: no evidence found"; open question 2.** Its own site showed [4.4k on 2026-07-31](https://web.archive.org/web/20260731152621/https://superplane.com/), five weeks after the 2026-06-24 announcement. **Change:** give that as the nearest dated figure, and warn that today's 10,595 is not the state at the round. Add the Confluent design partnership.

5. **dotCloud, verdict: "the only company funded in a state like the Scene libraries' today".** The likeness is narrower than that. Hykes describes a "little founding team", three years of work, prototypes from 2007 to 2009 and consulting income ([Kubelist](https://www.heavybit.com/library/podcasts/the-kubelist-podcast/ep-36-the-docker-story-with-solomon-hykes)). He also says YC made them "basically pivot", so the tooling was not what later investors backed. **Change:** say it matches on users and revenue only, not on team, and that the first product was dropped.

6. **Docker pivot figures cite the wrong page.** The $5M in the bank, $300K a month, about $1M ARR and "more of a morale thing" are in the Kubelist interview. The YC page has only "sixth attempt" and "weren't all in". It also says people were laid off, which the file omits. **Change:** split the citation and add the layoffs.

7. **Daytona, §3.3: state and investors incomplete.** Its own post says large enterprises were already "paying customers—generating real revenue", some in the Fortune 500. It names 500, Tiny.vc, Silicon Gardens and Firestreak as investors ([Daytona](https://dev.to/daytona/daytona-raises-2m-in-pre-seed-19ba)). **Change:** add both; "closed beta" alone makes the round look earlier than it was.

8. **e2e, §3.4: the two rounds run together.** The pre-seed came from Y Combinator, AIP Seed, Eight Capital, Script Capital and angels including Guillermo Rauch. Credo, Kaya, Point Nine, Baobab and Script Capital led only the seed. The founders' open-source record is also understated: libraries with millions of downloads ([YC](https://www.ycombinator.com/companies/e2e)). **Change:** list investors per round and add the record.

9. **Coolify, §4: "I found no checked revenue figure"; open question 4.** It publishes one. [Open Collective](https://opencollective.com/coollabsio) lists hosted services at about $15K+ a month, GitHub Sponsors about $4,500 and Open Collective about $1,200 (undated, self-reported). The company is Hungarian, with one founder, who went full time in July 2022 ([profile](https://github.com/sponsors/andrasbacsai)). **Change:** add these and close the question. It is the only one-founder CEE case in the file, and hosting earns more than twice what donations do.

## Nice to Have

1. **Solo founders, §6 point 3.** True of this set, but a counter-example exists outside CEE: Better Auth, an open-source library by one Ethiopian founder still writing most of the code, raised about $5M from Peak XV, Y Combinator and others in June 2025, at a claimed 15,000+ stars and 150,000+ weekly downloads ([TechCrunch](https://techcrunch.com/2025/06/25/this-self-taught-ethiopian-dev-built-an-authentication-tool-and-got-into-yc/)). Add one line, or pass it to fork 03.
2. **Weaveworks and Wing Cloud** raised $61M and $20M and then closed. They are failures to last, not failures to raise. Split the §4 table, so that Tolgee, dotCloud and E2B carry the second point.
3. **e2e downloads** are called self-reported. npm's count for the package `e2e` is about 2.26M from 2026-10-01 to 2026-11-03 ([npm](https://api.npmjs.org/downloads/range/2026-10-01:2026-11-03/e2e)), which supports "over 1M".
4. **Length:** about 4,700 words against a 4,500 ceiling. Muck Rack, RebelDot and Mozilla can be cut to make room for Tolgee.

**Solo CEE founder with an early open-source tool:** four searches found none that raised equity. That is a limit of the search, not proof. One regional fund reports that 26% of its 2026 CEE applicants were solo, and says this does not show who gets funded ([BADideas](https://badideas.fund/answers/solo-founder-cee)).

Verified as stated:
- **dotCloud / Docker:** failed raise in France, YC as "last chance", 20 YC companies in alpha, $800K angels, Greylock's $15M, the $35M recapitalisation, "unsolicited" $105M, sandbox price.
- **SuperPlane:** amount, date, Credo as lead, team of nine, the Credo quote (shortened). **Semaphore:** no outside money, about 40 people.
- **E2B:** rent, Brockman reshare, US company in 2020, failed YC attempts, Kaya and Decibel as leads. **e2e:** YC spring 2026, 50+ clients, both amounts, rebuild and launch date.
- **Genezio:** GapMinder led the $2M pre-seed with Underline and angels, in beta, under a serial founder.
- **UiPath:** Earlybird route, $1.6M, the $500K conflict. **Daytona:** fundraising account, $5M led by Upfront, compute pricing.
- **Grafana:** $4M, 500 customers, break-even, sponsors, Lightspeed quote. **Honeycomb:** seed investors, early customers, $150 entry price. **JumpCloud:** Foundry quote, seat pricing.
- **Mozilla:** royalties, subscriptions, interest, 86% share. **Muck Rack:** under $200K of angels, $180M, above $50M ARR.
- **Failures and refusals:** Weaveworks, Wing Cloud, CodeParrot and Flagsmith are real and fairly told. Touca was not confirmed; the file already marks it Unverified.
- **Repository citations:** the TraceScene "no viewer" design and the two Grafana references hold.

Not checked: the Honeycomb Series A pages, Mozilla Ventures, RebelDot, Qdrant, InfoWorld's install count.
