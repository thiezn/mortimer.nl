#!/usr/bin/env python3
"""Deploy the static mortimer.nl site to Cloudflare Workers Static Assets.

Cloudflare's current docs recommend Workers Static Assets for new static sites.
Pages still works, but new projects are pointed at Workers. R2 is object storage,
not a website host: it has no HTML routing, custom 404 handling, or first-class
custom-domain site serving on the free tier.

Credentials:
- Prefer CLOUDFLARE_API_TOKEN from the environment (including vault-injected values).
- If that variable is unset, read the token from the gitignored file
  `.cloudflare-api-token` in the repository root.

This script never stores credentials in the repository.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
BUILD_SCRIPT = ROOT / "scripts" / "build.sh"
WRANGLER_CONFIG = ROOT / "wrangler.jsonc"
TOKEN_FILE = ROOT / ".cloudflare-api-token"


def fail(message: str, code: int = 1) -> None:
    print(f"deploy.py: {message}", file=sys.stderr)
    raise SystemExit(code)


def load_api_token() -> str:
    env_token = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
    if env_token:
        return env_token

    if TOKEN_FILE.is_file():
        file_token = TOKEN_FILE.read_text(encoding="utf-8").strip()
        if file_token:
            os.environ["CLOUDFLARE_API_TOKEN"] = file_token
            return file_token
        fail(
            f"{TOKEN_FILE.name} is empty. Put the Cloudflare API token in that file, "
            "or set CLOUDFLARE_API_TOKEN."
        )

    fail(
        "missing Cloudflare API token. Set CLOUDFLARE_API_TOKEN, or create "
        f"{TOKEN_FILE.name} in the repository root. Do not commit the token."
    )
    raise AssertionError("unreachable")


def wrangler_command() -> list[str]:
    if shutil.which("wrangler"):
        return ["wrangler"]
    npx = shutil.which("npx")
    if npx:
        return [npx, "--yes", "wrangler"]
    fail("neither wrangler nor npx is available. Install Node.js, then retry.")
    raise AssertionError("unreachable")


def build_site() -> None:
    if not BUILD_SCRIPT.is_file():
        fail(f"missing build script: {BUILD_SCRIPT}")
    print("deploy.py: building the static site")
    completed = subprocess.run(["bash", str(BUILD_SCRIPT)], cwd=ROOT, check=False)
    if completed.returncode != 0:
        fail(f"site build failed with exit code {completed.returncode}", completed.returncode)


def main() -> None:
    load_api_token()
    # Account ID is optional for some tokens, but Wrangler needs it when the
    # token can access more than one account.
    if not os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip():
        print(
            "deploy.py: CLOUDFLARE_ACCOUNT_ID is not set. "
            "Continuing; Wrangler will fail if the token can see multiple accounts.",
            file=sys.stderr,
        )

    if not WRANGLER_CONFIG.is_file():
        fail(f"missing Wrangler config: {WRANGLER_CONFIG}")

    build_site()

    if not (DOCS / "index.html").is_file():
        fail(f"missing static site entry point: {DOCS / 'index.html'}")
    if not (DOCS / "_headers").is_file():
        fail(f"missing Cloudflare headers file: {DOCS / '_headers'}")
    if not (DOCS / "_redirects").is_file():
        fail(f"missing Cloudflare redirects file: {DOCS / '_redirects'}")
    if not (DOCS / "404.html").is_file():
        fail(f"missing custom 404 page: {DOCS / '404.html'}")

    command = wrangler_command() + ["deploy", "--config", str(WRANGLER_CONFIG)]
    print("deploy.py: deploying docs/ with Workers Static Assets")
    completed = subprocess.run(command, cwd=ROOT, check=False)
    if completed.returncode != 0:
        fail(f"wrangler deploy failed with exit code {completed.returncode}", completed.returncode)


if __name__ == "__main__":
    main()
