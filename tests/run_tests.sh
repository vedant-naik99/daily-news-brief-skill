#!/usr/bin/env bash
# Builds every tests/*-profile.json and checks the zip layout and frontmatter.
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
for prof in tests/*-profile.json; do
  python3 news-brief-setup/scripts/build_skill.py "$prof" --out "$tmp" >/dev/null
done
python3 - "$tmp" <<'PY'
import sys, zipfile, pathlib, re
out = pathlib.Path(sys.argv[1]); n = 0
for z in out.glob("*.zip"):
    name = z.stem
    names = zipfile.ZipFile(z).namelist()
    assert f"{name}/SKILL.md" in names, (z, names)
    assert all(x.startswith(name + "/") for x in names), names
    md = (out / name / "SKILL.md").read_text()
    fm = md.split("---")[1]
    assert re.search(rf"^name: {name}$", fm, re.M), fm
    assert "description:" in fm and "{{" not in md
    n += 1
print(f"ok: {n} skills built and checked")
PY
for bad in '{"skill_name":"claude-x"}' '{"reader":{"name":"a","role":"b","goals":["c"]},"coverage":{"regions":["x"]},"sections":[],"style":{"read_minutes":3,"links":true}}'; do
  echo "$bad" > "$tmp/bad.json"
  if python3 news-brief-setup/scripts/build_skill.py --check "$tmp/bad.json" 2>/dev/null; then echo "FAIL: bad profile accepted"; exit 1; fi
done
echo "ok: invalid profiles rejected"
