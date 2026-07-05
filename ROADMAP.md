# Music Assistant MCP Server — Tool Catalog (design)

A proposed, comprehensive tool set for a **Music Assistant MCP server** — covering the gaps the
existing community servers leave open (they do playback/library/search only; **none do admin,
users, providers, or config**). Grounded in the live MA API (`POST /api` command dispatcher,
`POST /auth/login`), MA schema v31 / server v2.9.x.

**Transport:** stdio MCP. **Auth:** MA long-lived token (bearer on `POST /api`) or `/auth/login`.
Legend: ✅ = command confirmed on a live 2.9.5 server · ◻︎ = standard MA API command (verify exact
name at build via `/api-docs/commands`).

---

## A. Players & speakers
| Tool | Does | MA command |
|---|---|---|
| `ma_list_players` | List all players + state (playing, volume, group) | `players/all` ✅ |
| `ma_get_player` | One player's full state/attributes | `players/get` ◻︎ |
| `ma_player_command` | play / pause / stop / next / previous / power on-off | `players/cmd/*` ◻︎ |
| `ma_set_volume` | Absolute / relative volume, mute | `players/cmd/volume_set|volume_up|volume_down|volume_mute` ◻︎ |
| `ma_group_players` | Sync/join speakers into a group | `players/cmd/group` ◻︎ |
| `ma_ungroup_player` | Remove a speaker from its group | `players/cmd/ungroup` ◻︎ |
| `ma_create_sync_group` | Create a persistent universal group player | `config/players/create_group` ◻︎ |
| `ma_transfer_playback` | Move the active queue from one player to another | `player_queues/transfer` ◻︎ |
| `ma_play_announcement` | TTS / URL announcement over players (doorbell, alerts) | `players/cmd/play_announcement` ◻︎ |

## B. Playback & queue
| Tool | Does | MA command |
|---|---|---|
| `ma_play_media` | Play track/album/artist/playlist/radio/URL on a player | `player_queues/play_media` ✅ |
| `ma_now_playing` | Current item + progress for a player/queue | `player_queues/get` ◻︎ |
| `ma_queue_items` | List items in a player's queue | `player_queues/items` ◻︎ |
| `ma_queue_add` | Enqueue (play now / next / add to end) | `player_queues/play_media` (enqueue mode) ◻︎ |
| `ma_queue_move` | Reorder a queue item | `player_queues/queue_command/move` ◻︎ |
| `ma_queue_remove` | Remove a queue item | `player_queues/queue_command/delete` ◻︎ |
| `ma_queue_clear` | Clear the queue | `player_queues/queue_command/clear` ◻︎ |
| `ma_seek` | Seek to position in current track | `player_queues/queue_command/seek` ◻︎ |
| `ma_set_repeat` | Repeat off / one / all | `player_queues/queue_command/repeat` ◻︎ |
| `ma_set_shuffle` | Shuffle on/off | `player_queues/queue_command/shuffle` ◻︎ |
| `ma_set_crossfade` | Toggle crossfade for the queue | `player_queues/queue_command/crossfade` ◻︎ |

## C. Music library & discovery
| Tool | Does | MA command |
|---|---|---|
| `ma_search` | Search across all/selected providers (artist/album/track/playlist/radio) | `music/search` ◻︎ |
| `ma_browse` | Hierarchical browse of a provider's content | `music/browse` ◻︎ |
| `ma_list_artists` / `ma_list_albums` / `ma_list_tracks` / `ma_list_playlists` / `ma_list_radios` | Paged library listings | `music/artists`, `music/albums`, `music/tracks`, `music/playlists`, `music/radios` ◻︎ |
| `ma_get_item` | Full detail for an artist/album/track/playlist | `music/<type>/get_<type>` ◻︎ |
| `ma_get_album_tracks` | Tracks on an album | `music/albums/album_tracks` ◻︎ |
| `ma_get_artist_albums` / `ma_get_artist_tracks` | An artist's albums / top tracks | `music/artists/artist_albums|artist_tracks` ◻︎ |
| `ma_get_playlist_tracks` | Tracks in a playlist | `music/playlists/playlist_tracks` ◻︎ |
| `ma_similar_tracks` | Tracks similar to a given track | `music/tracks/similar` ◻︎ |
| `ma_recently_played` | Recently played history | `music/recently_played_items` ◻︎ |
| `ma_recommendations` | Home/recommended rows | `music/recommendations` ◻︎ |
| `ma_library_stats` | Counts per media type / provider | `music/library/stats` ◻︎ |

## D. Favorites & playlists
| Tool | Does | MA command |
|---|---|---|
| `ma_add_favorite` / `ma_remove_favorite` | Star/unstar any item | `music/favorites/add_item|remove_item` ◻︎ |
| `ma_list_favorites` | List favorited items | `music/favorites/library_items` ◻︎ |
| `ma_create_playlist` | Create a new playlist | `music/playlists/create_playlist` ◻︎ |
| `ma_playlist_add_tracks` / `ma_playlist_remove_tracks` | Edit playlist contents | `music/playlists/add_playlist_tracks|remove_playlist_tracks` ◻︎ |

