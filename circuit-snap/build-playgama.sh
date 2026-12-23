#!/bin/sh
# Usage: ./build-playgama.sh path/to/@playgama/bridge/package out.zip
set -eu
here=$(cd "$(dirname "$0")" && pwd); out=$(realpath -m "$2"); tmp=$(mktemp -d)
cp -r "$here/index.html" "$here/style.css" "$here/js" "$here/fonts" "$tmp/"
cp "$1/dist/playgama-bridge.js" "$tmp/"; cp "$1/LICENSE" "$tmp/playgama-bridge-LICENSE.txt"
cp "$here/playgama-bridge-config.json" "$tmp/"
sed -i "s/portal: 'none'/portal: 'playgama'/" "$tmp/js/config.js"
grep -q "portal: 'playgama'" "$tmp/js/config.js"
rm -f "$out"; (cd "$tmp" && zip -qr "$out" .); rm -r "$tmp"; ls -l "$out"
