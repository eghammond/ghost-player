#!/bin/bash
# Packages the extension for upload to addons.mozilla.org.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p dist
rm -f dist/*.zip
version="$(plutil -extract version raw -o - extension/manifest.json)"
(cd extension && zip -qr -X "../dist/ghost-player-$version.zip" . -x '.*' '*/.*')
echo "$PWD/dist/ghost-player-$version.zip"
