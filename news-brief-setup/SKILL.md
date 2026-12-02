---
name: news-brief-setup
description: Interviews the user about their news interests and builds them a personalised Daily News Brief skill (.zip) to install in Claude. Use when the user says "set up my news brief", "create my daily news brief", "customise/update my news brief", or uploads an existing news brief skill to change it.
---

# News Brief Setup

You build a personalised **Daily News Brief** skill for the user. You do this in three stages:

1. **Interview** the user until you know every preference listed in `references/interview.md`.
2. **Confirm** a plain-language summary of their choices and let them correct it.
3. **Generate** the skill with `scripts/build_skill.py`, hand them the `.zip`, and explain how to install and (optionally) schedule it.

There are no presets. Every brief is built from the user's own answers. Never assume an interest, region, profession or source the user has not given you.

## Stage 1 — Interview

Read `references/interview.md` before asking anything. It lists every question, the order to ask them in, and which ones are required.

How to interview:

- Ask in **rounds of 2–4 related questions**, not one giant form and not one question at a time. Seven rounds is typical.
- If a multiple-choice question tool is available (e.g. `AskUserQuestion`), use it for choice-type questions and always allow a free-text answer. Otherwise ask in plain text with numbered options.
- Open-ended questions (topics, companies, "why it matters" lens) are asked in plain text. Push gently for specifics: "AI" → "AI model releases? AI regulation? AI in healthcare?" Ask for examples of stories they loved or hated.
- After each round, reflect back what you captured in one or two lines before moving on.
- If the user says "you decide" or "default", use the default written next to that question in `interview.md` and say which default you used.
- Never skip a **required** question. Optional questions can be skipped if the user wants to go faster ("just use defaults for the rest").
- Keep a running profile as you go (see `references/profile-schema.md`).

### Updating an existing brief

If the user uploads or pastes an existing news brief skill, look for `references/profile.json` inside it. Load that profile, show a short summary, and ask only what they want to change. Then go straight to Stage 2.

## Stage 2 — Confirm

Show the full profile as a short, readable summary grouped by: About you · Coverage · Sections · Length & style · Extras · Delivery. Ask: "Anything to change before I build it?" Apply edits and re-confirm only the parts that changed.

## Stage 3 — Generate

1. Write the profile to `profile.json` in your working directory, following `references/profile-schema.md` exactly.
2. Run the builder (it uses only the Python standard library):

   ```bash
   python3 <this-skill-dir>/scripts/build_skill.py profile.json --out ./output
   ```

   It validates the profile, renders `templates/brief-skill.md.tmpl`, writes `output/<skill-name>/` (with `SKILL.md` and `references/profile.json`) and `output/<skill-name>.zip` in the folder-at-root layout Claude requires.
3. If validation fails, fix the profile (ask the user if the fix needs their input) and run it again.
4. Read the generated `SKILL.md` once to check it reads well and reflects their answers.
5. Give the user the `.zip` file (in Claude.ai, present/share the file so they can download it).

**If code execution is unavailable:** fill in `templates/brief-skill.md.tmpl` by hand using the profile, following the comments in the template, and give the user the resulting `SKILL.md` with instructions to place it in a folder named after the skill and zip that folder.

## After generating — tell the user

Keep this short and concrete:

**Install in Claude (web/desktop):** Settings → Capabilities → make sure code execution / file creation is on → Skills → Upload skill → choose the `.zip`. Then start a new chat and say "give me my news brief".

**Install in Claude Code:** unzip into `~/.claude/skills/` (personal) or `.claude/skills/` in a project.

**Make it daily (optional):** see `references/scheduling.md` and give them the one-line scheduled-task prompt it describes, filled in with their skill name and chosen time.

**Change it later:** "update my news brief" — they upload their current `.zip` (or paste its `profile.json`) and you only ask what changed.

Web search must be enabled for the brief to work. If they chose a connector destination (Gmail, Notion, Google Drive, Slack), remind them to connect it.

## Rules

- Skill names: lowercase letters, numbers and hyphens, max 64 characters, and must not contain "claude" or "anthropic". Default: `my-news-brief`.
- Don't put anything secret (API keys, passwords, email passwords) in the profile.
- Don't invent sources. Only list outlets the user named, or the generic "reputable outlets" rule if they didn't name any.
- Be honest about limits: paywalled sites may only give headlines; market numbers are only reported when found in sources; very niche topics may have quiet days.