## E. Music providers / sources
| Tool | Does | MA command |
|---|---|---|
| `ma_list_providers` | Configured providers + status | `config/providers` ◻︎ |
| `ma_list_provider_types` | Installable provider types (Spotify, Tidal, SMB…) | `providers/available` ◻︎ |
| `ma_add_provider` | Add a streaming/file source (config-flow) | `config/providers/setup` ◻︎ |
| `ma_update_provider` / `ma_remove_provider` | Reconfigure / delete a provider | `config/providers/update|remove` ◻︎ |
| `ma_reload_provider` | Restart a provider | `config/providers/reload` ◻︎ |
| `ma_sync_library` | Trigger a library re-sync (all or one provider) | `music/sync` ◻︎ |

## F. Users & access control  ★ the differentiator
| Tool | Does | MA command |
|---|---|---|
| `ma_list_users` | List users + roles + enabled state | `auth/users` ✅ |
| `ma_get_user` | One user's full record (filters, prefs) | `auth/user` ✅ |
| `ma_create_user` | Create user: username, password, role (`admin`/`user`/`guest`), display name | `auth/user/create` ✅ |
| `ma_update_user` | Change role, display name, preferences, avatar | `auth/user/update` ✅ |
| `ma_enable_user` / `ma_disable_user` | Toggle access without deleting settings | `auth/user/enable` · `auth/user/disable` ✅ |
| `ma_delete_user` | Remove a user + their settings | `auth/user/delete` ✅ |
| `ma_set_user_players` | Restrict user to a set of players (`player_filter`) | `auth/user/update` (field `player_filter`) ✅ |
| `ma_set_user_sources` | Restrict user to a set of providers (`provider_filter`) | `auth/user/update` (field `provider_filter`) ✅ |
| `ma_list_tokens` | List a user's long-lived tokens / sessions | `auth/tokens` ✅ |
| `ma_create_token` | Mint a long-lived token (e.g. for the mobile app) | `auth/token/create` ✅ |
| `ma_revoke_token` | Revoke a token / session | `auth/token/revoke` ✅ |

## G. Player configuration
| Tool | Does | MA command |
|---|---|---|
| `ma_get_player_config` / `ma_set_player_config` | Read/write a player's settings | `config/players/get|save` ◻︎ |
| `ma_set_player_dsp` | Per-player EQ / DSP / volume normalization | `config/players/dsp` ◻︎ |
| `ma_rename_player` | Set a player's display name | `config/players/save` (name) ◻︎ |
| `ma_set_default_volume` | Power-on / announcement volume | `config/players/save` ◻︎ |

## H. Server / system
| Tool | Does | MA command |
|---|---|---|
| `ma_server_info` | Version, schema, base_url, onboard state | `/info` ✅ (REST) |
| `ma_get_core_config` / `ma_set_core_config` | Global settings (core controllers) | `config/core/get|save` ◻︎ |
| `ma_remote_access_info` | Remote-access / streaming config | `remote_access/info` ✅ |
| `ma_set_log_level` | Adjust global/provider log level | `config/core` (log_level) ◻︎ |
| `ma_get_logs` | Recent server log lines | `logging/...` ◻︎ |

## I. Metadata
| Tool | Does | MA command |
|---|---|---|
| `ma_refresh_metadata` | Refresh artwork/bio/info for an item | `metadata/refresh` ◻︎ |
| `ma_update_metadata_prefs` | Set preferred metadata providers/order | `config/core` (metadata) ◻︎ |

## J. Composite / "smart" tools (great for natural-language use)
Higher-level wrappers that resolve names → IDs and chain calls, so an AI (or user) can say it plainly:
- `ma_play` — "play *Bad Bunny* in the *kitchen*": fuzzy-resolve media + player, enqueue, start.
- `ma_whats_playing` — one-shot summary of every active player.
- `ma_pause_all` / `ma_resume_all` — house-wide.
- `ma_move_music` — "move what's playing from the office to the patio" (by name).
- `ma_add_family_user` — one call: create a `user`-role account **restricted to given speakers + sources** (wraps `auth/user/create` + `auth/user/update` filters). ← your original goal.
- `ma_provision_mobile` — create a user + mint a token for the MA mobile app in one step.

---

## Build notes
- **Auth:** admin **long-lived token** (MA → profile → Access tokens) as bearer on `POST /api`,
  or `POST /auth/login` `{provider_id:"builtin", credentials:{username,password}}` → `token`.
  Providers available: `builtin`, `homeassistant`.
- **Every call:** `POST {base}/api` body `{"command":"<cmd>","args":{…}}`, `Authorization: Bearer <token>`.
  Responses vary per command; 401 = auth, 403 = insufficient role.
- **Roles:** `admin` (full), `user` (restricted by filters), `guest` (most limited).
- **Restrictions live on the user record:** `player_filter` (list of player_ids), `provider_filter`
  (list of provider instance_ids). Use `ma_list_players` / `ma_list_providers` to get the IDs.
- **Scoping for a public repo:** ship a read-only mode flag and gate destructive/admin tools
  (`delete_user`, `remove_provider`, `set_core_config`) behind an explicit `--admin` opt-in.
- **Naming:** consider `music-assistant-admin-mcp` (users/providers/config focus) to complement,
  not duplicate, the existing playback-focused servers — or a superset `music-assistant-mcp-plus`.
- **Verify exact command strings** against the live `/api-docs/commands` reference during build;
  the ✅ ones above are confirmed, the ◻︎ ones follow MA's documented category pattern.
</content>
