#!/bin/sh
# Render tools/og.html to og-image.png (1200x630) with headless Chrome.
# Needs the local server running (python3 serve.py) so the page and its
# Google Fonts load. Run from the project folder: sh tools/make_og.sh
set -e
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PROFILE="$(mktemp -d)"
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --no-first-run \
  --user-data-dir="$PROFILE" --window-size=1200,630 --virtual-time-budget=4000 \
  --screenshot="$PWD/og-image.png" "http://localhost:${PORT:-8260}/tools/og.html" 2>/dev/null
rm -rf "$PROFILE"
echo "wrote og-image.png"
