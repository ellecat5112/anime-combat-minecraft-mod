#!/bin/sh
# Before/after preview of one effect: render.sh <namespace:path> [after-id] [out.gif]
# "before" is the file as it was on the default branch, "after" is the working copy.
set -e
ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
cd "$ROOT"
find_vfx() { ns=${1%%:*}; p=${1#*:}; for b in src/client/resources/assets src/main/resources/assets; do f="$b/$ns/animecombat_vfx/$p.json"; [ -f "$f" ] && echo "$f" && return; done; }
BEFORE=$(find_vfx "$1"); AFTER=$(find_vfx "${2:-$1}")
OUT=${3:-build/vfx-preview/$(echo "${2:-$1}" | tr ':/' '__').gif}
TMP=$(mktemp -d)
git show "${BASE:-origin/claude/project-thread-4fsd17}:$BEFORE" > "$TMP/before.json"
CP=vfx/build/libs/vfx-0.1.0.jar:core/build/libs/core-0.1.0.jar:$(find ~/.gradle/caches -name 'gson-2.13.1.jar' | head -1)
"${JAVA:-java}" -Djava.awt.headless=true -cp "$CP" tools/vfx/preview/VfxPreview.java "$TMP/before.json" "$AFTER" "$TMP/frames"
mkdir -p "$(dirname "$OUT")"
python3 tools/vfx/preview/gif.py "$TMP/frames" "$OUT"
rm -rf "$TMP"
echo "$OUT"
