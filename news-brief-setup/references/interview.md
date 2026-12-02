# Interview guide

Ask these in rounds. **R** = required, **O** = optional (default shown). The field in `code` is where the answer goes in the profile (see `profile-schema.md`).

Tone: friendly and quick. Explain *why* you're asking only when it isn't obvious.

---

## Round 1 — About you

1. **R** What should the brief call you? → `reader.name`
2. **R** What do you do, or what are you working towards? (job, studies, business, "just curious") → `reader.role`
3. **R** What do you mainly want the brief *for*? Pick any: stay informed generally · do better at work · interviews / exams / group discussions · investing · building a business · research · conversation/small talk · other → `reader.goals[]`
4. **O** Your time zone? (default: ask the device/location; if unknown, UTC) → `schedule.timezone` — store an IANA name like `Asia/Kolkata`, `America/New_York`.

## Round 2 — Where in the world

5. **R** Which regions matter most, in order? (e.g. "India first, then US, then global") → `coverage.regions[]` (ordered)
6. **O** Anything local — a city or state? (default: none) → `coverage.local`
7. **O** What time window should each brief cover? Options: since the last brief / last 24 hours / previous calendar day in your time zone (default: previous calendar day) → `coverage.window`

## Round 3 — Topics and sections (the most important round)

8. **R** Which topics do you want? Offer a broad starting menu and let them add their own, e.g.: business & companies · markets · economy & policy · politics · world affairs · technology · AI · startups & funding · science · health · climate & energy · sports · entertainment & culture · their industry · other.
   For **each** topic they pick, ask follow-ups until it's specific:
   - What exactly inside it? (sub-topics, angles)
   - Anything inside it you *don't* want?
   - How many stories, roughly? (default: 3–5)
   → each becomes one entry in `sections[]` with `title`, `focus`, `exclude`, `stories`.
9. **R** Order the sections the way you'd like to read them. → order of `sections[]`
10. **O** Specific companies, people, products, teams, tickers or keywords to always track? (default: none) → `coverage.watchlist[]`
11. **O** Topics or kinds of stories to never include? (e.g. celebrity gossip, crime, crypto) (default: none) → `coverage.exclude[]`

## Round 4 — Sources

12. **O** Any outlets you trust and want prioritised? (default: none named → "reputable, established outlets and primary sources") → `sources.prefer[]`
13. **O** Any outlets to avoid? (default: none) → `sources.avoid[]`
14. **O** Paywalled sources: include with a note, or skip? (default: include, mark "(paywall)") → `sources.paywall`

## Round 5 — Length and style

15. **R** How long should it take to read? 3 min / 5 min / 10 min / 15–20 min → `style.read_minutes`
16. **O** Story format: one-liners · 2–3 line summaries · short paragraphs (default: 2–3 lines) → `style.story_format`
17. **O** Add a "Why it matters" line to each story? If yes — from whose point of view? (default: yes, from the reader's role and goals) → `style.why_it_matters`, `style.lens`
18. **O** Tone: neutral & crisp · conversational · analytical (default: neutral & crisp) → `style.tone`
19. **O** Language of the brief? (default: English) → `style.language`
20. **R** Should every story link to its source? (default: yes) → `style.links`

## Round 6 — Extras (offer as a multi-select; each one picked gets a follow-up)

21. **O** Which extras? (default: Top stories only)
   - **Top stories** at the start — how many? (default 3) → `extras.top_stories`
   - **Markets snapshot** — which indices/assets? (they name them, e.g. Nifty 50, S&P 500, Bitcoin, gold, a currency pair) → `extras.markets[]`
   - **What to watch today** — scheduled events, earnings, data releases → `extras.watch_today`
   - **Concept / term of the day** — in which field? → `extras.concept_of_day`
   - **Reading list** — longer reads; from which publishers or types (research reports, essays, papers)? how many? → `extras.reading_list`
   - **Number of the day** → `extras.number_of_day`
   - **Quote of the day** (from news, attributed) → `extras.quote_of_day`
   - **Something they named themselves** → `extras.custom[]` (title + description)
22. **O** A weekly wrap instead of the daily brief on one day? Which day, and what should it include? (default: none) → `extras.weekly_wrap`

## Round 7 — Delivery

23. **R** Where should the brief appear?
   - in the chat (default)
   - as a document / artifact they can keep (Claude Docs or a page if available, otherwise a Markdown file)
   - as a downloadable file — PDF / Word / Markdown
   - sent through a connected app — Gmail draft/email, Notion page, Google Doc, Slack message (name which)
   → `delivery.destination`, `delivery.format`, `delivery.target` (e.g. email address, Notion page name — never passwords)
24. **O** Should it end with a 3-line summary suitable for a phone notification? (default: yes) → `delivery.notification_summary`
25. **O** Do you plan to run it on a schedule? What time? (default: no — on demand) → `schedule.time`, `schedule.days`. Just record it; the scheduling guide explains how.
26. **O** Name for your skill? (default `my-news-brief`; lowercase-hyphens) → `skill_name`

---

## Probing tips

- If an answer is vague ("tech stuff"), offer 4–6 concrete sub-options and let them choose.
- Ask for one example of a story they'd *love* to see and one they'd *skip*. Use them to write `focus` and `exclude`.
- If their total story count doesn't fit the read time, point it out: roughly 2 stories per minute for 2–3 line summaries, 1 per minute for paragraphs. Let them pick which to trim.
- Don't move on with a required field empty.
