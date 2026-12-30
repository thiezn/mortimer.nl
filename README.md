# mortimer.nl

My personal website, generated with a vibe coded Rust static content generator.

## Building

To generate the website, run `./scripts/build.sh`. The generator writes HTML into `docs/`, then the build copies `static/_headers`, `static/_redirects`, and `static/404.html` into that folder.

## Cloudflare deploy

`scripts/deploy.py` builds the site and publishes `docs/` to **Cloudflare Workers Static Assets**.

The Worker config lives in `wrangler.jsonc`. There is no Worker script; Cloudflare serves the files in `docs/` directly. `docs/_headers` sets security headers, including a Content-Security-Policy for this site’s CSS and the MageCDN social icons. HTML is revalidated on each visit; CSS, Markdown, XML, and text files can be cached for a day.

### Credentials

`scripts/deploy.py` prefers `CLOUDFLARE_API_TOKEN` from the environment, so vault-injected deploys keep working. If that variable is unset, it reads the token from `.cloudflare-api-token` in the repository root. That file is gitignored. Do not commit it.

- `CLOUDFLARE_API_TOKEN` (preferred): API token with permission to edit Workers scripts.
- `.cloudflare-api-token`: local fallback file containing only the token.
- `CLOUDFLARE_ACCOUNT_ID` (recommended): needed when the token can access more than one account.

Node.js is required so the script can run Wrangler (`wrangler` on `PATH`, or `npx wrangler`).

### Deploy

```bash
export CLOUDFLARE_API_TOKEN=...
export CLOUDFLARE_ACCOUNT_ID=...
python3 scripts/deploy.py
```

For a local publish without exporting the token:

```bash
printf '%s\n' 'your-cloudflare-api-token' > .cloudflare-api-token
python3 scripts/deploy.py
```

The script exits with a clear error if neither the environment variable nor the local key file is available.
