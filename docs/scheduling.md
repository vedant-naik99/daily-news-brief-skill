# Running the brief on a schedule

The generated skill runs whenever the user asks ("give me my news brief"). To get it automatically every morning, they can create a **scheduled task** in Claude.

## Claude (web, desktop, mobile)

Scheduled tasks are available on some Claude plans and surfaces; features change, so tell the user to check Claude's help centre if they can't find it.

The simplest route: in a new chat, ask Claude:

> Create a scheduled task called "Daily News Brief" that runs every day at **{time}** in **{timezone}**. Each run should use my **{skill_name}** skill to produce today's brief and finish with the short notification summary.

Fill in the braces from the profile. Tips to pass on:

- Pick a time 10–15 minutes **before** they want to read it; a run takes a few minutes.
- Times on the hour are busy; e.g. 8:47 is better than 9:00.
- Turn on notifications for the task if they want a phone alert.
- The skill and web search must both be enabled on their account.
- If the brief should land in Gmail/Notion/Google Docs/Slack, that connector must be connected for scheduled runs too.

## Claude Code

Put the skill in `~/.claude/skills/<skill_name>/`, then run it from cron or another scheduler, e.g.:

```cron
47 8 * * *  cd ~ && claude -p "Use my {skill_name} skill to produce today's news brief" >> ~/news-brief.log 2>&1
```

Web access must be allowed for that session (WebSearch/WebFetch permissions).

## Changing the schedule

Ask Claude to update or pause the scheduled task. Changing *what* the brief covers is done by re-running the setup skill ("update my news brief") and uploading the new zip — the scheduled task keeps working as long as the skill name stays the same.
