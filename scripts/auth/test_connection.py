#!/usr/bin/env python3
"""Verify connectivity to SF Express sandbox OAuth2 by posting real HTTP and printing JSON.

Uses SF_PARTNER_ID / SF_SECRET from the environment when set; otherwise sends placeholder
values so the sandbox still returns a structured JSON error (e.g. apiResultCode A1011).

Usage:
    uv run --env-file .env python scripts/auth/test_connection.py
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from config.settings import get_sf_env, oauth_token_url
from connectors.sf_express_client import request_oauth_access_token


def main() -> None:
    print("=" * 60)
    print("SF Express Open Platform — OAuth2 connection check")
    print("=" * 60)

    env = get_sf_env()
    url = oauth_token_url(env)
    print(f"Environment: {env}")
    print(f"Token URL:   {url}")

    partner_id = os.environ.get("SF_PARTNER_ID") or "placeholder_partner"
    secret = os.environ.get("SF_SECRET") or "placeholder_secret"

    if not os.environ.get("SF_PARTNER_ID") or not os.environ.get("SF_SECRET"):
        print(
            "\nNote: SF_PARTNER_ID and/or SF_SECRET not set — using placeholders; "
            "expect apiResultCode error JSON from sandbox.\n"
        )

    body = request_oauth_access_token(
        partner_id,
        secret,
        grant_type="password",
        env=env,
    )

    print("\nParsed JSON response:")
    print(json.dumps(body, indent=2, ensure_ascii=False))

    if "apiResultCode" not in body:
        print("\nUnexpected response shape (missing apiResultCode).", file=sys.stderr)
        sys.exit(1)

    print("\nOK: Received structured JSON from SF OAuth2 endpoint.")


if __name__ == "__main__":
    main()
