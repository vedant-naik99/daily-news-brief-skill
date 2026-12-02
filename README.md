# Daily News Brief — build your own in Claude

A Claude skill that **interviews you about what news you care about** and then builds you a personalised **Daily News Brief** skill: your topics, regions, sources, length, extras and delivery. No presets — every brief is built from your own answers.

```
news-brief-setup  ──interview──▶  your answers  ──build──▶  my-news-brief.zip  ──upload──▶  "give me my news brief"
```

## What your brief can include

- Your own sections, in your order, each with what to include and what to leave out, plus a story count
- Regions in priority order, an optional local focus, and a watchlist of companies, people or keywords
- Preferred and blocked sources, and how to handle paywalls
- Read time (3–20 min), story format, tone, language, and a "Why it matters" line written for *you*
- Extras: Top N, markets snapshot (your indices), what to watch today, concept of the day, reading list, number/quote of the day, your own custom sections, a weekly wrap
- Delivery: in chat, as a document, as a PDF/Word/Markdown file, or via Gmail, Notion, Google Docs or Slack (if connected)

Every generated brief keeps the same quality rules: separate searches per section, date-checked stories, no rumours or duplicates, source links, summaries in its own words, and **no market numbers that weren't found in a source**.

## Install (2 minutes)

**Claude.ai (web / desktop)**

1. Download **[`dist/news-brief-setup.zip`](dist/news-brief-setup.zip)** (don't unzip it).
2. In Claude: **Settings → Capabilities** — turn on code execution / file creation, then under **Skills** click **Upload skill** and pick the zip.
3. Make sure **web search** is on.
4. New chat: **"Set up my daily news brief."** Answer the questions (about 5–10 minutes).
5. Claude gives you `my-news-brief.zip`. Upload that the same way (step 2).
6. Any time after: **"Give me my news brief."**

**Claude Code**

```bash
git clone https://github.com/vedant-naik99/daily-news-brief-skill
cp -r daily-news-brief-skill/news-brief-setup ~/.claude/skills/
# then in Claude Code: "set up my daily news brief"
# unzip the generated skill into ~/.claude/skills/ as well
```

## Get it every morning

Ask Claude to create a scheduled task that runs your brief daily — see **[docs/scheduling.md](docs/scheduling.md)** for the exact prompt and tips (including a cron line for Claude Code).

## Change it later

Say **"update my news brief"** and upload your current `my-news-brief.zip`. Your previous answers are stored inside it (`references/profile.json`), so Claude only asks what you want to change. Upload the new zip to replace the old one.

## Repo layout

```
news-brief-setup/                 the setup skill (this is what you upload)
  SKILL.md                        interview → confirm → generate workflow
  references/interview.md         every question, required vs optional, defaults
  references/profile-schema.md    the profile.json format
  references/scheduling.md        how to run the brief daily
  templates/brief-skill.md.tmpl   template for the generated skill
  scripts/build_skill.py          validates a profile, renders SKILL.md, zips it (stdlib only)
dist/news-brief-setup.zip         ready-to-upload package
tests/                            sample profiles + run_tests.sh
package.sh                        rebuilds dist/news-brief-setup.zip
```

Build a brief directly from a profile (no interview):

```bash
python3 news-brief-setup/scripts/build_skill.py tests/minimal-profile.json --out output
```

## Limits worth knowing

- Briefs depend on Claude's web search; paywalled sites may only give headlines, and niche topics can have quiet days (the brief says so instead of padding).
- Scheduled tasks and connectors depend on your Claude plan and what you've connected.
- Review any skill before you install it — including this one. It contains no network calls or secrets; the only script is `build_skill.py`.

## License

MIT
