#!/usr/bin/env bash
# Packages the setup skill as dist/news-brief-setup.zip (folder at zip root).
set -euo pipefail
cd "$(dirname "$0")"
rm -f dist/news-brief-setup.zip
find news-brief-setup -name '__pycache__' -prune -exec rm -rf {} +
zip -rqX dist/news-brief-setup.zip news-brief-setup -x '*.DS_Store'
unzip -l dist/news-brief-setup.zip
