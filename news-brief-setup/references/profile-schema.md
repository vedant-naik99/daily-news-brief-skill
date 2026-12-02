# profile.json schema

Write the profile as JSON with exactly these keys. Required fields are marked **R**. Omit optional fields or set them to `null`/`[]`/`false` when unused.

```jsonc
{
  "schema_version": 1,
  "skill_name": "my-news-brief",              // lowercase, digits, hyphens; ≤64 chars; no "claude"/"anthropic"

  "reader": {
    "name": "Asha",                            // R
    "role": "Second-year law student",         // R
    "goals": ["stay informed", "interviews"]   // R, ≥1
  },

  "coverage": {
    "regions": ["India", "Global"],            // R, ordered by priority, ≥1
    "local": "Pune",                           // optional
    "window": "previous_day",                  // "previous_day" | "last_24h" | "since_last"
    "watchlist": ["Supreme Court", "Infosys"], // optional
    "exclude": ["celebrity gossip"]            // optional
  },

  "sections": [                                // R, ≥1, in reading order
    {
      "title": "Law & courts",                 // R
      "focus": "Major Supreme Court and High Court judgments, new bills, legal-tech", // R
      "exclude": "routine bail orders",        // optional
      "stories": "3-4"                         // R, a number or range as text
    }
  ],

  "sources": {
    "prefer": ["LiveLaw", "Bar & Bench"],      // optional
    "avoid": [],                               // optional
    "paywall": "include_marked"                // "include_marked" | "skip"
  },

  "style": {
    "read_minutes": 10,                        // R, integer
    "story_format": "summary",                 // "one_liner" | "summary" | "paragraph"
    "why_it_matters": true,
    "lens": "a law student preparing for internships", // who "why it matters" is written for
    "tone": "neutral",                         // "neutral" | "conversational" | "analytical"
    "language": "English",
    "links": true                              // R
  },

  "extras": {
    "top_stories": 3,                          // 0 to disable
    "markets": ["Nifty 50", "Sensex", "USD-INR"], // [] to disable
    "watch_today": false,
    "concept_of_day": "law",                   // field name, or null
    "reading_list": { "count": 5, "from": "law reviews and policy think tanks" }, // or null
    "number_of_day": false,
    "quote_of_day": false,
    "custom": [ { "title": "Moot corner", "description": "One recent case worth mooting, with both sides in a line each" } ],
    "weekly_wrap": { "day": "Sunday", "includes": "5 biggest themes, best 5 reads, next week's calendar" } // or null
  },

  "delivery": {
    "destination": "chat",                     // "chat" | "document" | "file" | "connector"
    "format": null,                            // for file: "pdf" | "docx" | "md"; for connector: "gmail" | "notion" | "google_docs" | "slack"
    "target": null,                            // e.g. email address, Notion page or Slack channel name. Never secrets.
    "notification_summary": true
  },

  "schedule": {
    "timezone": "Asia/Kolkata",                // IANA name; "UTC" if unknown
    "time": "08:30",                           // optional, HH:MM 24h
    "days": "daily"                            // optional, e.g. "daily", "weekdays"
  }
}
```

`scripts/build_skill.py --check profile.json` validates a profile without building.
