"""Entry point: `python -m ma_mcp_plus` or the `music-assistant-mcp-plus` console script."""
from __future__ import annotations

import sys

from .config import Config
from .server import build


def main() -> None:
    try:
        cfg = Config.from_env()
        cfg.require_auth()
    except Exception as e:  # fail fast with a clear message on stderr (stdout is the MCP channel)
        print(f"[music-assistant-mcp-plus] config error: {e}", file=sys.stderr)
        sys.exit(2)

    mcp, _client = build(cfg)
    mcp.run()  # stdio transport


if __name__ == "__main__":
    main()
