#!/usr/bin/env python3
"""List registered MCP tools (smoke check)."""

import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tools.sf_express_tools  # noqa: F401

from app import mcp


def main():
    tools_list = asyncio.run(mcp.list_tools())
    names = sorted(t.name for t in tools_list)
    print(f"Registered tools ({len(names)}):")
    for n in names:
        print(f"  - {n}")
    assert "sf_request_access_token" in names, "expected OAuth tool registered"


if __name__ == "__main__":
    main()
