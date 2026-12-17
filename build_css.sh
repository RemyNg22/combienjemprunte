#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")"

./tools/tailwindcss \
    -i ./static/css/input.css \
    -o ./static/css/tailwind.min.css \
    --minify

VERSION=$(sha256sum static/css/tailwind.min.css | cut -c1-12)

sed -i -E "s|tailwind.min.css\?v=[a-f0-9]+|tailwind.min.css?v=${VERSION}|g" templates/base.html

echo "CSS compiled successfully."
echo "Version: ${VERSION}"
