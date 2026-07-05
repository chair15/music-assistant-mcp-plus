"""music-assistant-mcp-plus — FastMCP server.

Tools are registered conditionally based on safety gates in Config:
  * read tools           — always
  * write tools          — unless MA_READ_ONLY
  * admin/destructive    — only if MA_ENABLE_ADMIN
  * raw command escape    — only if MA_ENABLE_RAW

Commands marked "CONFIRMED" were verified against a live MA 2.9.5 server. Others follow
MA's documented `category/command` pattern; if an arg name differs on your version, use
`ma_raw` to call the command directly and open an issue/PR with the correction.
"""
from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from .client import MAClient
from .config import Config

ROLES = ("admin", "user", "guest")
PLAYER_COMMANDS = (
    "play", "pause", "play_pause", "stop", "next", "previous",
    "power", "volume_up", "volume_down", "volume_mute",
)


def build(cfg: Config) -> tuple[FastMCP, MAClient]:
    mcp = FastMCP("music-assistant-mcp-plus")
    client = MAClient(cfg)

    # ─────────────────────────── READ (always) ───────────────────────────
    @mcp.tool()
    async def ma_server_info() -> Any:
        """Music Assistant server info: version, schema, base_url, onboarding state. CONFIRMED."""
        return await client.info()

    @mcp.tool()
    async def ma_list_players() -> Any:
        """List all players/speakers with their current state (playing, volume, group). CONFIRMED (players/all)."""
        return await client.api("players/all")

    @mcp.tool()
    async def ma_now_playing(player_id: str) -> Any:
        """What a player's queue is currently playing, incl. track and progress."""
        return await client.api("player_queues/get", {"queue_id": player_id})

    @mcp.tool()
    async def ma_search(query: str, media_types: list[str] | None = None, limit: int = 20) -> Any:
        """Search the library/providers. media_types e.g. ['artist','album','track','playlist','radio']."""
        args: dict[str, Any] = {"search_query": query, "limit": limit}
        if media_types:
            args["media_types"] = media_types
        return await client.api("music/search", args)

    @mcp.tool()
    async def ma_list_users() -> Any:
        """List all Music Assistant users (username, role, enabled). CONFIRMED (auth/users)."""
        return await client.api("auth/users")

    @mcp.tool()
    async def ma_get_user(user_id: str) -> Any:
        """Full record for one user, incl. player_filter / provider_filter. CONFIRMED (auth/user)."""
        return await client.api("auth/user", {"user_id": user_id})

    @mcp.tool()
    async def ma_list_providers() -> Any:
        """List configured music/player providers and their status."""
        return await client.api("config/providers")

    if cfg.read_only:
        return mcp, client

    # ─────────────────────────── WRITE ───────────────────────────
    @mcp.tool()
    async def ma_player_command(player_id: str, command: str) -> Any:
        """Send a transport command to a player.

        command: one of play, pause, play_pause, stop, next, previous, power,
        volume_up, volume_down, volume_mute.
        """
        if command not in PLAYER_COMMANDS:
            raise ValueError(f"command must be one of {PLAYER_COMMANDS}")
        return await client.api(f"players/cmd/{command}", {"player_id": player_id})

    @mcp.tool()
    async def ma_set_volume(player_id: str, level: int) -> Any:
        """Set a player's volume to an absolute level (0-100)."""
        return await client.api("players/cmd/volume_set", {"player_id": player_id, "volume_level": level})

    @mcp.tool()
    async def ma_play_media(player_id: str, media: str, enqueue: str = "replace") -> Any:
        """Play media (uri, or an item's name) on a player. enqueue: replace|next|add|replace_next.
        CONFIRMED command (player_queues/play_media)."""
        return await client.api(
            "player_queues/play_media",
            {"queue_id": player_id, "media": media, "option": enqueue},
        )

    @mcp.tool()
    async def ma_group_players(target_player: str, child_players: list[str]) -> Any:
        """Group/sync one or more players under a target player."""
        return await client.api("players/cmd/group", {"player_id": target_player, "target_players": child_players})

    @mcp.tool()
    async def ma_ungroup_player(player_id: str) -> Any:
        """Remove a player from its sync group."""
        return await client.api("players/cmd/ungroup", {"player_id": player_id})

    @mcp.tool()
    async def ma_sync_library(provider: str | None = None) -> Any:
        """Trigger a library sync (all providers, or one provider instance_id)."""
        return await client.api("music/sync", {"provider": provider} if provider else {})

    # ── users & access (★ the reason for this project) ──
    @mcp.tool()
    async def ma_create_user(username: str, password: str, role: str = "user",
                             display_name: str | None = None) -> Any:
        """Create a user. role one of admin|user|guest. CONFIRMED (auth/user/create)."""
        if role not in ROLES:
            raise ValueError(f"role must be one of {ROLES}")
        args: dict[str, Any] = {"username": username, "password": password, "role": role}
        if display_name:
            args["display_name"] = display_name
        return await client.api("auth/user/create", args)

    @mcp.tool()
    async def ma_update_user(user_id: str, role: str | None = None, display_name: str | None = None,
                             player_filter: list[str] | None = None,
                             provider_filter: list[str] | None = None,
                             enabled: bool | None = None) -> Any:
        """Update a user's role / display name / restrictions / enabled flag. CONFIRMED (auth/user/update)."""
        if role is not None and role not in ROLES:
            raise ValueError(f"role must be one of {ROLES}")
        args: dict[str, Any] = {"user_id": user_id}
        for k, v in (("role", role), ("display_name", display_name), ("player_filter", player_filter),
                     ("provider_filter", provider_filter), ("enabled", enabled)):
            if v is not None:
                args[k] = v
        return await client.api("auth/user/update", args)

    @mcp.tool()
    async def ma_enable_user(user_id: str) -> Any:
        """Enable a user. CONFIRMED (auth/user/enable)."""
        return await client.api("auth/user/enable", {"user_id": user_id})

    @mcp.tool()
    async def ma_disable_user(user_id: str) -> Any:
        """Disable a user (keeps their settings). CONFIRMED (auth/user/disable)."""
        return await client.api("auth/user/disable", {"user_id": user_id})

    @mcp.tool()
    async def ma_set_user_players(user_id: str, player_ids: list[str]) -> Any:
        """Restrict a user to a specific set of players (sets player_filter)."""
        return await client.api("auth/user/update", {"user_id": user_id, "player_filter": player_ids})

    @mcp.tool()
    async def ma_set_user_sources(user_id: str, provider_ids: list[str]) -> Any:
        """Restrict a user to a specific set of music sources (sets provider_filter)."""
        return await client.api("auth/user/update", {"user_id": user_id, "provider_filter": provider_ids})

    @mcp.tool()
    async def ma_list_tokens(user_id: str | None = None) -> Any:
        """List long-lived tokens / sessions (optionally for one user). CONFIRMED (auth/tokens)."""
        return await client.api("auth/tokens", {"user_id": user_id} if user_id else {})

    @mcp.tool()
    async def ma_create_token(user_id: str | None = None, name: str = "mcp-plus") -> Any:
        """Mint a long-lived token (e.g. for the MA mobile app). CONFIRMED (auth/token/create)."""
        args: dict[str, Any] = {"name": name}
        if user_id:
            args["user_id"] = user_id
        return await client.api("auth/token/create", args)

    # ── composite / smart ──
    @mcp.tool()
    async def ma_add_family_user(username: str, password: str,
                                 players: list[str] | None = None,
                                 sources: list[str] | None = None,
                                 display_name: str | None = None,
                                 role: str = "user") -> Any:
        """One-shot: create a (restricted) user and apply player/source filters. Returns the final user."""
        if role not in ROLES:
            raise ValueError(f"role must be one of {ROLES}")
        create_args: dict[str, Any] = {"username": username, "password": password, "role": role}
        if display_name:
            create_args["display_name"] = display_name
        created = await client.api("auth/user/create", create_args)
        user_id = created.get("user_id") if isinstance(created, dict) else None
        if user_id and (players is not None or sources is not None):
            upd: dict[str, Any] = {"user_id": user_id}
            if players is not None:
                upd["player_filter"] = players
            if sources is not None:
                upd["provider_filter"] = sources
            await client.api("auth/user/update", upd)
            return await client.api("auth/user", {"user_id": user_id})
        return created

    @mcp.tool()
    async def ma_whats_playing() -> Any:
        """Summary of every player that is currently playing (name, state, current track)."""
        players = await client.api("players/all")
        out = []
        for p in players or []:
            if isinstance(p, dict) and p.get("state") == "playing":
                cm = p.get("current_media") or p.get("current_item") or {}
                out.append({"player": p.get("display_name") or p.get("name") or p.get("player_id"),
                            "player_id": p.get("player_id"), "media": cm})
        return out

    # ─────────────────── ADMIN / destructive (opt-in) ───────────────────
    if cfg.enable_admin:
        @mcp.tool()
        async def ma_delete_user(user_id: str) -> Any:
            """DELETE a user and all their settings. CONFIRMED (auth/user/delete). Requires MA_ENABLE_ADMIN."""
            return await client.api("auth/user/delete", {"user_id": user_id})

        @mcp.tool()
        async def ma_revoke_token(token_id: str) -> Any:
            """Revoke a long-lived token / session. CONFIRMED (auth/token/revoke). Requires MA_ENABLE_ADMIN."""
            return await client.api("auth/token/revoke", {"token_id": token_id})

        @mcp.tool()
        async def ma_remove_provider(instance_id: str) -> Any:
            """Remove a configured music/player provider. Requires MA_ENABLE_ADMIN."""
            return await client.api("config/providers/remove", {"instance_id": instance_id})

    # ─────────────────── RAW escape hatch (opt-in) ───────────────────
    if cfg.enable_raw:
        @mcp.tool()
        async def ma_raw(command: str, args: dict | None = None) -> Any:
            """Call ANY Music Assistant API command directly. Requires MA_ENABLE_RAW.
            See the live reference at {MA_URL}/api-docs/commands for command names and args."""
            return await client.api(command, args or {})

    return mcp, client
