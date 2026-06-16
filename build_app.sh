#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
APP="$ROOT/DocConverter.app"
TEMPLATE="$ROOT/app-bundle"
RESOURCES="$APP/Contents/Resources"

rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"

cp "$TEMPLATE/Contents/Info.plist" "$APP/Contents/Info.plist"
cp "$TEMPLATE/Contents/MacOS/DocConverter" "$APP/Contents/MacOS/DocConverter"
cp "$ROOT/docconverter.py" "$RESOURCES/docconverter.py"
chmod +x "$APP/Contents/MacOS/DocConverter"

"$ROOT/build_icon.sh"

echo "Built: $APP"
