#!/bin/sh
# Usage: ./build-playgama.sh path/to/@playgama/bridge/package out.zip
set -eu
here=$(cd "$(dirname "$0")" && pwd); out=$(realpath -m "$2"); tmp=$(mktemp -d)
cp -r "$here/index.html" "$here/style.css" "$here/js" "$here/fonts" "$here/audio" "$tmp/"
cp "$1/dist/playgama-bridge.js" "$tmp/"; cp "$1/LICENSE" "$tmp/playgama-bridge-LICENSE.txt"
cp "$here/playgama-bridge-config.json" "$tmp/"
sed -i "s/portal: 'none'/portal: 'playgama'/" "$tmp/js/config.js"
version=$(sed -n "s/.*version: '\([^']*\)'.*/\1/p" "$tmp/js/config.js")
sed -i "s/__VERSION__/$version/" "$tmp/js/boot.js"
# The Bridge goes first in <head>; boot.js then loads everything else, so the direct tags are removed.
sed -i -e '/<script src="js\//d' -e '/rel="stylesheet"/d' -e '/claude:search/d' -e 's|<body>|<body style="background:#070b1f">|' \
  -e 's|<head>|<head>\n<script src="playgama-bridge.js"></script>\n<script src="js/boot.js"></script>|' "$tmp/index.html"
grep -q "portal: 'playgama'" "$tmp/js/config.js"; grep -q "VERSION = '$version'" "$tmp/js/boot.js"; ! grep -q 'rel="stylesheet"' "$tmp/index.html"
rm -f "$out"; (cd "$tmp" && zip -qr "$out" .); rm -r "$tmp"; ls -l "$out"
