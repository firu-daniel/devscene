# Studio manager edition research — Studio's form, licence, signing and billing

**Who reads this:** the maintainer choosing how a manager edition of DevScene Studio would be packaged, licensed, signed and sold, and the synthesis author. **It owns:** the delivery options (A, B, C and others found); what SignPath Foundation's free signing requires and what replacing it costs an EU sole trader; Apple's programme; licence keys and merchants of record for a desktop app; desktop developer-tool precedents that went paid or split editions; pricing shapes for a manager view; Studio's current architecture and decisions as read from its repository. **It does not own:** the engineering-intelligence market and its prices (fork 01), monitoring law and design rules (fork 02), what managers already get and which records DevScene writes (fork 03), or the recommendation (synthesis). It builds on `docs/paid-team-layer-research.md` (**PTL**) and the Studio repository's `research/product-startup-research/` (**Studio 09**, **10**, **11**).

**This is not legal or tax advice.** Points marked **Lawyer** or **Accountant** need one before any licence text, price or sale.

## How this was researched

A supervised session on 2026-12-03; every web page was retrieved that day. Repository route: the shared brief; PTL → `### How option A sits in the repository`, `## Delivery options`, `## Open questions`; `docs/scene-integration-layer-research/README.md` → `## Maintainer rulings (2026-12-03)` (**SIL R4.x**), SIL-04 and SIL-11; `docs/ai-demand-research/09-studio-donations.md` (**AID-09**). The Studio repository was read at `dev` = `72200b2`, read-only: `README.md`, `LICENSE`, `package.json`, `electron-builder.yml`, `src/` layout, open issues, Studio 09, 10 and 11.

Web: primary pages for SignPath Foundation, Microsoft Learn (Artifact Signing quickstart and FAQ, code-signing options, SmartScreen reputation), the Azure retail prices API, Apple's enrolment page, Certum's shop, Lemon Squeezy, Paddle, Polar, Stripe Managed Payments (docs and support FAQ), Keygen, and vendor pages or posts for Docker, Lens/Mirantis, Obsidian, Kong Insomnia, Yaak, Cap, Beekeeper Studio, GitKraken, Tower and DBeaver. Secondary: The Register, DevClass, a Michael Tsai post quoting Lemon Squeezy's shutdown notice, a Microsoft Q&A thread.

