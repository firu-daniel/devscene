# AI demand research — In-app donations and ratings in DevScene Studio

**Who reads this:** the maintainer choosing how DevScene Studio asks for donations and ratings, and the synthesis author (`README.md` → `### 8.4`). **It owns:** where and when Studio asks, the wording, the frequency cap, the rating widget, where rating data lives, which payment rail sits behind the button, the tax and CRA points the button touches, and a rough build cost per design. **It does not own:** whether to monetise (settled in `README.md` → `### 8.4`: everything stays free and open source; the only payments are donations through Studio and the GitHub Sponsor button), the general yield of sponsorship (`docs/scene-integration-layer-research/03-open-core-precedents.md`, cited **SIL-03**; synthesis cited **SIL**), or a legal or tax opinion.

## How this was researched

- **Date and route.** 2026-11-30. All web pages were retrieved on that date. I read `_brief.md`, `README.md` → `### 8.4`, SIL → `### 4.6`, SIL-03 → `## 3`, SIL-04 → `### 5.1` (the CRA paragraph) and SIL-08 → `### 1.3` (core-js). I did not redo their work.
- **Studio.** I read the Studio repository's research documents. The screens are not built yet: the code is a skeleton with a fixture-backed renderer. So the screens below come from the planned design, not from running code. That design has a board with To Do, In Progress and Done columns (here called the **Dashboard**), a run **Details** screen (status, timings, analytics, actions, log tail), a repo dropdown, doctor status icons and an already-planned "donations link". The brief for this fork calls the repository private; GitHub reports it public today. Either way, no code is quoted here.
- **Web.** Two WebSearch calls (Thunderbird's appeal; Romania's Fiscal Code, art. 62) and 40 WebFetch calls (including redirects and refusals), plus 4 in revision (Thunderbird's 2023–24 report, Thunderbird's stats page, deceptive.design, core-js's post). Refused or empty: Ko-fi and Buy Me a Coffee (403), Signal's support page (403), Thunderbird's 2024 report (404 at the guessed URL), Thunderbird's stats page (charts did not render, so no user count), Apple's HIG and StoreKit pages (rendered empty), GitHub's separate supported-regions page (404; the list is on the main Sponsors page), and the ANAF copy of the Fiscal Code (cut off before art. 62).
- **Three kinds of statement:** **Documented** (a linked source states it), **Inference** (my own conclusion), **Unverified** (only a secondary source, a search summary, or nothing checked states it). Arithmetic on sourced numbers is Inference. **Assumption** marks an input I chose.
- **Searched, nothing usable found:** a checked conversion rate (donors ÷ active users) for any in-app appeal (Thunderbird publishes donors but no user count that could be read, §1), and any A/B test comparing a static donate button with a contextual ask in free software.

---

## 1. In-product donation asks: what is on record

| Who | What the ask is | What is published | Label |
|---|---|---|---|
| Thunderbird | An end-of-year appeal shown inside the app | 2022 donations were $6,442,704. The rise is credited partly to Thunderbird 102 and "a first-of-its-kind, in-app donation appeal at the end of year". The donor base is "approximately 300,000 daily users", and user donations are "more than 99.9%" of revenue ([report, 2023-05](https://blog.thunderbird.net/2023/05/thunderbird-is-thriving-our-2022-financial-report/)). 43% of 2022 donations were $5–$20, and the average was about $21 (staff replies on the same page). | Documented |
| Thunderbird, 2023 | Same | $8.6M, from "over 300,000" contributors and more than 515,000 transactions, about 26% of them monthly recurring; average $16.90, median $11.12 ([annual report 2023–24](https://blog.thunderbird.net/2024/10/thunderbird-annual-report-2023-2024/)). The report does not mention in-app appeals and gives no user count. | Documented |
| Thunderbird, 2024 | Same | $10.3M from more than 539,000 transactions and 335,000 donors | **Unverified** (search summary; the 2024 report was not fetched) |
| Wikipedia | Banners shown to readers for set periods | FY2023–24: banners 35% of revenue, email 18.6%; $170.5M from over 17.4M donations; average gift about $10. Complaints about how long banners stay up fell 76% against two years earlier ([report](https://meta.wikimedia.org/wiki/Fundraising/2023-24_Report)). The page's own averages do not reconcile ($10.58 vs $10.05). | Documented |
| Signal | Donations inside the app | The 2023 cost post says Signal aims to be "fully supported by small donors" and links to how to give in the app; it gives no yield and does not describe in-app reminders ([post, 2023-11-16](https://signal.org/blog/signal-is-expensive/)). | Documented; reminders unchecked (support page 403) |
| Obsidian | Catalyst, a one-time "supporter" purchase | $25 / $50 / $100, buying early access, private channels and badges ([help page](https://obsidian.md/help/Licenses+and+payment/Catalyst+license)). No revenue is published. | Documented |
| npm | `funding` in `package.json`; `npm fund`; a line at the end of every `npm install` "acknowledging the number of dependencies looking for funding", switchable with `fund` ([config](https://docs.npmjs.com/cli/v10/using-npm/config), [package.json](https://docs.npmjs.com/cli/v10/configuring-npm/package-json)) | No yield published | Documented |
| core-js | A message at install asking for money: "I added a message in `core-js` installation" ([post, 2023-02-14](https://sources.debian.org/src/node-core-js/3.33.2-1/docs/2023-02-14-so-whats-next.md)) | Income fell to an expected "about $400 total" at 250 million downloads a month (same post; SIL-08 → §1.3) | Documented |
| StandardJS (2019) | Sponsored ads printed in the terminal on install | Two sponsors backed out; the author ended it: "this isn't going to be the solution that saves us all". Maintainers were mostly supportive, users less so ("ads during install are just annoying") ([recap, 2019-08-28](https://feross.org/funding-experiment-recap/)) | Documented |
| VS Code extensions | A `sponsor` field in the extension manifest, a URL to a sponsor page ([manifest reference](https://code.visualstudio.com/api/references/extension-manifest)) | Where it is shown and what it yields: not stated | Documented field; yield none found |

VLC, Notepad++, Kodi and Homebrew were not checked for in-app asks; nothing is claimed about them.

**Inference:**
- The asks with large published totals (Thunderbird, Wikipedia) sit in consumer products with hundreds of thousands to tens of millions of users. Gifts are small: about $10 on Wikipedia, $16.90 average and $11.12 median on Thunderbird in 2023. Their totals show that a well-placed ask works at scale.
- **A conversion rate from Thunderbird?** It publishes donors (over 300,000 in 2023) but no user count that could be read here: its stats page did not render, and its reports name none. A Thunderbird user base of about 20 million is often quoted; that figure is **unchecked**. If it held, about 1.5% of users gave in a year (Inference on an unchecked figure). It would still not transfer well: Thunderbird is a consumer mail client, the count is of yearly givers, mostly one-off, not steady monthly sponsors, and its audience is not developers. So the 1–3% giving rate used in §6 stays an **Assumption**, loosely in line with this one ratio, not anchored by it.
- Thunderbird's in-app appeal is **contextual**: it ran at year end, not as a permanent button. Wikipedia's banners are time-boxed campaigns, and fewer complaints followed when they were shown for less time. That is the only evidence found on the static-versus-contextual question, and it is indirect. No source compared the two.
- The developer-tool asks in a terminal (core-js, StandardJS) earned little and annoyed people. A desktop board is not a terminal, but the audience is the same.
- Large "supporter" incomes come with perks or products (Obsidian's early access; Caleb Porzio's gated screencasts, SIL-03 → §3.2). A pure donation has no such case at Studio's scale (SIL-03 → §3.2).

## 2. When to ask, and how often

**Documented:**
- **Google Play:** ask "after a user has experienced enough of your app … to provide useful feedback"; "don't prompt the user excessively"; and do not ask "any questions before or while presenting the rating button", including "Do you like the app?". A time-bound quota applies; Google says not to put the review flow behind a button, because the quota may already be spent ([in-app review](https://developer.android.com/guide/playcore/in-app-review)).
- **Apple:** use the system API to prompt for reviews; "we will disallow custom review prompts" (guideline 5.6.1). The preamble to Section 3 (Business) bars attempts to manipulate reviews with "paid, incentivized, filtered, or fake feedback", and guideline 3.2.2(x) bars forcing a rating to unlock a feature ([guidelines](https://developer.apple.com/app-store/review/guidelines/)). Apple's own limit of three prompts in 365 days and its "ask after a positive moment" advice could not be read here (the pages rendered empty); treat both as **Unverified** for this file.
- **Peak-end rule:** people judge an experience mostly by its most intense moment and its end (Kahneman et al. 1993; Redelmeier and Kahneman 1996; summarised on [Wikipedia](https://en.wikipedia.org/wiki/Peak%E2%80%93end_rule), secondary).

**Inference:**
- In DevScene, the "end" a user remembers is a run reaching Done: a merged branch. The Details screen of a Done run is the one moment both the peak-end rule and Google's "after enough experience" point to.
- The store caps exist to protect a public rating, but they also encode a sound frequency for any ask. A cap of **at most three asks in 365 days**, never before the third completed run, never while a run is In Progress, and stopped for good by "Don't ask again" or by a click on Donate, follows the same shape.
- A permanent button is not an "ask" in this sense. It interrupts nothing, so it needs no cap. It also converts the least, because it is never tied to a moment (Inference; no source measures this).

## 3. The rating widget

**Documented:**
- YouTube (2009): "the overwhelming majority of videos" had five stars; ratings are "pretty much all or nothing" ([post, 2009-09-22](https://blog.youtube/news-and-events/five-stars-dominate-ratings/)).
- Netflix (2017): replacing stars with thumbs gave "an astounding 200% increase in ratings activity" ([post, 2017-04-05](https://about.netflix.com/en/news/goodbye-stars-hello-thumbs)).
- NN/g's rating-scale article covers Likert and semantic-differential scales and advises an optional text field for the reason behind a rating; it does not compare thumbs, stars and NPS ([article](https://www.nngroup.com/articles/rating-scales/)).

**Inference:**
- For one run, the useful question is binary: did this run do what I wanted? Thumbs answer it with the most responses. Five stars add little: most users pick one end. NPS asks about recommending the product, not about a run, and does not fit a per-run prompt.
- **The ladder (thumbs down, thumbs up, heart, Donate)** mixes two things on one scale: an opinion and a payment. This point is **judgement, not a measured finding.** Putting Donate at the "most satisfied" end tells users that paying is the top grade of approval, and it makes every non-donor's highest honest answer second-best. That can work on guilt, which is the mechanism deceptive.design names for confirmshaming: "triggering uncomfortable emotions, such as guilt or shame, to influence users' decision-making" ([definition](https://www.deceptive.design/types/confirmshaming)). The ladder is not confirmshaming as usually meant: that term is about belittling wording on the decline option, and the ladder has none. No source measures whether a Donate step on a rating scale costs goodwill; a ladder against a split widget could be A/B-tested by release, counting Sponsor clicks and "Don't ask again" clicks. A heart beside a thumbs-up also splits "satisfied" into two grades no one can tell apart.
- **Review gating.** Apple and Google ban filtering because store ratings are public signals that others rely on. Studio has no store rating, so the ban does not apply. The same logic does apply in two places:
  - if Studio ever publishes an "overall rating", it must not be built only from people who were first screened as happy;
  - if Donate is shown only after a thumbs-up, that is not dishonest, because a donation is not a signal anyone reads. But the label "Do you enjoy DevScene?" before a Donate button is the question-before-the-ask that Google names and forbids for reviews. Here it is legal, but it is the same nudge.
- **What a run rating is for besides display:** it is feedback on the harness. A thumbs-down on a Done run, with its branch, status, timings and analytics (what the planned Details screen would show, per the Studio architecture brief, `devscenestudio/research/architecture-research/_brief.md:15`), is a precise defect report. Plan size, review rounds and user-review findings are not on that planned list; adding them to the pre-filled report would be extra work (Inference). Its value to the maintainer is higher than any average score. It only reaches the maintainer if the user sends it (§4).

## 4. Where rating data goes

Studio has no backend, runs no Claude sessions and reads `gh`/`git`. An "overall rating score" across users needs a place to send votes.

| Option | Cost | Privacy and law | Developer acceptance |
|---|---|---|---|
| **A. Local only.** Ratings stored per user, shown as "your runs: 14 up, 2 down" | Small (a local file) | No personal data leaves the machine | High |
| **B. Opt-in telemetry** to a small endpoint (for example Aptabase, already considered in Studio's research with EU hosting and no device IDs) | An endpoint to run or a vendor account; privacy notice; a consent dialog | Hosting; the maintainer becomes a GDPR controller of what is sent, and IP addresses reach the endpoint even if not stored (Inference; not legal advice) | Low to mixed. Audacity's 2021 telemetry PR drew 3,315 thumbs-down against 246 thumbs-up and was closed unmerged, although a maintainer comment in the thread said telemetry would be "optional and disabled by default" ([PR #835](https://github.com/audacity/audacity/pull/835); outcome on [Wikipedia](https://en.wikipedia.org/wiki/Audacity_(audio_editor)), secondary). It is a confounded case: the PR came just after the Muse Group takeover and used Google Analytics and Yandex Metrica with IP addresses recorded, so the reaction was not only to opt-in telemetry as such (Inference). Homebrew collects anonymous install and command events, shows a notice before the first event, and offers `brew analytics off` ([docs](https://docs.brew.sh/Analytics)). VS Code's telemetry has a single off switch that does not cover extensions ([docs](https://code.visualstudio.com/docs/configure/telemetry)). |
| **C. GitHub, user-sent.** "Tell us what went wrong" opens a pre-filled GitHub issue or Discussion in the browser; the user edits and submits it. An overall score, if wanted, is a pinned Discussion poll or reactions on a pinned post | Small (build a URL) | Nothing leaves without the user pressing Submit on GitHub; the user's GitHub identity is public | High; it is how developers already report problems. A poll is a self-selected sample, not a score (Inference). Whether poll votes are anonymous and readable by API is unchecked |
| **D. None** | None | None | High |

**Inference:** for a free tool whose users are developers, B costs the most and earns the least trust. It is also hosting, which the suite otherwise avoids. A + C gives the maintainer what is useful (detailed reports on bad runs, chosen by the user) and avoids a server. An "overall rating" shown in Studio should be the user's own local count, labelled as theirs. A public score, if wanted at all, belongs on GitHub as a poll, labelled self-selected.

## 5. The rail behind the button

| Rail | Fee to the maintainer | Romania | One-off / recurring | Label |
|---|---|---|---|---|
| **GitHub Sponsors** | 0% from personal accounts; up to 6% from organisations (3% card, 3% GitHub), card part avoidable by invoice ([docs](https://docs.github.com/en/sponsors/getting-started-with-github-sponsors/about-github-sponsors)) | Listed as a supported region (same page) | Sponsors "can choose between one-time and monthly payment amounts" (same page) | Documented |
| **Stripe Payment Links** | EEA cards 1.5% + 1.00 lei; UK 2.5% + 1.00 lei; international 3.15% + 1.00 lei; +2% where conversion is needed; Payment Links at no extra charge ([pricing, RO](https://stripe.com/ro/pricing)) | Stripe publishes Romanian pricing | Both | Documented. Needs the maintainer to hold a Stripe account; for an individual, whether a PFA is needed is **unchecked** |
| **Liberapay** | No platform cut; processors averaged about 3% (Stripe) and 5.1% (PayPal) ([FAQ](https://liberapay.com/about/faq)) | Not confirmed on the FAQ | "One-time donations aren't properly supported yet" | Documented; Romania unchecked |
| **Open Collective (Open Source Collective)** | 10% host fee plus processor fees; payouts by approved expense or invoice for completed work ([docs](https://docs.oscollective.org/llms-full.txt)) | Payouts by Wise or PayPal | Both | Documented. OSC says it is "not structured to process business income intended for individual benefit", a poor fit for one maintainer |
| **Ko-fi, Buy Me a Coffee** | Not checked (403) | Not checked | Not checked | Unverified; nothing claimed |

**Tax.** GitHub says "sponsored developers are responsible for evaluating and paying their own taxes", requires a W-8BEN from non-US recipients, and does not withhold ([docs](https://docs.github.com/en/sponsors/receiving-sponsorships-through-github-sponsors/tax-information-for-github-sponsors)). Romania's Fiscal Code (Law 227/2015, art. 62) lists among non-taxable income amounts received as sponsorship or patronage and amounts received "cu titlu de moștenire ori donație". That rests on older commentary found by search (e.g. [fiscalitatea.ro](https://www.fiscalitatea.ro/codul-fiscal-venituri-neimpozabile-2017-si-noile-modificari-aduse-categoriei-16479/)); the official consolidated text was not reached, and whether recurring payments tied to one's own software count as a "donație" or as income from an activity is not settled by anything read. **Unverified: ask an accountant before money arrives.**

**CRA.** SIL-04 → `### 5.1`: software "not monetised" is not a commercial activity; a recital mirror (Unverified) says donations "exceeding the costs" can make supply commercial, while donations "without the intention of making a profit" do not. **Inference on how a Donate button bears on it:**
- The button does not change the code's status; what may matter is whether donations exceed costs, and whether anything is sold for them.
- So: no perks for donors (no early access, no priority support, no gated features, unlike Obsidian's Catalyst), no tiers that read as prices, and plain wording that the money supports maintenance. At the yields below, donations will very likely stay below costs, including the maintainer's own time; that reading is Unverified until a lawyer confirms it.

## 6. The designs compared

Build cost is Inference from the planned screens, in owner-days (O-d) on top of the Dashboard and Details screens Studio already plans. Studio's main process today denies every window open and every navigation (`devscenestudio/src/main/main.ts:21-22`); the planned route for the donations link is an `openExternal` allowlist (`devscenestudio/research/product-startup-research/07-additional-criteria.md:228`). Building that allowlist, for the Sponsors URL and the GitHub new-issue URL, is counted below. The link reuses the existing Sponsors handle: this repository already has `.github/FUNDING.yml` (`github: firu-daniel`) and a root `funding.json`; the Studio repository has no `FUNDING.yml` yet.

| | **1. Static Dashboard button** | **2a. Done-screen stars + "Show support"** | **2b. Done-screen ladder (down, up, heart, Donate)** | **Recommended: static link + Done-screen thumbs with a capped support line** |
|---|---|---|---|---|
| Expected yield | Lowest per user: never tied to a moment; the "donations link" already planned. Anchor: no measured case; Thunderbird's and Wikipedia's asks are contextual | Higher than 1 at the moment of success (peak-end; Inference, no measured case). Stars add responses no better than thumbs (YouTube) | Same moment as 2a; the Donate step may lift clicks among happy users and cost goodwill among the rest | Close to 2a's yield; the support line appears at the best moment, the static link catches the rest |
| Annoyance / dark-pattern risk | None if small. "Do you enjoy DevScene?" as a permanent label is the pre-question nudge Google names | Moderate if shown after every run; low with a cap | **High (judgement, untested)**: equates paying with satisfaction; works on guilt (§3) | Low: one optional row, capped, dismissible for good, no payment on the rating scale |
| Build cost | 0.25–0.5 O-d (link plus the `openExternal` allowlist) | 1.25–2 O-d (widget, local store, cap logic, allowlist) | 1.25–2 O-d | 1.5–2 O-d (thumbs, local store, cap logic, allowlist, pre-filled GitHub issue link) |
| Data / privacy needs | None | Local only, or a server for an overall score (§4, option B) | Same as 2a | Local only; user-sent GitHub issues; no server |

**Illustrative yield (Inference on Assumptions):** with 200 monthly active Studio users, 1–3% giving, and €5 a month each, Studio would bring €10–30 a month. SIL's R11 cells at 24 months are 10–25% for a first sponsor and ≤1% for about €1,500 a month under **S0** (25 route hours a month), and 45–65% and 1–3% under **S1** (60 hours, 35 of them promotion) (SIL → table at `README.md:42-53`). With monetising "not the focus" (`README.md` → `### 8.4`), S0 may be the likelier row. Neither (c) cell is moved by this channel alone. €1,500 a month needs about 300 steady €5 sponsors (SIL → `### 4.6`), which at 2% giving means about 15,000 active users, far beyond any reach estimate in SIL. The in-app ask raises the chance of a **first** sponsor, cell (a), more than it raises the income ceiling. Under S0 it is the cheaper of the two levers for (a), because it asks for no promotion hours (Inference).

## Open questions

- How many people will use Studio monthly? The yield is a percentage of a number nobody has measured; the release itself is the test.
- Does Romanian law treat recurring GitHub Sponsors payments to an individual as non-taxable donations under art. 62, or as income from an independent activity? An accountant settles this, before the first payment.
- Does a lawyer agree that unrewarded, below-cost donations keep the suite outside the CRA's "commercial activity"?
- Are GitHub Discussion poll votes anonymous and readable by API? Unchecked.
- Does the ladder cost goodwill against a split widget? Only a test by release would show it (§3).
- Do users press "Tell us what went wrong" at all? A month of Studio releases will show it in the issue tracker.

## Fork verdict

Ask at the end of a successful run, rarely, and keep payment off the rating scale; that last point is judgement, not measured. Recommended: a permanent **"Sponsor"** link in the Dashboard header with no question, and on the **Details screen of a Done run** a thumbs up/down row, "How did this run go?". Thumbs-up adds one line, "DevScene is free and maintained by one person. If it saved you time, you can sponsor it on GitHub.", with Sponsor and "Don't ask again"; thumbs-down opens a pre-filled GitHub issue the user reviews and submits. The cap governs the support line only: never before the third Done run, at most three times in 365 days, never again after a Sponsor click or "Don't ask again"; the thumbs may stay on every Done run. Keep ratings local as the user's own count, send nothing to a server, publish no in-app overall score, and use GitHub Sponsors (0% from individuals, one-time or monthly, Romania supported) with no perks. Expect pocket money: the channel helps toward a first sponsor (SIL's 10–25% under S0, 45–65% under S1), not toward €1,500 a month (≤1% or 1–3%). Confidence is moderate on timing and widget choice (store guidance, Netflix), lower on the telemetry case (Audacity is confounded), and low on yield.

## Review response

- **SF1 (S0/S1 cells):** applied. §6 quotes both rows and says the ask moves cell (a); the verdict gives both.
- **SF2 (one-time sponsorships):** applied. §5 row Documented with the quote; dropped from Open questions.
- **SF3 (What's New appeal):** applied. Dropped; the contextual point now rests on the year-end appeal and Wikipedia's banners.
- **SF4 (Thunderbird later years):** applied. Split into a Documented 2023 row (from the 2023–24 report) and an Unverified 2024 row; gift size corrected to $16.90 average / $11.12 median (2023) and about $21 (2022).
- **SF5 (conversion rate):** applied in part. Thunderbird's stats page did not render and its reports give no user count, so the ratio is computed only on an unchecked ~20M figure (about 1.5%, Inference), with reasons it does not transfer; the 1–3% stays an Assumption, now said so.
- **SF6 (ladder as fact):** applied. Labelled judgement, deceptive.design's definition cited, the term's usual scope stated, and an A/B test by release noted; the recommendation stands.
- **SF7 (Audacity confound):** applied. §4 B names the takeover and the Google/Yandex analytics; the verdict no longer cites Audacity as grounds for confidence.
- **SF8 (Thunderbird for "moment of success"):** applied. Removed from the 2a cell.
- **SF9 ("already shows on Details"):** applied. Now "would show", cited to the Studio brief, with the missing fields named.
- **NtH1 (core-js):** applied. Cited to the primary post.
- **NtH2 (existing assets, allowlist):** applied. §6 names `FUNDING.yml`, `funding.json`, the deny-all main process and the planned allowlist; build costs raised to count it.
- **NtH3 (verdict length, cap scope):** applied. Verdict cut to 7 sentences; it says the cap governs the support line only and uses "never before the third Done run".
- **NtH4 (Audacity wording):** applied. Attributed to a maintainer comment in the thread.
- **NtH5 (Apple citation):** applied. Cited as the Section 3 preamble.
