# AI demand research — What individuals pay for

**Who reads this:** the maintainer deciding what, if anything, to build or sell, and the fork 08 author mapping demand pockets onto a one-person EU developer. **It owns:** the evidence that consumers, prosumers and freelancers pay for AI with their own money: market size, the share of users who pay, which categories earn, the price points that hold, and subscription retention, churn and refunds in AI apps. **It does not own:** start-up revenue league tables across all buyers (fork 01), company budgets (fork 02), named solo and tiny-team precedents (fork 04), services (fork 05), or the full catalogue of failures (fork 06). Those appear here only where they show something about individual buyers.

## How this was researched

All web sources were retrieved on 2026-11-29; each figure carries its own date. Route: web search and page fetches across survey publishers and app-data firms (Menlo Ventures 2025 and 2026, a16z Top 100 7th edition, Sensor Tower, Appfigures, RevenueCat, Adapty), company posts, reputable press (TechCrunch, STAT), and estimators (Sacra, Latka), labelled as such. The revision after review used page fetches only, as the search budget was spent; claims that could not be re-checked were dropped or marked Unverified.

Three kinds of statement, as in `docs/paid-team-layer-research.md` → `## How this was researched`:
- **Documented**: a source states it, and the URL is given.
- **Inference**: my own conclusion.
- **Unverified**: only a secondary source or an estimator states it, the figure is self-reported with no check, or sources disagree.

App-store figures from Sensor Tower and Appfigures are modelled estimates, not company disclosures. They count mobile in-app purchases only, so they miss web subscriptions. That is where most ChatGPT, Claude, Midjourney and Suno money is paid. I treat them as Documented estimates: the firm states the number, but the number is a model.

**Survivorship.** Almost every revenue figure below comes from a winner that chose to publish it. The base rates in `## Retention, churn and refunds` and `## Concentration and the long tail` are the counterweight.

Searches that found nothing usable: a primary revenue figure for Replika (only conflicting estimates); primary revenue for homework-helper apps (Gauth, Question.AI); an individual-versus-team revenue split for Granola, Gamma or Lovable; AI-specific price points from RevenueCat or Adapty; any consumer AI spending survey for Romania or the EU (all found are US-only or global).

## The market: size and who takes it

| Measure | Figure | Date of figure | Kind | Source |
|---|---|---|---|---|
| Global consumer AI spend | $12B | 2025 (survey Apr 2025) | Documented (Menlo estimate) | https://menlovc.com/perspective/2025-the-state-of-consumer-ai/ |
| Global consumer AI spend | $40B | 2026 (survey Jul 2026) | Documented (Menlo estimate) | http://menlovc.com/perspective/2026-the-state-of-consumer-ai/ |
| Share of 2025 consumer spend going to general assistants | 81%; ChatGPT alone ~70% of all spend | 2025 | Documented (Menlo estimate) | Menlo 2025, above |
| Specialist tools' share of 2025 spend; creative tools' share of that | ~18–20%; 45% | 2025 | Documented (Menlo estimate) | Menlo 2025, above |
| Gen AI mobile in-app revenue | ~$1.3B | 2024 full year | Documented (Sensor Tower estimate, quoted in search) | https://sensortower.com/blog/2025-state-of-mobile-ai-is-everywhere-on-mobile |
| Gen AI mobile in-app revenue | ~$1.9B; ChatGPT 63% of it, more than 12× the next app | H1 2025 | Documented (Sensor Tower estimate) | https://sensortower.com/blog/state-of-ai-apps-market-overview-2025 |
| Gen AI mobile in-app revenue | "more than tripled to top $5 billion" vs $4.33B in another write-up | 2025 full year | Unverified (two secondary reports of the same Sensor Tower report disagree) | https://techcrunch.com/2026/01/21/consumers-spent-more-on-mobile-apps-than-games-in-2025-driven-by-ai-app-adoption ; https://www.marketingdive.com/news/microdrama-apps-stand-on-mobile-heres-what-the-numbers-say/812610 |
| ChatGPT mobile in-app revenue | $3.4B | 2025 full year | Documented in secondary press (TechCrunch citing Sensor Tower) | TechCrunch, above |
| AI app mobile in-app revenue | "expected to surpass $4 billion", +36% on H2 2025 | H1 2026 (forecast) | Documented (Sensor Tower) | https://sensortower.com/press/sensor-tower-state-of-ai-2026-report-global-time-spent-on-generative-ai-apps-projected-to-more-than-double-year-over-year |
| Net mobile revenue of the five lab and assistant apps | ChatGPT $187M, Grok $8.7M, Claude $5M, Perplexity $3.1M, Gemini $1.7M | October 2025 | Documented (Appfigures estimate) | https://appfigures.com/resources/insights/20251121?f=3 |
| Claude net mobile revenue | $104M (+22%, +$19M on the month); ChatGPT +$39M (+15%) on the month, total not stated | October 2026 | Documented (Appfigures estimate, 2026-11-27) | https://appfigures.com/resources/insights/claude-mobile-revenue-october-2026 |

