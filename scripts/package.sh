#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

name="SSH Toggle"
version="$(node -p "require('./package.json').version")"
stage="out/$name"

rm -rf out
mkdir -p "$stage/dist" "$stage/py_modules"
cp plugin.json package.json main.py README.md LICENSE "$stage/"
cp py_modules/*.py "$stage/py_modules/"
cp dist/index.js "$stage/dist/"

(cd out && zip -qr "ssh-toggle-$version.zip" "$name" && tar czf "ssh-toggle-$version.tar.gz" "$name")
echo "out/ssh-toggle-$version.zip"
echo "out/ssh-toggle-$version.tar.gz"