Failed or empty: `about.signpath.io/product/open-source` (parse error, as in Studio 11); Azure's pricing page (prices render as "$-"; the retail prices API was used); Docker's August 2021 announcement (not found; The Register's same-day report used); GitKraken and DBeaver prices (not rendered); the Lens pricing page (redirect only); Keygen's tier prices (not rendered); Microsoft Store policy 10.8.7's current text (not reached). Not checked: FastSpring, Dodo Payments, Creem, and Paddle's support for Romanian sellers.

Three kinds of statement, as in PTL → `## How this was researched`: **Documented** (a source states it: URL, or `path:line` / `path → ## heading`), **Inference** (this fork's conclusion), **Unverified** (only secondary sources, or sources disagree). Arithmetic on sourced numbers is Inference.

---

## 1. Studio as it stands

| Fact | Source |
|---|---|
| Version 0.0.1, `"private": true`, licence Apache-2.0; `LICENSE` and `NOTICE` at the root | `devscenestudio/package.json`; `README.md` → `## Licence` (Documented) |
| An early skeleton: the validation spike (#4) and the board's data foundations, live push contract and fixture player (#10–#14) are open | `README.md`; `gh issue list` (Documented) |
| Electron, React renderer, TypeScript main and preload; one project for three OSes | Studio 10 → `#### 4.0`, D1, D11 (Documented) |
| No backend. Studio drives the harness only through `devscene runs … --json`, directly on macOS/Linux and through `wsl.exe --exec` on Windows | Studio 10 line 18 (Documented) |
| Build targets: macOS arm64 zip, signed with Developer ID and notarized; Linux AppImage and deb, unsigned. **No Windows target yet** | `devscenestudio/electron-builder.yml`; `README.md` → `## Signed macOS builds` (Documented) |
| D2, 2026-11-24: Apache-2.0, public. PolyForm Shield and FSL were rejected because they "would lose free SignPath signing and the Sentry open-source sponsorship" | Studio 10 line 228 (Documented) |
| D3: SignPath for Windows; it signs only released projects with reputation, so the first Windows release ships unsigned | Studio 10 line 229; Studio 11 → `## 3.` (Documented) |
| D4: the publishing identity will be a personal individual Apple account | Studio 10 → `#### 4.0`, D4 (Documented) |
| Studio 09 F8: "a later dual-licensed tier, **or proprietary pro features in the same project**, would lose [SignPath] eligibility" | Studio 09 line 212 (Documented) |
| A donations link and a Done-screen support line are planned, with no perks for donors | AID-09 → `## Fork verdict` (Documented) |

**Inference:**
- The licence is cheap to change now. Studio has no release, no outside contributors and no users. SIL R4.1 says the licence is not a constraint on revenue, and the brief makes Studio's licence an open lever; only DevScene must stay open source and free.
- Studio's data path assumes a developer machine with the DevScene CLI. A manager usually has neither a checkout nor the CLI. A manager view reading `run_analytics/`, `branch_statistics/`, labels and comments across an organisation would read them through `gh api` and `git` directly. That makes the manager view a different program, not a few screens on the board.
- Windows is where signing bites, and Studio has no Windows build yet. A manager edition would need a native Windows build that reads GitHub only, simpler than the board's WSL path. Managers are more likely than developers to lack WSL (judgement, no source).

---

## 2. Signing: what each form costs

### 2.1 SignPath Foundation (free)

**Documented** (https://signpath.org/terms):
- "The project must use an OSI-approved Open Source license without commercial dual-licensing for all components."
- "The project may not contain any proprietary, non open-source component", with a parenthesis singling out code "published by a maintainer or an affiliated person/organization" (system libraries excepted).
- "The project must already be released in the form that should be signed."
- "A certain verifiable reputation" for executables sits in the page's "Common misunderstandings" section, not in the formal conditions. The page's code-of-conduct section is marked draft.
- Nothing is said about a separate product the maintainer sells outside the signed project.

Studio 11 → `## 3.` adds (Documented there): the publisher shown is "SignPath Foundation", an approver signs each release by hand, and the build is automated from the public repository.

**Inference, by option:**
- **Separate manager app, developer Studio unchanged:** the clause is about what sits *inside* the signed project, so the developer Studio still meets it. The maintainer parenthesis sets one rule: shared code may flow only from the open Studio into the closed app, never back. Likely safe; ask (Open question 1).
- **Key-gated manager features inside Studio:** a proprietary component, or commercial dual-licensing. Eligibility is lost (Studio 09 F8).
- **OSI source with a paid licence for the official binaries (the Yaak model, §4):** selling a commercial right to use the signed binary reads close to "commercial dual-licensing". **Unverified**; only SignPath can say.

### 2.2 Paid Windows signing for an EU sole trader

| Route | Price | Open to the maintainer? | Source |
|---|---|---|---|
| **Azure Artifact Signing** (formerly Trusted Signing), Basic | US$9.99 a month (≈ US$120 a year), 5,000 signatures; Premium US$99.99 | Individuals "must be located in the United States or Canada": closed to a Romanian individual. Organisations: EU included. The organisation form asks for the "legal business entity", a business identifier, the entity's website, and a primary email "on a domain owned by the legal business entity"; public records should be up to date. Whether a Romanian sole trader (PFA or II) passes is not stated; a Q&A answer on an Irish sole trader is AI-written and leaves it open. Needs a paid Azure subscription; 1–30 business days | Prices: `https://prices.azure.com/api/retail/prices` (serviceName "Trusted Signing"), Documented. Eligibility and form: https://learn.microsoft.com/azure/artifact-signing/quickstart, /faq, Documented. Sole trader: https://learn.microsoft.com/en-us/answers/questions/5915697/, **Unverified** |
| **OV certificate** | Microsoft: "Typically $150–300/year" (Studio 10 → `### 7.` still quotes an older "≈ 300–500"). Certum standard from €139 (code), €169 (card and reader), €209 (cloud) | Worldwide; since June 2023 the key sits on an HSM or token. Certum's sale to individuals not stated | https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/code-signing-options; https://shop.certum.eu/code-signing.html (Documented); individuals **Unverified** |
| **EV certificate** | "$400+/year"; Certum from €329 | The SmartScreen bypass "was removed in 2024" (code-signing options page); paying for EV to avoid warnings "is no longer justified" (SmartScreen page) | Both Microsoft pages (Documented) |
| **Certum Open Source** | €25–€69 | Open-source projects only | Certum shop (Documented) |
| **Microsoft Store (MSIX)** | Free; Microsoft re-signs; "No warnings"; worldwide; free developer account | Whether a Store-packaged Electron app may spawn `gh`/`git` and sell its own keys: non-game apps may use their own billing per a support page, but current policy text was not read | Code-signing options page (Documented); billing: https://support.microsoft.com/topic/bdcd9b50-e275-4220-8979-6fd25a101fc5 via search summary, **Unverified** |

**Documented** (https://learn.microsoft.com/windows/apps/package-and-deploy/smartscreen-reputation): any signed file starts "unrecognized until reputation accumulates", which "can take several weeks and hundreds of clean installs". SignPath gives no shortcut either.

**Inference:**
- Losing SignPath costs about **€130–300 a year** in Windows signing, plus one validation. That does not decide the form.
- SignPath's real value is the signal of a fully open project. D2's other reason, Sentry's sponsorship, is small: Studio 10's D2 options row says the free tier "likely suffices" (line 245, citing 07 §6).
- A paid certificate signs before the first release; SignPath needs a released project with reputation. For a new manager edition, paid signing is the *faster* route.
- The cheapest route, Artifact Signing, needs organisation validation. A PFA/II can prepare for it: its ONRC registration code, a website and a mailbox on its own domain. Failing that, an OV certificate at €139–209.

### 2.3 Apple

**Documented** (https://developer.apple.com/programs/enroll/): US$99 a year. "Sole proprietors and single-person businesses" enrol as individuals, need no D-U-N-S number, and sell under their personal legal name. **Inference:** one membership signs every edition; the cost is the same in every option.

---

## 3. Selling and licence keys

| Service | Fee | Romania | Licence keys | Source |
|---|---|---|---|---|
| **Lemon Squeezy** | 5% + 50¢ | — | — | "no longer accepting new sign-ups and will shut down on March 31, 2027": **not an option**. https://www.lemonsqueezy.com/pricing (Documented) |
| **Stripe Managed Payments** (merchant of record) | 3.5% on the tax-inclusive amount, plus card processing (EEA 1.5% + 1.00 lei; international 3.15% + 1.00 lei, AID-09 → `## 5.`), plus Billing's 0.7% on subscription payments. A subscription on an EEA card ≈ **5.7% + 1.00 lei** | RO is a supported business location; "Downloadable Software - business use" is an eligible tax code | None found; vendor pages say a separate tool is needed (**Unverified**) | https://stripe.com/managed-payments; https://support.stripe.com/questions/managed-payments-pricing; https://docs.stripe.com/payments/managed-payments/eligibility (Documented) |
| **Paddle** | 5% + 50¢, all-in | Not checked | Not mentioned on the pricing page | https://www.paddle.com/pricing (Documented) |
| **Polar** | Starter 5% + 50¢; Pro US$20 a month at 3.8% + 40¢; +1.5% for non-US cards | Not re-checked | Online validation against Polar's API only | https://polar.sh/docs/merchant-of-record/fees (Documented); keys: SIL-04 → `### 3.2` |
| **Keygen** (licensing only) | Dev tier free: "up to 100 active licensed users", 10 releases | n/a | "Offline Licenses" on every tier | https://keygen.sh/pricing/ (Documented) |
| **Self-built offline key** | 0 | n/a | Ed25519-signed file: organisation, seats, expiry | PTL → `### Enforcement without hosting` |

**Inference:**
- The merchant of record matters more than the key: it takes VAT, invoices and refunds off the maintainer. Among those checked, Stripe Managed Payments and Paddle cost about the same on an EEA subscription (≈ 5.7% + 1 lei against 5% + 50¢); Polar's keys need a phone-home PTL ruled out. The field is not exhaustive (see the method section).
- The key can stay PTL's offline file, issued by hand from the order email at low volume, so no webhook server is needed. Keygen's free tier is the step up.
- **Accountant:** how a Romanian sole trader books merchant-of-record payouts, and whether e-Factura applies.

---

## 4. Precedents: desktop developer tools that went paid or split editions

| Tool | What it did | Price | What happened | Label |
|---|---|---|---|---|
| **Docker Desktop** | 2021-08-31: free plan renamed "Personal"; businesses with "250 or more employees, or higher than $10m in annual revenue" must pay; engine and CLI stayed free | Pro $5, Team $7, Business $21 per user per month then; Pro $9, Team $15 from December 2024 | ARR "over $50 million, representing more than 4X year-over-year growth" for the year to January 2022. In 2023 the CEO claimed ARR grew 30× in three years, with "more than 70,000 commercial customers"; DevClass also credits price rises, and some users moved to Rancher Desktop. No churn figure | The Register 2021-08-31; https://www.docker.com/blog/celebrating-our-second-fiscal-year/; https://www.docker.com/blog/updating-product-subscriptions/; DevClass 2023-03-24 (Documented; 30× is a CEO claim) |
| **Lens (Mirantis)** | Lens Pro from July 2022 at $19.90 per seat per month, later "required for professional use in larger businesses"; OpenLens source stopped being published; forks (Freelens) carry the old code | June 2025: Personal and Team free; Plus $25 a month; Pro $25, Enterprise $50 per user per month | Forks; no revenue published | https://www.mirantis.com/blog/lens-plans-pricing-update/ (Documented); source closing and forks **Unverified** (fork READMEs and blogs, no date) |
| **Obsidian** | Closed source. Required a Commercial licence for work in organisations of two or more; made it optional on 2025-02-20 | Optional; Catalyst, Sync, Publish stay paid | "The Commercial license terms were confusing and added unnecessary complexity to our pricing." Over 10,000 organisations use it for work; no purchase count | https://obsidian.md/blog/free-for-work/ (Documented) |
| **Kong Insomnia** | 8.0 (September 2023) required a cloud login; 8.3 (2023-10-18) restored local-only projects | Paid collaboration plans | CTO: for many users "using cloud storage for projects (encrypted or not) is simply not an option"; "some misunderstandings on my part" | https://konghq.com/blog/product-releases/insomnia-8-3 (Documented) |
| **Yaak** | Source MIT; a paid licence is needed to use the prebuilt, signed binaries "for revenue-generating or work-related activities" | $79 a year individual, $149 per user per year business, $349 lifetime; a purchasing-power-parity discount (40% for Romania) | "Operates on the honor system". MRR $160 → $1,900 in the year after the paid licence launched; total revenue past $25,000; "Multiple teams of 30+ seats have signed on", but "turning that enthusiasm into team-wide adoption has proven difficult". No split of revenue by buyer | https://yaak.app/blog/commercial-use; https://yaak.app/pricing; https://yaak.app/blog/2025-review (Documented, self-reported) |
| **Cap** | AGPL source; a commercial licence for the official binary | Desktop $29 a year; Pro $12 per user per month | No revenue published | https://flaviocopes.com/cap-business-model/ (**Unverified**, secondary) |
| **Beekeeper Studio** | 2022-02-21: relicensed to GPLv3 and launched a closed **Ultimate** fork under an EULA; the old app became Community | Community for individuals and small companies (EULA thresholds **Unverified**); $9–18 per user per month yearly; Enterprise from $4,999 a month | Says it is customer-funded; no revenue published | https://www.beekeeperstudio.io/blog/ultimate-and-gpl; https://beekeeperstudio.io/pricing (Documented) |
| **DBeaver, GitKraken, Tower** | DBeaver: open Community plus closed PRO editions. GitKraken: closed, free tier for "local repos and public remotes", "GitKraken Insights" in Business. Tower: closed, no free plan | Tower $69–149 per user per year; others not rendered | No revenue found | https://dbeaver.com/buy/; https://www.gitkraken.com/pricing; https://www.git-tower.com/pricing (Documented) |

**Inference:**
- **Company-size gates sell when the tool is already a habit.** Docker's gate came after Docker Desktop was everywhere, and Docker's is the only published revenue here. Obsidian dropped a two-person gate as confusing.
- **Backlash follows taking away what users had, not charging.** Insomnia's forced login and Lens's stopped source drew anger and forks; Docker kept the engine free. For Studio: never move an existing free feature behind a key. Studio has no users yet, so closing it now would take nothing away from anyone.
- **An honour-system binary licence earns little at indie scale.** Yaak, with about 20,000 stars and a known author, reached US$1,900 MRR a year after its paid licence launched. Some 30+-seat teams bought, yet the author calls team conversion difficult. DevScene's adoption is unpromoted (SIL R3.7), so expect less at first.
- **Buyers are companies, not individuals**, on the evidence of Docker's and Lens's company-paid tiers (Yaak's author expected the same; his post gives no revenue split). That fits a manager edition.
- **Split editions (Beekeeper, DBeaver) are a precedent for "open edition plus closed edition under its own EULA"**, not for option A's separate product for a separate buyer: their closed editions are supersets of the same app for the same user. No manager-only *desktop* edition over agent records was found; engineering-intelligence products (fork 01) are web services. That gap is a risk for option A.

---

## 5. The options

| | **A. Open developer Studio + separate paid manager app** | **B. Studio source-available, key unlocks manager screens** | **C. Studio closed; free developer tier, paid manager tier** | **D. Open source, paid licence for official binaries** | **E. PTL: open Studio screens calling an EE module in the CLI** |
|---|---|---|---|---|---|
| Developer Studio | Apache-2.0 | ELv2, FCL or EE | Proprietary, free of charge | Apache-2.0 or MIT | Apache-2.0 |
| Manager features | A second app: closed, or public under an EE licence | Same app, offline key | Same app, offline key | Same app; licence asks companies to pay | CLI `ee/`; Studio shows the result |
| SignPath | **Kept** (Open question 1) | Lost | Lost | Unclear | Likely kept (PTL OQ2) |
| Signing cost added | Manager app: €130–300 a year | €130–300 a year | €130–300 a year | €0–300 | 0 |
| Fits the brief (DevScene stays free) | Yes | Yes | Yes | Yes | **No**: paid code in DevScene |
| Fits the manager's machine | Good: GitHub-only reader | Poor: carries the CLI/WSL path | Poor unless the app has two data paths | Poor | Poor: needs the CLI |
| Who can strip the gate | Nobody if closed; anyone, against the licence, if EE | Anyone, against the licence | Nobody without cracking | Anyone, legally | Anyone, against the licence |
| Effort | Two apps, two releases; shared code open → closed only | One app; key check | One app; key check; private CI | One app; licence page | CLI verbs plus screens |
| Main cost | A second product | Studio leaves open source to guard a few screens | DevScene's front end becomes closed; public repo and SignPath lost | Weak enforcement; SignPath unclear | Conflicts with the brief |
| Precedent | Split editions (loosely) | ELv2/FCL products; Keygen | GitKraken (free tier, Insights paid), Tower | Yaak, Cap | GitLab, Langfuse |

**Inference, per option:**
- **A** keeps the developer side whole and sells only the group-only view, PTL's rule ("free is everything one person needs; paid is what only a group needs", PTL → `### The free / paid line`). Its cost is a second product with its own repository, build, signing identity and releases. Since the manager view is a different program anyway (§1), part of that cost exists in every option. Closed source is simpler and cannot be legally patched (SIL R4.2's concern); public EE keeps auditability, which a tool reading people's work may need (fork 02).
- **B** gives up open source for the whole board to guard a few screens, and still allows anyone to patch the key against the licence.
- **C** is permitted by the brief: Studio's licence is an open lever. With a free developer tier it charges nobody for the board, and since Studio has no users, closing it takes nothing away. It gives one app, one signing identity, and a gate nobody may legally strip. Its costs: DevScene's front end stops being open source, a cost to weigh for DevScene's adoption (no data either way); the public repository, SignPath and Sentry's sponsorship go; and the app still needs a second, GitHub-only data path for managers, so "one app" saves less than it seems. GitKraken shows the shape exists (Insights in a paid tier); no revenue was found. C is a close second to A.
- **D** is the cheapest to run and easiest to defend, and the weakest to enforce ("operates on the honor system"). It may also lose SignPath. Yaak's yield: US$1,900 MRR after a year.
- **E** needs the CLI on the manager's machine and puts paid code in DevScene, which the brief rules out.

**Others considered:**
- **Microsoft Store** for the manager app: free signing, no warning. Worth a spike first (Open question 3).
- **A static report export** (HTML or PDF) covers sharing a report without hosting. A live web dashboard is where the no-hosting line breaks (brief; `07-hosting-reconsidered.md`). (Inference)
- **Services first** (PTL option C): set up the manager view for a team as paid work, then productise it. It is still the route with the best evidence (AI demand README, line 294).

---

## 6. Pricing shapes for a manager view

Desktop price anchors are in §4; engineering-intelligence prices are fork 01's.

| Shape | How it counts | For | Against |
|---|---|---|---|
| **Per organisation, in bands** | One price per GitHub organisation, banded by tracked developers (e.g. up to 10, 50, 250) | Matches the overview a manager buys; easy to invoice; the offline key already holds the organisation (PTL) | Bands still need a count |
| **Per tracked developer** | Distinct GitHub users who start runs in a period, PTL's seat count | Scales with value; the data already exists | Counts people, tying billing to fork 02's question; gameable with a shared bot account |
| **Per manager seat** | People who open the manager app | Simple; matches desktop precedents | Few managers means a small bill; invites seat sharing |
| **Company-size gate** | Free below a threshold (Docker: 250 employees or US$10M), paid above | Leaves small teams free | Honour system; Obsidian dropped its gate as "confusing" |
| **Per run** | — | — | Ruled out (SIL R4.3) |

**Inference:**
- **Per organisation in bands of tracked developers, with a free band for small teams**, fits best. It follows the unit a manager thinks in, avoids per-run billing, and reuses PTL's seat count as a number, never a list of names.
- A first price needs fork 01's per-contributor prices and a test with real teams. Nothing here sets one.
- **Free keys first**, as PTL proposed: early users become references, and the key's expiry states the later price in writing.

---

## Open questions

1. **SignPath Foundation:** does the developer Studio stay eligible if its maintainer sells a separate closed manager app that imports open shared code (one way only)? Would option D count as "commercial dual-licensing"? Ask before any manager release.
2. **Microsoft:** does a Romanian PFA or II pass Artifact Signing's organisation validation, given an ONRC code, a website and a mailbox on its own domain? Try it, or ask support. If not, does Certum sell standard code signing to a sole trader?
3. **Microsoft Store:** may an MSIX-packaged Electron app spawn `gh` and `git`, and sell its own keys under policy 10.8.7? A spike and the live policy answer it.
4. **Merchant of record:** Stripe Managed Payments versus Paddle (and FastSpring and others not checked) for a Romanian sole trader: onboarding, payouts, B2B reverse-charge invoices. Vendors answer; an **Accountant** answers booking and e-Factura.
5. **Lawyer:** the manager app's EULA or EE licence; the offline key's terms; whether a free expiring key creates an obligation to keep supplying it.
6. **Maintainer:** A or C, which turns on whether running two apps or closing DevScene's front end costs more; and, under A, closed or public-EE source, which hangs on fork 02.
7. **A test with companies:** which unit they expect to pay by, and at what price. Only teams already running DevScene can answer.

## Fork verdict

Option A still fits best: keep the developer Studio Apache-2.0 and signed by SignPath, and build the manager view as a separate app that reads GitHub directly, sold under its own licence. Option C, a closed Studio with a free developer tier and paid manager features, is a close second: the brief allows it, Studio has no users to lose, and its gate cannot be legally stripped, but it closes DevScene's front end and still needs a second data path for managers. Of the precedents, only Docker publishes revenue from charging companies, and it charged after the tool was already everywhere; taking away features or source (Lens, Insomnia 8.0) drew backlash and forks. Split editions match A only loosely, and no manager-only desktop edition was found, which is a risk for A. Losing free signing costs little: Windows signing is about €130–300 a year, and Artifact Signing is open to the maintainer only if a Romanian sole trader passes organisation validation, which is unverified. Lemon Squeezy is closing; Stripe Managed Payments (≈ 5.7% + 1 lei on an EEA subscription, Romania supported) and Paddle (5% + 50¢) cost about the same, with PTL's offline key issued by hand at first and pricing per organisation in bands, never per run. Yaak's US$1,900 MRR a year after its paid licence launched, with team conversion called difficult by its author, is the honest indie scale: team adoption of DevScene, not the form, limits revenue. Confidence: high on signing and merchant facts, moderate on A over C, low on any revenue expectation.

## Review response

| Finding | Outcome |
|---|---|
| Must Fix 1: "split editions earned money" unsourced | Applied. "Earned money" kept for Docker only; §4 and the verdict say Beekeeper claims to be customer-funded and DBeaver's revenue was not found. |
| Must Fix 2: Yaak revenue attributed to 30+-seat teams | Applied. Re-read the 2025 review; quotes both "Multiple teams of 30+ seats have signed on" and "turning that enthusiasm into team-wide adoption has proven difficult", and states there is no split by buyer. The "buyers are companies" bullet now rests on Docker and Lens. |
| Must Fix 3: option C argued down with a framing the brief does not set | Applied. C reworked as "closed Studio, free developer tier, paid manager tier", weighed as permitted; closing DevScene's front end is stated as a cost. Since Studio has no users, the backlash pattern does not apply to it. C is now a close second; the verdict's form (A) holds, with A-over-C at moderate confidence. |
| Should Fix 1: Stripe Managed Payments understated | Applied. Verified on Stripe's support FAQ: 3.5% on the tax-inclusive amount, plus processing, plus Billing's 0.7% on subscriptions; ≈ 5.7% + 1.00 lei on EEA cards; non-EEA rate added; the comparison with Paddle is restated. |
| Should Fix 2: SignPath clause quoted without the maintainer parenthesis | Applied. Parenthesis added and tied to A's one-way shared code and to Open question 1. Reputation is placed in "Common misunderstandings"; the draft notice applies to the code-of-conduct section, as re-checked. |
| Should Fix 3: Artifact Signing organisation requirements | Applied. The form's fields (legal entity, business identifier, website, email on the entity's domain, current public records) were added to §2.2, §2.2's Inference and Open question 2. |
| Should Fix 4: "good-faith compliance" not on the cited page | Applied. Replaced with "operates on the honor system" from the cited page. |
| Should Fix 5: split editions called the closest precedent for A | Applied. Restated as a precedent for open plus closed edition, not for a separate product; the gap is named as a risk in §4 and the verdict. |
| Nice to Have 1: length | Applied. DBeaver, GitKraken and Tower merged into one row; the cost row cut from §1; §6's anchors paragraph cut; prose tightened. |
| Nice to Have 2: EV date cited to the wrong page | Applied. "Removed in 2024" is cited to the code-signing options page. |
| Nice to Have 3: Sentry pointer | Applied. Points to Studio 10's D2 options row (line 245, citing 07 §6). |
| Nice to Have 4: Studio 10's OV range | Applied. One line notes that Studio 10's "≈ 300–500" is superseded by Microsoft's $150–300. |
| Nice to Have 5: Yaak's 40% is a PPP discount | Applied. Verified that the pricing page shows it under "Purchasing Power Parity". |
| Nice to Have 6: merchant field not exhaustive | Applied. The method section lists FastSpring, Dodo Payments, Creem and Paddle's Romania support as not checked; §3 and Open question 4 say the field is not exhaustive. |
