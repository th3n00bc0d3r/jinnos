#!/bin/bash
# Build the jinnos.wiki website (generated pages, Tailwind) and copy it to the web server.
#   scripts/deploy-website.sh            build + deploy to the mounted server
#   scripts/deploy-website.sh --build    build only (website/assets/site.css)
# The server's web root must be mounted (sshfs) at $JINNOS_WEB_ROOT.
set -euo pipefail
cd "$(dirname "$0")/../website"

WEB_ROOT=${JINNOS_WEB_ROOT:-$HOME/mnt/jinnhost/var/www/jinnos.wiki/public}
WEB_OWNER=${JINNOS_WEB_OWNER:-20011:20011}

command -v tailwindcss >/dev/null || { echo "tailwindcss standalone CLI not found (github.com/tailwindlabs/tailwindcss/releases)" >&2; exit 1; }
python3 src/pages.py
tailwindcss -i src/input.css -o assets/site.css --minify
# cache-busting: stylesheet version = hash of the built CSS
v=$(sha256sum assets/site.css | cut -c1-10)
find . -name index.html -not -path './src/*' -exec sed -i -E "s|/assets/site\.css\?v=[^\"]*\"|/assets/site.css?v=$v\"|" {} +
[ "${1:-}" = --build ] && { echo "built (css $v)"; exit 0; }

[ -d "$WEB_ROOT" ] || { echo "web root $WEB_ROOT is not mounted" >&2; exit 1; }
rsync -rt --delete --exclude src/ --exclude logs/ --chmod=D755,F644 \
      ./ "$WEB_ROOT/"
chown -R "$WEB_OWNER" "$WEB_ROOT" 2>/dev/null || true
echo "deployed to $WEB_ROOT (css $v)"
