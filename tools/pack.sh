#!/usr/bin/env bash
# Build dist/visual-plan.zip for uploading as a skill (claude.ai: Customize > Skills > Upload).
# The zip's top level is the folder visual-plan/ (SKILL.md inside it), as the upload format requires.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
"$here/tools/leak-check.sh" --skills-only
mkdir -p "$here/dist"
rm -f "$here/dist/visual-plan.zip"
# only files git tracks (and that are committed unchanged), never stray local files
if ! git -C "$here" diff --quiet HEAD -- skills 2>/dev/null; then echo "skills/ has uncommitted changes; commit first so the zip matches the commit"; exit 1; fi
( cd "$here/skills" && git -C "$here" ls-files -- skills | sed 's#^skills/##' | zip -q "$here/dist/visual-plan.zip" -@ )
echo "wrote $here/dist/visual-plan.zip"
unzip -l "$here/dist/visual-plan.zip"
