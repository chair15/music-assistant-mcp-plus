# Usage guide

## 1. Point it at your Music Assistant *server*

`MA_URL` must be the **Music Assistant server** — the add-on/container, default port **8095** —
**not** the Home Assistant UI (`:8123`). On the same host that's usually
`http://<ha-or-ma-host>:8095`. Verify it's reachable:

```bash
curl -s http://<your-ma-host>:8095/info
# -> {"server_id": "...", "server_version": "2.9.x", ...}
```

## 2. Get a token (recommended over username/password)

Auth is a **bearer token**. To create one:

1. Open Music Assistant → click your user (top area) → **Access tokens**.
2. **Add token**, give it a name (e.g. `mcp`), copy the value.
3. Put it in `MA_TOKEN` (in your MCP client's `env`, **not** in code or git).

Tokens behave like passwords:
- Keep them out of version control. This server **never writes the token to disk** — it only reads
  it from the environment and sends it as `Authorization: Bearer <token>` on each request.
- If a token leaks, **revoke it** on the same *Access tokens* screen and mint a new one.
- Prefer a token over `MA_USERNAME`/`MA_PASSWORD`. (If you must use credentials, the server logs in
  once via `/auth/login` and re-authenticates automatically if the session expires.)
- `ma_create_token` can mint tokens for *other* users too — handy for provisioning the
  **Music Assistant mobile app** for a family member.

## 3. Config profiles

The three env gates let you run the server at exactly the privilege level you want.

### Everyday (default) — read + safe writes
Play music, manage queues, create/restrict users — but **no** destructive actions.
```json
{
  "mcpServers": {
    "music-assistant": {
      "command": "music-assistant-mcp-plus",
      "env": { "MA_URL": "http://homeassistant.local:8095", "MA_TOKEN": "REPLACE_ME" }
    }
  }
}
```

### Read-only — look but don't touch
`MA_READ_ONLY=true` registers **only the read tools** (`ma_list_players`, `ma_list_users`,
`ma_now_playing`, `ma_search`, …). Every write tool is *not even registered*, so the AI physically
cannot change anything. Good for a shared assistant, a dashboard, or letting kids "ask what's on"
without risk.
```json
{
  "env": { "MA_URL": "http://homeassistant.local:8095", "MA_TOKEN": "REPLACE_ME", "MA_READ_ONLY": "true" }
}
```

### Admin — includes destructive tools
`MA_ENABLE_ADMIN=true` adds `ma_delete_user`, `ma_revoke_token`, `ma_remove_provider`.
`MA_ENABLE_RAW=true` adds `ma_raw` (call *any* MA command). Enable these only when you need them.
```json
{
  "env": {
    "MA_URL": "http://homeassistant.local:8095", "MA_TOKEN": "REPLACE_ME",
    "MA_ENABLE_ADMIN": "true", "MA_ENABLE_RAW": "true"
  }
}
```

> **Tip:** you can register the same server twice under different names — e.g. a `music-assistant`
> (default) entry for daily use and a separate `music-assistant-admin` entry you only add when doing
> account maintenance.

## 4. Example interactions

Once connected, you just talk to it — the AI picks the right tool.

| You say | Tool(s) |
|---|---|
| "Who can use Music Assistant?" | `ma_list_users` |
| "What speakers do I have?" | `ma_list_players` |
| "What's playing right now?" | `ma_whats_playing` |
| "Play some Fleetwood Mac in the living room" | `ma_search` → `ma_play_media` |
| "Turn the kitchen speaker down to 30" | `ma_set_volume` |
| "Add a user `kids`, password `letmein`, limited to the playroom Sonos and only the local library" | `ma_add_family_user` |
| "Restrict a user to just the kitchen speaker" | `ma_set_user_players` |
| "Give a user access to Spotify too" | `ma_set_user_sources` |
| "Disable a user's account for now" | `ma_disable_user` |
| "Make a token for the kids' phone" | `ma_create_token` |
| *(admin)* "Delete the test account" | `ma_delete_user` |

### Restricting a user (the common one)
`player_filter` is a list of **player IDs** and `provider_filter` a list of **provider instance IDs**
— get them from `ma_list_players` and `ma_list_providers`. A user with `provider_filter: ["builtin"]`
can only use the local library; add e.g. a Spotify instance ID to grant that source. An empty list
means "no restriction" (all players / all sources).

Users you create here are the same accounts the **Music Assistant mobile apps** (Android/iOS) log
into — so this is how you give family music access *without* a Home Assistant account.
