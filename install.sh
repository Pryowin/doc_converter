#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
DEST="/Applications/DocConverter.app"

"$ROOT/build_app.sh"

if [[ -d "$DEST" ]]; then
    rm -rf "$DEST"
fi

cp -R "$ROOT/DocConverter.app" "$DEST"
echo "Installed to $DEST"
echo "Open it from Finder → Applications, or press Cmd+Space and type DocConverter."
