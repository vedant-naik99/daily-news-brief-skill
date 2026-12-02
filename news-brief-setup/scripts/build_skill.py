#!/usr/bin/env python3
"""Build a personalised Daily News Brief skill from a profile.json.

Usage:
    python3 build_skill.py profile.json [--out OUTPUT_DIR]
    python3 build_skill.py --check profile.json

Writes OUTPUT_DIR/<skill_name>/SKILL.md, OUTPUT_DIR/<skill_name>/references/profile.json
and OUTPUT_DIR/<skill_name>.zip (skill folder at the zip root, as Claude requires).
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / "templates" / "brief-skill.md.tmpl"

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
WINDOWS = {
    "previous_day": "the previous calendar day (00:00–23:59) in the reader's time zone, plus anything major overnight.",
    "last_24h": "the last 24 hours before the run.",
    "since_last": "everything since the previous brief (assume 24 hours if unknown; on the first day after a weekly wrap or a gap, cover the gap).",
}
FORMATS = {
    "one_liner": "Each story is **one line**: what happened, in plain words.",
    "summary": "Each story gets a bold headline and **2–3 lines** of summary.",
    "paragraph": "Each story gets a bold headline and a **short paragraph** (4–6 lines) with context.",
}
TONES = {
    "neutral": "neutral and crisp",
    "conversational": "conversational and friendly, still factual",
    "analytical": "analytical — connect stories, name causes and second-order effects, stay factual",
}
DESTINATIONS = {"chat", "document", "file", "connector"}
FILE_FORMATS = {"pdf", "docx", "md"}
CONNECTORS = {"gmail", "notion", "google_docs", "slack"}


class ProfileError(ValueError):
    pass


# ---------------------------------------------------------------- validation
def _req(d: dict, key: str, where: str):
    if not isinstance(d, dict) or key not in d or d[key] in (None, "", []):
        raise ProfileError(f"missing required field: {where}{key}")
    return d[key]


def validate(p: dict) -> list[str]:
    """Raise ProfileError on hard errors; return a list of warnings."""
    warnings: list[str] = []
    name = p.get("skill_name") or "my-news-brief"
    p["skill_name"] = name
    if not NAME_RE.match(name) or len(name) > 64:
        raise ProfileError("skill_name must be lowercase letters/digits/hyphens, max 64 chars")
    if "claude" in name or "anthropic" in name:
        raise ProfileError('skill_name must not contain "claude" or "anthropic"')

    reader = _req(p, "reader", "")
    _req(reader, "name", "reader.")
    _req(reader, "role", "reader.")
    goals = _req(reader, "goals", "reader.")
    if not isinstance(goals, list):
        raise ProfileError("reader.goals must be a list")

    cov = _req(p, "coverage", "")
    regions = _req(cov, "regions", "coverage.")
    if not isinstance(regions, list):
        raise ProfileError("coverage.regions must be a list")
    win = cov.get("window") or "previous_day"
    if win not in WINDOWS:
        raise ProfileError(f"coverage.window must be one of {sorted(WINDOWS)}")
    cov["window"] = win

    sections = _req(p, "sections", "")
    if not isinstance(sections, list):
        raise ProfileError("sections must be a list")
    for i, s in enumerate(sections):
        for k in ("title", "focus", "stories"):
            _req(s, k, f"sections[{i}].")

    style = _req(p, "style", "")
    rm = _req(style, "read_minutes", "style.")
    if not isinstance(rm, int) or not 1 <= rm <= 60:
        raise ProfileError("style.read_minutes must be an integer 1–60")
    if "links" not in style:
        raise ProfileError("missing required field: style.links")
    if style.get("story_format", "summary") not in FORMATS:
        raise ProfileError(f"style.story_format must be one of {sorted(FORMATS)}")
    if style.get("tone", "neutral") not in TONES:
        raise ProfileError(f"style.tone must be one of {sorted(TONES)}")

    d = p.get("delivery") or {}
    dest = d.get("destination") or "chat"
    if dest not in DESTINATIONS:
        raise ProfileError(f"delivery.destination must be one of {sorted(DESTINATIONS)}")
    if dest == "file" and (d.get("format") or "md") not in FILE_FORMATS:
        raise ProfileError(f"delivery.format for files must be one of {sorted(FILE_FORMATS)}")
    if dest == "connector" and d.get("format") not in CONNECTORS:
        raise ProfileError(f"delivery.format for connectors must be one of {sorted(CONNECTORS)}")

    for key in _keys(p):
        if any(bad in key.lower() for bad in ("password", "api_key", "apikey", "secret", "token")):
            raise ProfileError(f"profile appears to contain a secret field ({key}); remove it")

    # soft check: story count vs read time
    total = sum(_upper(s["stories"]) for s in sections)
    per_min = {"one_liner": 3, "summary": 2, "paragraph": 1}[style.get("story_format", "summary")]
    if total > rm * per_min * 1.5:
        warnings.append(
            f"~{total} stories may be too many for a {rm}-minute read "
            f"(about {rm * per_min} fit); the brief will trim to fit."
        )
    return warnings


def _keys(obj):
    if isinstance(obj, dict):
        for k, val in obj.items():
            yield str(k)
            yield from _keys(val)
    elif isinstance(obj, list):
        for item in obj:
            yield from _keys(item)


def _upper(stories) -> int:
    nums = [int(n) for n in re.findall(r"\d+", str(stories))]
    return max(nums) if nums else 3


# ---------------------------------------------------------------- rendering
def _join(items) -> str:
    items = [str(i) for i in items if str(i).strip()]
    if len(items) <= 1:
        return "".join(items)
    if len(items) == 2:
        return items[0] + " and " + items[1]
    return ", ".join(items[:-1]) + ", and " + items[-1]


def _clean(text) -> str:
    """Keep user text on one line and free of template markers."""
    return re.sub(r"\s+", " ", str(text)).replace("{{", "{ {").replace("}}", "} }").strip()


def render(p: dict) -> str:
    r, cov, style = p["reader"], p["coverage"], p["style"]
    src = p.get("sources") or {}
    ex = p.get("extras") or {}
    d = p.get("delivery") or {}
    sch = p.get("schedule") or {}
    name = _clean(r["name"])

    section_titles = [_clean(s["title"]) for s in p["sections"]]
    description = (
        f"Produces {name}'s personalised daily news brief ({_join(section_titles)}). "
        "Use when the user asks for their news brief, daily brief, morning brief, today's news, "
        "or what's happening today."
    )[:1000].replace('"', "'")

    v: dict[str, str] = {
        "skill_name": p["skill_name"],
        "description": f'"{description}"',
        "reader_name": name,
        "reader_role": _clean(r["role"]),
        "goals": _join(_clean(g) for g in r["goals"]),
        "timezone": _clean(sch.get("timezone") or "UTC"),
        "window_text": WINDOWS[cov["window"]],
        "regions": " → ".join(_clean(x) for x in cov["regions"]),
        "local": f"; local focus: **{_clean(cov['local'])}**" if cov.get("local") else "",
        "brief_title": "Daily News Brief" if not name else f"{name}'s Daily News Brief",
        "language": _clean(style.get("language") or "English"),
        "tone": TONES[style.get("tone", "neutral")],
        "read_minutes": str(style["read_minutes"]),
        "story_format_text": FORMATS[style.get("story_format", "summary")]
        + " If the planned story counts don't fit the target length, trim the lowest-priority stories in the last sections first.",
    }

    v["watchlist"] = (
        "- Always check for news on this watchlist and include anything significant: "
        + _join(_clean(w) for w in cov["watchlist"]) + ".\n"
        if cov.get("watchlist") else ""
    )

    s_lines = []
    if src.get("prefer"):
        s_lines.append("- Prefer these sources when they cover a story: " + _join(_clean(x) for x in src["prefer"]) + ". Otherwise use reputable, established outlets and primary sources (official releases, filings, regulators).")
    else:
        s_lines.append("- Use reputable, established outlets and primary sources (official releases, filings, regulators).")
    if src.get("avoid"):
        s_lines.append("- Never use: " + _join(_clean(x) for x in src["avoid"]) + ".")
    if src.get("paywall") == "skip":
        s_lines.append("- Skip paywalled articles; find an open source for the same story.")
    else:
        s_lines.append('- Paywalled articles are fine; mark the link "(paywall)".')
    v["sources"] = "\n".join(s_lines)

    excl = [_clean(x) for x in cov.get("exclude") or []]
    v["exclude"] = f"- Never include: {_join(excl)}.\n" if excl else ""

    if style.get("why_it_matters", True):
        lens = _clean(style.get("lens") or f"{name}, {r['role']}")
        v["why_text"] = f'After each story add one line, *Why it matters:* — written for {lens}.'
    else:
        v["why_text"] = ""
    v["links_text"] = "Link the source article for every story so the reader can open the full piece." if style.get("links") else "Links are optional; include one only when it adds real value."
    v["check_links"] = "- Every story has a working link to its source.\n" if style.get("links") else ""

    # structure
    parts, n = [], 1
    top = ex.get("top_stories", 3) or 0
    if top and sum(_upper(s["stories"]) for s in p["sections"]) <= top * 2:
        top = 0  # brief too short for a separate "Top N" list
    if top:
        parts.append(f"{n}. **Top {top}** — the {top} most important stories from any section, one line each.")
        n += 1
    if ex.get("watch_today"):
        parts.append(f"{n}. **What to watch today** — scheduled events, results, data releases and launches relevant to the reader's sections, with times in {v['timezone']} where known.")
        n += 1
    if ex.get("markets"):
        parts.append(
            f"{n}. **Markets snapshot** — latest close and % change for: {_join(_clean(m) for m in ex['markets'])}, "
            "as a small table, plus one line on what moved them. Only numbers found in today's sources; \"n/a\" otherwise."
        )
        n += 1
    for s in p["sections"]:
        line = f"{n}. **{_clean(s['title'])}** (about {_clean(s['stories'])} stories) — {_clean(s['focus'])}."
        if s.get("exclude"):
            line += f" Leave out: {_clean(s['exclude'])}."
        parts.append(line)
        n += 1
    for c in ex.get("custom") or []:
        parts.append(f"{n}. **{_clean(c.get('title', 'Extra'))}** — {_clean(c.get('description', '')).rstrip('.')}.")
        n += 1
    if ex.get("concept_of_day"):
        parts.append(f"{n}. **Concept of the day ({_clean(ex['concept_of_day'])})** — one term or idea explained in 3–4 lines, tied to a story in today's brief where possible.")
        n += 1
    if ex.get("number_of_day"):
        parts.append(f"{n}. **Number of the day** — one striking figure from today's stories, with one line of context and its source.")
        n += 1
    if ex.get("quote_of_day"):
        parts.append(f"{n}. **Quote of the day** — one short, notable quote from today's news (under 15 words), with who said it and a link.")
        n += 1
    rl = ex.get("reading_list")
    if rl:
        parts.append(
            f"{n}. **Reading list** — {int(rl.get('count', 5))} longer reads published recently"
            + (f", from {_clean(rl['from'])}" if rl.get("from") else "")
            + ". Title, publisher and link only."
        )
        n += 1
    v["structure"] = "\n".join(parts)

    ww = ex.get("weekly_wrap")
    if ww and ww.get("day"):
        day = _clean(ww["day"])
        v["weekly_wrap_check"] = f"- If today is **{day}**, produce the **Weekly Wrap** (below) instead of the daily brief, covering the past 7 days."
        v["weekly_wrap_block"] = (
            f"### Weekly Wrap ({day}s)\n\n"
            f"Title: **\"Weekly Wrap — <DD Mon> to <DD Mon YYYY>\"**. Shorter than a daily brief. Include: "
            f"{_clean(ww.get('includes') or 'the 5 biggest themes of the week, best reads, and next week’s calendar')}. "
            "Apply the same research, linking and checking rules.\n"
        )
    else:
        v["weekly_wrap_check"] = ""
        v["weekly_wrap_block"] = ""

    dest = d.get("destination") or "chat"
    target = _clean(d.get("target")) if d.get("target") else None
    if dest == "chat":
        v["delivery_text"] = "Write the brief directly in the chat reply, using headings and short lists."
    elif dest == "document":
        v["delivery_text"] = ("Create the brief as a new document the reader can keep: use Claude's document/artifact feature if available "
                              "(e.g. a Claude Doc), otherwise a Markdown file. Name it with the brief's title and date.")
    elif dest == "file":
        fmt = (d.get("format") or "md").lower()
        label = {"pdf": "PDF", "docx": "Word (.docx)", "md": "Markdown (.md)"}[fmt]
        v["delivery_text"] = f"Produce the brief as a **{label} file** named `news-brief-YYYY-MM-DD.{fmt}` and give it to the reader. Keep links clickable."
    else:
        app = d.get("format")
        how = {
            "gmail": "Gmail: create an email" + (f" to {target}" if target else " to the reader") + " with the brief as the body and the brief's title as the subject. Create it as a **draft** unless the reader has said to send it.",
            "notion": "Notion: create a new page" + (f" under \"{target}\"" if target else "") + " with the brief's title, and write the brief into it.",
            "google_docs": "Google Docs: create a new Google Doc" + (f" in \"{target}\"" if target else "") + " with the brief's title and contents.",
            "slack": "Slack: post the brief" + (f" to {target}" if target else " as a message to the reader") + "; keep it skimmable and put long sections in a thread.",
        }[app]
        v["delivery_text"] = how + " If that connector isn't available or fails, write the brief in the chat instead and say why."

    v["notification_text"] = (
        "\nEnd your run with a short final message: the brief's title, where it was delivered (link if there is one), "
        "and the top 3 headlines in one line each — so a phone notification is useful on its own.\n"
        if d.get("notification_summary", True) else ""
    )

    out = TEMPLATE.read_text(encoding="utf-8")
    for k, val in v.items():
        out = out.replace("{{" + k + "}}", val)
    leftover = re.findall(r"\{\{\w+\}\}", out)
    if leftover:
        raise RuntimeError(f"template placeholders not filled: {leftover}")
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out


# ---------------------------------------------------------------- build
def build(profile_path: Path, out_dir: Path) -> Path:
    p = json.loads(profile_path.read_text(encoding="utf-8"))
    warnings = validate(p)
    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)
    md = render(p)

    name = p["skill_name"]
    skill_dir = out_dir / name
    (skill_dir / "references").mkdir(parents=True, exist_ok=True)
    (skill_dir / "SKILL.md").write_text(md, encoding="utf-8")
    (skill_dir / "references" / "profile.json").write_text(
        json.dumps(p, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    zpath = out_dir / f"{name}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(skill_dir.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(out_dir).as_posix())
    return zpath


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("profile", type=Path)
    ap.add_argument("--out", type=Path, default=Path("output"))
    ap.add_argument("--check", action="store_true", help="validate only")
    a = ap.parse_args(argv)
    try:
        if a.check:
            p = json.loads(a.profile.read_text(encoding="utf-8"))
            for w in validate(p):
                print(f"warning: {w}")
            print("profile OK")
            return 0
        z = build(a.profile, a.out)
    except (ProfileError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print(f"built {z}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
