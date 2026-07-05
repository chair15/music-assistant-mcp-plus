"""Smoke tests that don't require a live Music Assistant server."""
from ma_mcp_plus.config import Config
from ma_mcp_plus.server import build


def _cfg(**over):
    base = dict(
        url="http://localhost:8095", token="dummy", username=None, password=None,
        auth_provider="builtin", read_only=False, enable_admin=False, enable_raw=False, timeout=5.0,
    )
    base.update(over)
    return Config(**base)


def _tool_names(cfg) -> set[str]:
    mcp, _client = build(cfg)
    # FastMCP keeps a tool registry; support a couple of access shapes across versions.
    mgr = getattr(mcp, "_tool_manager", None)
    tools = getattr(mgr, "_tools", {}) if mgr else {}
    return set(tools.keys())


def test_default_registers_read_and_write():
    names = _tool_names(_cfg())
    assert {"ma_list_players", "ma_create_user", "ma_add_family_user"} <= names
    assert "ma_delete_user" not in names   # admin gated off by default
    assert "ma_raw" not in names           # raw gated off by default


def test_read_only_hides_writes():
    names = _tool_names(_cfg(read_only=True))
    assert "ma_list_users" in names
    assert "ma_create_user" not in names
    assert "ma_delete_user" not in names


def test_admin_and_raw_optin():
    names = _tool_names(_cfg(enable_admin=True, enable_raw=True))
    assert {"ma_delete_user", "ma_remove_provider", "ma_raw"} <= names
