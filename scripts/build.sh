#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "Installing my vibe coded Static Site Generator..."
cargo install --git https://github.com/thiezn/mdsite
# Do force if I haven't bumped the crate version again :D
# cargo install --git https://github.com/thiezn/mdsite --force

echo "Building the site into docs/..."
rm -rf docs/
mdsite build --input website --output docs/

echo "Copying Cloudflare static files into docs/..."
cp static/_headers docs/_headers
cp static/_redirects docs/_redirects
cp static/404.html docs/404.html