What these show:
- **Inference:** consumer money for AI is real, growing fast, and mostly collected by the labs. Claude's mobile net revenue grew about twentyfold from October 2025 to October 2026, so the labs' share is rising, not falling. The specialist pool start-ups compete for was about $2–2.5B in 2025 (18–20% of $12B), and creative tools took close to half of it. Menlo 2026 does not restate the split.
- **Documented:** Appfigures' January 2025 ranking found that "general assistants" built on lab models ("thin wrappers", excluding ChatGPT and Claude) had grossed $726M on mobile since 2023. Core models (ChatGPT) grossed $541M, graphics generators and photo/video editors $210M, and AI utilities $69M (https://appfigures.com/resources/insights/20250131?f=1). ChatOn, a ChatGPT wrapper, "grossed $135M in the last two years", second behind ChatGPT (https://appfigures.com/resources/insights/20250131/amp?f=3; the page's date metadata is inconsistent, January vs December 2025).
- **Inference:** the wrapper figure is a 2023–2024 window, before ChatGPT's own app took 63% of the category. It is not evidence that wrappers still earn in 2026.

## Who pays, and how much

Three sources give three very different "share who pay" figures. They measure different things.

| Measure | Figure | Date | Kind | Source |
|---|---|---|---|---|
| Global AI users who pay | ~3% | 2025 | Documented (Menlo's estimate from $12B ÷ 1.8B users × $20) | Menlo 2025 |
| US AI users who pay for at least one AI product, self-reported, including a family member or employer paying | 55% | survey Jul 2026, n=5,067 | Documented (Menlo / Morning Consult) | Menlo 2026 |
| US consumers in a card/e-receipt panel with an active paid personal subscription to ChatGPT, Gemini or Claude | 4.5% (2.1% a year earlier) | August 2026 | Documented (a16z / YipitData) | https://a16z.com/100-gen-ai-apps-7/ |
| Users paying for one AI product who pay for a second | 13% | 2026 | Documented (a16z / YipitData) | a16z 7th edition |
| Who pays among Menlo payers | 48% pay themselves, 34% a family member or friend, ~20% an employer or school | Jul 2026 | Documented | Menlo 2026 |

- **Inference:** the 55% is self-reported and counts any paid product, bundles and someone else's card included; the 4.5% is observed spend on three labs' plans. The share paying their own money for a dedicated AI product sits much nearer the low figures. The 13% figure matters most to a start-up: most payers buy one AI product, usually a general assistant.

Spend per payer:
- **Documented (Menlo 2026):** a typical payer spends $20–49 a month. Payers spend $55 a month when paying out of pocket and $95 when an employer or school pays. The top 14% of payers spend over $100 a month and account for 60% of consumer AI spend.
- **Documented (a16z 7th edition, card data, August 2026):** the median payer spends $25 a month. The top 1% average $903 a month and account for 19.5% of observed spend, more than the bottom 50% (16.6%).
- **Documented (a16z 7th edition):** top spenders over-index on automation and building tools (n8n, fal, Manus, Hermes Agent) and on creative tools (Higgsfield, Figma, HeyGen). Claude has 7.3% of its consumer payers on the $100-a-month Max plan, against 1.3% for Google and 1.1% for ChatGPT on comparable tiers.
- **Documented (Menlo 2026):** among AI users, 21% of regular agent users pay $100+ a month, against 5% of paying non-agent users. Agent users name Codex (35%), Claude Code/Cowork (32%) and Perplexity (24%) as their agents.
- **Inference:** there are two markets: a mass market at $8–25 a month held by the labs' assistants, and a small power-user market at $100–900+ a month where creative and agent tools sell and most growth comes from. Many of those power users are freelancers, creators and developers spending on work.

## Which categories earn

The table lists named products whose buyers are mainly individuals or prosumers. Fork 01 owns the full league table, so only the buyer side matters here.

| Category | Product | Figure | Date | Buyer | Kind | Source |
|---|---|---|---|---|---|---|
| Creative: video | Higgsfield | "crossed $1 billion" run rate (last 4 weeks × 13); ~1M paying subscribers; 32M+ users; subscriptions fell from >90% to just over 60% of revenue | Sep 2026 | creators, agencies, brands, D2C advertisers | Documented (company post; run rate, not earned revenue) | https://higgsfield.ai/blog/higgsfield-1b-annualized-revenue-run-rate |
| Creative: music | Suno | 2M paid subscribers, $300M ARR | Feb 2026 (CEO post) | consumers and creators | Unverified (CEO statement, reported in press; primary page refused fetch) | https://www.musicbusinessworldwide.com/suno-hits-2m-paid-subscribers-300m-annual-revenue/ |
| Creative: image | Midjourney | ~$500M revenue, bootstrapped | 2025 | consumers and creators | Unverified (estimators only) | https://sacra.com/c/midjourney/ |
| Creative: photo | Photoroom | €50M ARR in 2023, profitable; ~$94M ARR by end 2024 | 2023 / 2024 | resellers, small sellers | 2023 figure Documented (CEO interview, secondary); 2024 figure Unverified (Sacra) | https://tech.eu/2025/04/16/we-have-spent-millions-on-ai-training-data-says-photoroom-ceo-who-wants-to-make-the-internet-more-beautiful/ ; https://sacra.com/c/photoroom |
| Coding for non-developers | Lovable | $400M ARR (Feb 2026), after $100M (Jul 2025), $200M (Nov 2025), $300M (Jan 2026); 146 employees | Feb 2026 | individuals, start-ups, increasingly enterprise (Klarna, HubSpot named; no split published) | Documented (company, via TechCrunch; not audited) | https://techcrunch.com/2026/03/11/lovable-says-it-added-100m-in-revenue-last-month-alone-with-just-146-employees/ |
| Productivity: slides | Gamma | $100M ARR, ~50 people, profitable | Nov 2025 | individuals, SMB | Documented (company press release) | https://www.businesswire.com/news/home/20251110805751/en |
| Productivity: hardware notetaker | Plaud | software ARR above $100M after 2M+ devices; self-funded | 2026 | professionals | Unverified (company claim in secondary press) | https://goodfest.westfield.com/2026/06/plaud-says-its-software-business-topped-100m-in-arr-after-shipping-over-2m-ai-notetakers/ |
| Education: language | Speak | >$100M annualised revenue | Nov 2025 | consumers | Unverified (press and trackers) | https://www.arr.club/speak/speak-arr-nearing-50m-growth-with-100-yoy |
| Health: calorie tracking | Cal AI | >15M downloads, >$30M annual revenue in under two years; acquired by MyFitnessPal; team of 7 employees | Mar 2026 | consumers | Documented (acquirer's statement, via TechCrunch) | https://techcrunch.com/2026/03/02/myfitnesspal-has-acquired-cal-ai-the-viral-calorie-app-built-by-teens |
| Companionship | Character.AI | $23.6M revenue in 2025 and $41.9M gross for Jan–Sep 2026, per a sworn statement in its Chapter 11 case (filed 2026-11-09); c.ai+ at $9.99/month | 2025–2026 | consumers | Unverified (Sacra quoting the filing; the filing itself not read) | https://sacra.com/research/character-ai/ |
| Companionship: category | 337 revenue-earning apps; $82M H1 2025; >$120M projected for 2025; top 10% of apps take 89% | 2025 | consumers | Documented (Appfigures, via TechCrunch) | https://techcrunch.com/2025/08/12/ai-companion-apps-on-track-to-pull-in-120m-in-2025 |
| Companionship: category | romantic/NSFW apps $162.8M gross, general companion apps $164.8M | H1 2026 | consumers | Unverified (Appfigures data as reported by Decrypt) | https://decrypt.co/373395/this-is-how-much-your-boyfriend-is-spending-on-ai-girlfriends |

**Documented (a16z 7th edition, August 2026 card data):** the spend list ranks Superhuman #4, Suno #7, ElevenLabs #10 and Plaud #16, with Midjourney, HeyGen, Kling and Topaz Labs also on it. NSFW products, which are excluded, would have made up over 20% of the web traffic list.

What the categories have in common (**Inference** from the table):
- **Creative production pays best.** Its buyers often use the output for money: ads, product photos, content.
- **Habit utilities with one narrow job earn tens of millions, then get bought or copied.** Cal AI turns a food photo into calories, at about $2.49 a month or $29.99 a year (Unverified, https://lushbinary.com/blog/build-ai-calorie-tracker-app-like-cal-ai-mvp-guide/).
- **App-building for non-developers became one of the largest categories within a year.** How much is paid by individuals rather than companies is not published.
- **Companionship grew but stays small per company.** Mobile spend was $82M in H1 2025. If the Decrypt figures hold, it was about $327M in H1 2026, roughly four times as much, though the two counts may define the category differently. Even so, its largest US name earned $23.6M in 2025 and is in Chapter 11, and the category faces the most regulatory pressure.
- **Standalone writing was absorbed.** ChatGPT "decimated" Jasper's prosumer and small-business revenue (Unverified, Sacra: https://sacra.com/research/copy-ai-jasper-ai-writing-tools). Menlo 2025 found 91% of AI users default to a general assistant for nearly every task.
- **Health shows unmet use but hard monetisation.** In Menlo 2025, 71% of adults do health research and only 20% use AI for it. The one clinical therapy app in this sample, free to its users, shut down (Woebot, below), so it shows a regulatory cost, not a failure of paid demand.

Prosumer buyers blur into business buyers:
- **Documented:** Higgsfield names brands, agencies, studios and 390 Fortune 500 companies among its users.
- **Documented:** Granola raised at a $1.5B valuation in March 2026 while expanding to enterprise, naming Vanta, Gusto, Asana and Cursor as customers (https://techcrunch.com/?p=3105909). Its pricing page now offers Basic $0, Business $14 per user ("individuals or small teams") and Enterprise $35 per user, with no individual-only tier (https://www.granola.ai/pricing).
- **Documented:** Speak runs "Speak for Business" with 200+ customers, as of Dec 2024 (https://techcrunch.com/2024/12/10/openai-backed-speak-raises-78m-at-1b-valuation-to-help-users-learn-languages-by-talking-out-loud).
- **Inference:** a prosumer product that succeeds tends to move up to team billing.

## Price points that hold

| Tier | Examples | Kind | Source |
|---|---|---|---|
| ~$5–8 a month, ad-supported | ChatGPT Go ($8 in the US, cheaper by region); free for 12 months in India from Nov 2025 | Documented | https://openai.com/index/introducing-chatgpt-go/ ; https://techcrunch.com/2025/10/27/openai-offers-free-chatgpt-go-for-one-year-to-all-users-in-india |
| ~$2.50–10 a month, single-job app | Cal AI (~$2.49/mo, Unverified); Character.AI c.ai+ $9.99 | mixed | above |
| $14–20 a month, the standard tier | ChatGPT Plus, Perplexity Pro $20; Granola Business $14; Google AI tier $19.99 (May 2025) | Documented | https://techcrunch.com/2025/07/02/perplexity-launches-a-200-monthly-subscription-plan/ ; https://www.granola.ai/pricing ; https://9to5google.com/2025/05/15/google-one-150-million/ |
| $100–200 a month, power tier | Claude Max from $100; ChatGPT Pro and Perplexity Max at $200 | Documented | a16z 7th edition; OpenAI Go launch page; TechCrunch on Perplexity |
| Credits and usage on top of a subscription | Higgsfield (subscriptions "just over 60%", on-demand usage the rest by Inference); Perplexity added credits in 2026; Gamma's credit-based freemium | Documented (Higgsfield's 60%); Unverified (Perplexity, Gamma) | Higgsfield post; https://techstartups.com/2026/04/08/perplexity-revenue-surges-50-as-ai-startup-shifts-from-search-to-autonomous-ai-agents/ |

How payers are charged:
- **Documented (Menlo 2026):** 50% of payers are on flat monthly plans, 26% on annual plans, 17% on usage-based pricing, and 15% on a mix of subscription and usage.
- **Documented (a16z 7th edition, 44 AI-native web products):** 84% offer paid subscriptions, 64% usage charges or credits, 14% ads, and 2% transaction fees.

Price compression at the bottom:
- **Unverified:** OpenAI projected (The Information, as relayed by secondary sites) that ChatGPT Plus subscribers would fall from 44 million in 2025 to about 9 million in 2026. Over the same period, Go subscribers would rise from 3 million to 112 million (https://www.shopifreaks.com/openai-forecasts-8-chatgpt-go-tier-will-drive-consumer-subscribers-to-122m-this-year-as-plus-subscribers-fall-80/). If true, the lab is moving its mass market down to $8 with ads.
- **Documented:** ChatGPT advertising reached a $1B annualised run rate in August 2026 (a16z 7th edition).
- **Documented:** incumbents bundle AI into subscriptions people already hold. Microsoft added Copilot to Microsoft 365 Personal and Family for most of its 84 million consumer subscribers in January 2025, raising the US price by $3 a month (https://www.microsoft.com/en-us/microsoft-365/blog/2025/01/16/copilot-is-now-included-in-microsoft-365-personal-and-family/). Google One passed 150 million subscribers in May 2025, with its $19.99 AI tier accounting for "millions" (Documented in secondary press, Reuters via https://9to5google.com/2025/05/15/google-one-150-million/).
- **Inference:** a $10–20 specialist app competes with an assistant at $8 or free, or bundled into a subscription the buyer already has. Prices hold where the product delivers what the assistant does not (a finished creative artifact, a device, a habit loop, heavy compute), and at the $100+ top, where power users buy capacity.

## Retention, churn and refunds

The best data here is RevenueCat's, because it measures paid subscriptions directly.

| Metric (median) | AI apps | Non-AI apps | Date | Kind | Source |
|---|---|---|---|---|---|
| Trial-to-paid conversion | 8.5% | 5.6% | SOSA 2026 (Mar 2026) | Documented (RevenueCat, via TechCrunch) | https://techcrunch.com/2026/03/10/ai-powered-apps-struggle-with-long-term-retention-new-report-shows |
| Download-to-paid | 2.4% | 2.0% | same | Documented | same |
| Year-1 realised LTV per payer | $30.16 | $21.37 | same | Documented | same |
| 12-month retention, monthly plans | 6.1% | 9.5% | same | Documented | same |
| 12-month retention, annual plans | 21.1% | 30.7% | same | Documented | same |
| Refund rate | 4.2% | 3.5% | same | Documented | same |
| Share of subscriptions sold on monthly plans | 59.8% | 26.2% | same | Unverified (one secondary summary; not on the RevenueCat or TechCrunch pages) | https://www.mobilemarketingreads.com/?p=50360 |

- **Documented:** RevenueCat's August 2026 study covered 3,519 AI app configurations and 50M+ paid subscriptions started from July 2024 to June 2025. Median one-year retention was 13.9% for the top 30% of apps, 5.3% for the middle and 1.4% for the bottom. Utilities and Education lean high-retention, while Photo & Video and Media & Entertainment lean low. Apps launched in 2024 or later are over-represented in the low group by 20.2 points (https://www.revenuecat.com/blog/growth/ai-app-retention-study).
- **Documented:** AI-powered apps are 27.1% of all subscription apps, and 61.4% of Photo & Video apps (TechCrunch on SOSA 2026, above).
- **Unverified:** Barclays data relayed by several outlets showed web traffic falling in mid-2025 for Lovable (about −40%), v0 (−64%) and Bolt (−27%) (https://analyticsindiamag.com/ai-features/lovable-is-dying-again). Lovable's revenue kept rising, which suggests the lost traffic was mostly free users.
- **Documented (a16z 7th edition):** Claude's daily sessions declined in July and August 2026 and its churn rose. Only 8% of US ChatGPT subscribers also pay for Claude.

**Inference:** AI apps convert more trials and earn more per payer in year one than other apps, and keep payers worse. The typical AI subscription is monthly and gone within a year. That suits paid acquisition and punishes long payback. Photo and video, the largest specialist category, is also the low-retention one, so its revenue depends on a steady inflow of new buyers.

## Concentration and the long tail

- **Documented (RevenueCat SOSA 2026, all apps, not AI-specific):** 17% of new apps reach $1k MRR within two years, and 4.6% reach $10k MRR. The average app makes about $72 a month after one year, and the top 10% make more than $2,500 (https://www.revenuecat.com/sosa-26-insights).
- **Documented (Adapty, 2025 data, all apps):** the top 10% of apps capture 94.5% of subscription revenue, up from 92.7% in 2023 (https://adapty.io/blog/markdown/mobile-app-monetization-2026.md).

**Inference:** a consumer AI app has power-law odds: about one new app in six reaches $1k MRR in two years, one in twenty $10k. Nothing found suggests AI apps beat those odds; better conversion is offset by worse retention and a crowded field.

## Failures and absorption among consumer products

| Product | What happened | Date | Kind | Source |
|---|---|---|---|---|
| Lensa AI (avatars) | >$37M net revenue in the 60-day avatar trend; AI photo apps' group spend fell from about $1.8M a day at the peak to about $507K within weeks | Dec 2022 – Feb 2023 | Documented (Appfigures; TechCrunch) | https://appfigures.com/resources/insights/20230106?f=5 ; https://techcrunch.com/2023/02/13/the-ai-photo-app-trend-has-already-fizzled-new-data-shows |
| Humane AI Pin (~$700 device) | sales stopped; assets sold to HP for $116M; devices disconnected | Feb 2025 | Documented in press | https://www.androidcentral.com/apps-software/humane-announces-its-departure-from-the-ai-scene-hp-acquires-it-for-usd116-million |
| Woebot (therapy chatbot, free to users, ~1.5M users over its life) | consumer app retired at the end of June 2025; founder blamed the cost of FDA authorisation and the lack of an FDA route for LLMs | Jul 2025 | Documented (STAT) | https://www.statnews.com/2025/07/02/woebot-mental-health-chatbot-shuts-down-founder-says-ai-moving-faster-than-regulators/ |
| Character.AI | ended open-ended chat for under-18s by 25 Nov 2025, after lawsuits over teen suicides and proposed legislation; the FTC was probing it and six others | Oct 2025 | Documented (TechCrunch; Fortune for the FTC) | https://techcrunch.com/2025/10/29/character-ai-is-killing-the-chatbot-experience-for-minors/ ; https://fortune.com/2025/10/29/character-ai-ban-children-teens-chatbots-regulatory-pressure-age-verification-online-harms |
| Character.AI | in a Chapter 11 case by November 2026 | Nov 2026 | Unverified (Sacra quoting the filing) | https://sacra.com/research/character-ai/ |
| Jasper (writing) | prosumer and SMB revenue hit by ChatGPT; layoffs from July 2023; pivot to enterprise | 2023–2024 | Unverified (Sacra and press) | https://sacra.com/research/copy-ai-jasper-ai-writing-tools |
| Tome (slides) | 25M users on an almost fully free offer, about $3.5M ARR | before 2025 | Unverified (Sacra, comparing it to Gamma) | https://sacra.com/c/gamma/ |
| Cal AI | absorbed, though as a success: bought by MyFitnessPal, an incumbent with 200M+ registered accounts | Mar 2026 | Documented (TechCrunch); 200M figure Unverified | TechCrunch, above |

**Inference:** consumer AI failure takes four shapes: a fad that peaks within weeks (Lensa), hardware a phone already covers (Humane), a regulatory wall in health and minors (Woebot, Character.AI), and absorption by the general assistant or an incumbent's bundle (Jasper). Tome against Gamma is the clearest evidence here that usage is not demand.

## What this means for a small team

All **Inference**, for fork 08 to test:
- A start-up's pool is the specialist remainder of the market, and creative production holds about half of it. The winners in creative production and in app-building for non-developers are now funded companies with hundreds of millions in ARR.
- In this file's sample, single-job habit apps are the one consumer shape where a team under ten has a documented result (Cal AI: 7 employees, >$30M a year). It won through distribution, not technology: third-party model APIs (Unverified, Latka) and influencer marketing (Unverified, https://founderpath.com/resources/zach-yadegari-cal-ai-onboarding-tests-and-influencer-marketing/watch). Self-reported solo consumer and prosumer precedents exist, such as AI photo products sold by indie makers. Fork 04 owns them, and a sample of one is not a rule.
- Developers paying for coding tools as individuals are out of this fork's scope, which covers coding for non-developers; fork 01 owns that category. Individual tiers there run from $8 to $200 a month (Cursor, https://cursor.com/pricing, retrieved 2026-11-29).
- Consumer AI apps reward paid acquisition and paywall iteration, then lose most payers within a year. Deep infrastructure work earns nothing extra there.
- The high-spend segment ($100+ a month) buys agents and building tools. The maintainer's skills sit closest to it, and the labs hold it: Codex and Claude Code are each named by about a third of agent users in Menlo 2026. Together that is at most two-thirds, and likely fewer, because one user can name both.
- Every survey with numbers is US-only. Sensor Tower shows Europe's AI in-app revenue up 121% half-on-half in H1 2025 (Documented, blog above), but gives no level.

## Open questions

- Would creators or small sellers, the paying video segment here, pay individually for video analysis (scenewise) rather than generation? Test: a priced landing page shown to one creator community.
- Is there a channel (a community, a creator, a marketplace) that could deliver the first 1,000 installs of a single-job utility without paid ads? Distribution decides this shape, so the channel comes first.
- Do EU individuals pay at US rates, and does VAT plus app-store fees make a €5–10 consumer price unworkable for a sole trader in Romania? No source found answers this. The EU Digital Markets Act terms for alternative payments and web checkout in the app stores are the thing to check.
- Does the $100+ a month power-user segment buy anything from independent makers besides the labs' agents and the funded creative platforms? The a16z list names n8n, fal, Manus and Hermes Agent, none of them solo products. A test would be asking ten heavy Claude Code users what else they pay for.
- How much of Lovable-style "individual" revenue is really freelancers and agencies billing clients? If most of it is, this pocket belongs with forks 04 and 05.

## Fork verdict

Individuals do pay for AI. Consumer AI spend was an estimated $12B in 2025 and $40B in 2026. AI apps convert trials better and earn more per payer in year one than other apps. The demand is real and documented. But it is concentrated: one general assistant took about 70% of 2025 spend, most payers buy only one AI product, and the median payer spends about $25 a month. The labs' mobile revenue keeps rising (Claude $104M net in October 2026), and incumbents bundle AI into existing subscriptions (Microsoft 365, Google One). Specialist demand that pays sits mainly in creative production, app-building for non-developers, notetaking and narrow habit utilities. The leaders in the first two are now funded companies with nine- or ten-figure run rates. AI subscriptions churn faster than other subscriptions: about 6% of monthly payers remain after a year. Revenue across apps follows a power law: 17% of new apps reach $1k MRR in two years and 4.6% reach $10k. Companionship grew but its best-known US company is in Chapter 11. The one tiny-team consumer success in this file's sample (Cal AI) won through distribution and was absorbed by an incumbent. That hints that marketing skill matters more than engineering depth, which fits the maintainer's assets weakly; fork 04's wider sample of precedents should settle it. Confidence is moderate to high on the market shape, which comes from several independent data sources that agree. It is low on individual company figures, many of which are self-reported or estimated, and absent for EU buyers, for whom no survey was found.

## Review response

- MF1 applied: the causal clause is gone. The line now says only "Speak for Business, 200+ customers (Dec 2024)".
- MF2 applied: prices now come from Granola's pricing page (Basic $0, Business $14, Enterprise $35; there is no $18 Individual tier). The point now reads as Granola's enterprise expansion, Mar 2026, Documented by TechCrunch. The February-change claim is dropped.
- SF1 applied: added an October 2026 row (Claude $104M net, +22%; ChatGPT +$39M, +15%) and a line in the inference and in the verdict that the labs' share is rising.
- SF2 applied: the companionship conclusion now compares H1 2025 ($82M) with H1 2026 (~$327M, Unverified, possibly a different definition) instead of the 2025 full-year figure.
- SF3 applied: Character.AI now shows $23.6M 2025 revenue and $41.9M gross for Jan–Sep 2026 from the Chapter 11 filing, Unverified because it is Sacra quoting a filing I did not read. The $50M target is dropped and the "Searches that found nothing" line is corrected. The Chapter 11 case is added to the failures table.
- SF4 applied: the 10% share is dropped (Fortune does not state it either). The row now cites lawsuits and proposed legislation from TechCrunch, and the FTC probe from the linked Fortune article.
- SF5 applied in part: the price is now ~$700 and the returns claim and subscription are dropped. The Verge could not be fetched.
- SF6 applied: the caveat is removed, the page is quoted directly, and the inconsistent date metadata is noted.
- SF7 applied: the $43M → $18M figures are dropped (Business of Apps returned 403). The TechCrunch group figures ($1.8M → ~$507K a day) replace them.
- SF8 applied: now reads "about a third each; together at most two-thirds, likely fewer".
- SF9 applied: Lovable's buyer is now "individuals, start-ups, increasingly enterprise (no split published)". The dev.to claim is dropped.
- SF10 applied: fork 07 → fork 08 in both places.
- SF11 applied in part: the line is scoped to "this file's sample" and defers to fork 04, and the verdict is softened to "hints". Photo AI is named only generically, because its revenue page could not be fetched (TrustMRR 404) and a figure without a source is not written.
- SF12 applied: Woebot is labelled "free to users", the section is renamed "consumer products", and the health inference now calls it a regulatory cost, not a failure of paid demand.
- SF13 applied: added Microsoft 365 (Copilot included for most of 84M consumer subscribers, +$3/month US, Jan 2025, Microsoft blog) and Google One (150M subscribers, AI tier $19.99 with "millions", May 2025, secondary). Duolingo, Canva and Notion are not added, as no figures were re-checked.
- SF14 applied in part: one line states that fork 01 owns developer coding tools and gives Cursor's current individual tiers ($8–200, pricing page). No subscriber figures were added.
- NtH1 applied: only the 60% subscription share is labelled Documented; the usage remainder is labelled Inference.
- NtH2 applied: the 59.8% / 26.2% row is marked Unverified.
- NtH3 applied: changed to "end of June 2025".
- NtH4 applied: open question 3 now names the EU DMA alternative-payment terms as the thing to check.
- NtH5 applied in part: the method paragraph and several sections are trimmed. The body is about 4,200 words by `wc -w` with tables and URLs (about 4,150 without URLs), before this response. The extra length is the new figures the review asked for.
