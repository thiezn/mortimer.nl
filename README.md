# mortimer.nl

My personal website, generated with a vibe coded Rust static content generator.

## Building

```bash
npm install
npm run build
```

`npm run build` runs `./scripts/build.sh`. The generator writes HTML into `docs/`, then the build copies `static/_headers`, `static/_redirects`, and `static/404.html` into that folder. The site generator needs a current stable Rust toolchain.

## Cloudflare deploy

`npm run deploy` builds the site and publishes `docs/` to **Cloudflare Workers Static Assets**.

The Worker config lives in `wrangler.jsonc`. There is no Worker script; Cloudflare serves the files in `docs/` directly. `docs/_headers` sets security headers, including a Content-Security-Policy for this site’s CSS and the MageCDN social icons. HTML is revalidated on each visit; CSS, Markdown, XML, and text files can be cached for a day.

### Local deploy

```bash
npm install
npm run deploy
```

`CLOUDFLARE_API_TOKEN` from the environment is used first. If that variable is unset, the deploy script reads the token from `.cloudflare-api-token` in the repository root. That file is gitignored. Do not commit it.

```bash
printf '%s\n' 'your-cloudflare-api-token' > .cloudflare-api-token
npm run deploy
```

`CLOUDFLARE_ACCOUNT_ID` defaults to the mortimer.nl Cloudflare account. Set the environment variable only if you need to override it.

### GitHub deploys

Pushes to `main` and manual runs of `.github/workflows/deploy.yml` build and deploy the site.

Add the repository secret `CLOUDFLARE_API_TOKEN` once under **Settings → Secrets and variables → Actions**. Use an API token that can edit Workers scripts. `CLOUDFLARE_ACCOUNT_ID` is optional because `wrangler.jsonc` already sets the account.
