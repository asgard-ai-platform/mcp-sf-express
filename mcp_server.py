#!/usr/bin/env python3
import tools.sf_express_tools  # noqa: F401  # register @mcp.tool handlers

from app import mcp


def main():
    mcp.run()


if __name__ == "__main__":
    main()
