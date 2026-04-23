#!/usr/bin/env python3
"""This repository is already specialized as mcp-sf-express.

The upstream Asgard template used `scripts/init.py` to replace `{service}` placeholders.
That step is not required here. Use:

  uv sync
  cp .env.example .env

See README.md and CLAUDE.md for configuration and testing.
"""

from __future__ import annotations


def main() -> None:
    print(__doc__)


if __name__ == "__main__":
    main()
