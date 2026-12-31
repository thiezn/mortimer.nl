#!/usr/bin/env node
/**
 * Deploy docs/ with the pinned Wrangler.
 * CLOUDFLARE_API_TOKEN wins; otherwise read gitignored .cloudflare-api-token.
 */
import { spawnSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const tokenFile = resolve(root, ".cloudflare-api-token");
const defaultAccountId = "21d66510f24c853e630c4644eb5b69aa";

function fail(message) {
  console.error(`deploy: ${message}`);
  process.exit(1);
}

if (!process.env.CLOUDFLARE_API_TOKEN?.trim()) {
  if (!existsSync(tokenFile)) {
    fail(
      "missing Cloudflare API token. Set CLOUDFLARE_API_TOKEN, or create .cloudflare-api-token in the repository root. Do not commit the token.",
    );
  }
  const fileToken = readFileSync(tokenFile, "utf8").trim();
  if (!fileToken) {
    fail(".cloudflare-api-token is empty. Put the Cloudflare API token in that file, or set CLOUDFLARE_API_TOKEN.");
  }
  process.env.CLOUDFLARE_API_TOKEN = fileToken;
}

if (!process.env.CLOUDFLARE_ACCOUNT_ID?.trim()) {
  process.env.CLOUDFLARE_ACCOUNT_ID = defaultAccountId;
}

const wrangler = resolve(root, "node_modules/.bin/wrangler");
if (!existsSync(wrangler)) {
  fail("wrangler is not installed. Run npm install, then retry.");
}

const result = spawnSync(wrangler, ["deploy", "--config", "wrangler.jsonc"], {
  cwd: root,
  stdio: "inherit",
  env: process.env,
});
process.exit(result.status ?? 1);
