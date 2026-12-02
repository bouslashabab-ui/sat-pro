#!/bin/bash
# daily pipeline. usage: cd site && bash tools/update.sh  (fetch step is run by the agent: fetch.py/parse_*.py)
set -e
rm -rf /tmp/prevdata && cp -r data /tmp/prevdata
python3 tools/build_data.py
python3 tools/finalize.py /tmp/prevdata >/dev/null   # names + free-flag safety first
python3 tools/gen_downloads.py
python3 tools/gen_pdf.py
python3 tools/gen_sdx.py
python3 tools/gen_bin.py
python3 tools/finalize.py /tmp/prevdata

# redeploy public site to Cloudflare Pages (sat-pro.pages.dev) after data refresh
if [ -f "$HOME/.vault/cloudflare-api-token-ahmed-mini-assistant-06ca3e/password" ]; then
  rm -rf /tmp/satpro-dist && mkdir -p /tmp/satpro-dist
  cp index.html table.html sw.js manifest.webmanifest icon-192.png icon-512.png icon-512-maskable.png /tmp/satpro-dist/
  cp -r data dl functions /tmp/satpro-dist/
  (cd /tmp/satpro-dist && CLOUDFLARE_API_TOKEN=$(cat "$HOME/.vault/cloudflare-api-token-ahmed-mini-assistant-06ca3e/password") CLOUDFLARE_ACCOUNT_ID=552e6b6c693bafda1798c093ee7a6af9 npx -y wrangler@latest pages deploy . --project-name=sat-pro --branch=main --commit-dirty=true) || echo "CF Pages redeploy failed (non-fatal; GitHub Pages still live)"
fi
