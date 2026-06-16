#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
SOURCE="$ROOT/assets/icon-source.png"
SQUARE="$ROOT/assets/icon-square.png"
ICONSET="$ROOT/DocConverter.iconset"
ICNS="$ROOT/DocConverter.app/Contents/Resources/AppIcon.icns"

if [[ ! -f "$SOURCE" ]]; then
    echo "Missing icon source: $SOURCE" >&2
    exit 1
fi

rm -rf "$ICONSET"
mkdir -p "$ICONSET" "$(dirname "$ICNS")"

# macOS icons must be square; crop center from generated artwork if needed.
sips -z 1024 1024 "$SOURCE" --out "$SQUARE" >/dev/null

sips -z 16 16 "$SQUARE" --out "$ICONSET/icon_16x16.png" >/dev/null
sips -z 32 32 "$SQUARE" --out "$ICONSET/icon_16x16@2x.png" >/dev/null
sips -z 32 32 "$SQUARE" --out "$ICONSET/icon_32x32.png" >/dev/null
sips -z 64 64 "$SQUARE" --out "$ICONSET/icon_32x32@2x.png" >/dev/null
sips -z 128 128 "$SQUARE" --out "$ICONSET/icon_128x128.png" >/dev/null
sips -z 256 256 "$SQUARE" --out "$ICONSET/icon_128x128@2x.png" >/dev/null
sips -z 256 256 "$SQUARE" --out "$ICONSET/icon_256x256.png" >/dev/null
sips -z 512 512 "$SQUARE" --out "$ICONSET/icon_256x256@2x.png" >/dev/null
sips -z 512 512 "$SQUARE" --out "$ICONSET/icon_512x512.png" >/dev/null
sips -z 1024 1024 "$SQUARE" --out "$ICONSET/icon_512x512@2x.png" >/dev/null
cp "$ICONSET/icon_512x512@2x.png" "$ICONSET/icon_1024x1024.png"

iconutil -c icns "$ICONSET" -o "$ICNS"
rm -rf "$ICONSET"

echo "Built icon: $ICNS"
