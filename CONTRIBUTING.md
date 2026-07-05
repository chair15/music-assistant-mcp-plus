# Contributing

Thanks for helping improve **music-assistant-mcp-plus**! This project aims to be the most complete
MCP server for Music Assistant — playback *and* the admin surface (users, providers, config) that
other servers don't cover. Contributions of all sizes are welcome.

## Ways to help

- **Confirm or correct commands.** Many tools follow Music Assistant's documented `category/command`
  pattern but haven't been verified on every MA version. If a tool's args are wrong on your server,
  fixing it is the single most valuable contribution (see below).
- **Implement roadmap tools.** [`ROADMAP.md`](ROADMAP.md) lists the full planned surface (~70 tools);
  many are not built yet.
- **Docs, examples, bug reports.**

## Dev setup

```bash
git clone https://github.com/chair15/music-assistant-mcp-plus
cd music-assistant-mcp-plus
python -m venv .venv && source .venv/bin/activate    # or: uv venv
pip install -e ".[dev]"                              # or: uv pip install -e ".[dev]"
```

Run the checks before opening a PR:

```bash
ruff check .
pytest -q
```

The smoke tests don't need a live server (they verify tool gating). For anything that hits the API,
test against your own Music Assistant with a token — never commit tokens.

## Confirming / correcting a command

Every tool maps to a Music Assistant API command dispatched via `POST {MA_URL}/api`
`{"command": "...", "args": {...}}`. To verify one:

1. Open the live command reference on your server: **`{MA_URL}/api-docs/commands`**.
2. Find the command and its args.
3. Use the built-in **`ma_raw`** tool (set `MA_ENABLE_RAW=true`) to try it, or `curl`:
   ```bash
   curl -s -X POST "$MA_URL/api" -H "Authorization: Bearer $MA_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"command":"players/all","args":{}}'
   ```
4. Update the tool in `ma_mcp_plus/server.py`. If it's now verified on a real server, mark it
   **CONFIRMED** in the docstring (and note the MA version in your PR).

## Adding a tool

Tools live in `ma_mcp_plus/server.py`, registered with `@mcp.tool()`. Keep them:
- **Typed** — parameters use plain types (`str`, `int`, `list[str] | None`); FastMCP builds the
  schema from the signature + docstring, so write a clear one-line docstring.
- **Gated correctly** — read tools always; write tools go outside the `if cfg.read_only: return`
  block; destructive tools go under `if cfg.enable_admin:`.
- **Thin** — call `client.api("category/command", {...})` and return the result.

## Pull requests

1. Fork, branch (`fix/user-update-args`, `feat/queue-tools`).
2. Make the change; `ruff check` and `pytest` pass.
3. Describe **what** and **why**, and note your **MA server version** for command changes.

## Reporting issues

Include your **Music Assistant version** (`ma_server_info` / the add-on version), the tool/command
involved, what you expected, and the error. Redact tokens.

## Conduct

Be kind and constructive. Assume good intent. This is a hobby project — reviews may take a little while.

*Not affiliated with the Music Assistant project.*
