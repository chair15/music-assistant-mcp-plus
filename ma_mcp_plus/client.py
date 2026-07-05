"""Thin async client for the Music Assistant HTTP API.

All commands are dispatched through a single endpoint:  POST {url}/api
    body: {"command": "<category/command>", "args": {...}}
    header: Authorization: Bearer <token>

Auth is either a long-lived token (MA_TOKEN) or a builtin username/password login
(POST {url}/auth/login -> {success, token, user}). The read-only /info endpoint is
served directly at GET {url}/info.
"""
from __future__ import annotations

from typing import Any

import httpx

from .config import Config


class MAError(RuntimeError):
    """Raised when the Music Assistant API returns an error."""


class MAClient:
    def __init__(self, cfg: Config) -> None:
        self.cfg = cfg
        self._token: str | None = cfg.token
        self._http = httpx.AsyncClient(timeout=cfg.timeout)

    async def aclose(self) -> None:
        await self._http.aclose()

    # ── auth ────────────────────────────────────────────────────────────────
    async def _login(self) -> None:
        if not (self.cfg.username and self.cfg.password):
            raise MAError("Not authenticated and no MA_USERNAME/MA_PASSWORD to log in with.")
        r = await self._http.post(
            f"{self.cfg.url}/auth/login",
            json={
                "provider_id": self.cfg.auth_provider,
                "credentials": {"username": self.cfg.username, "password": self.cfg.password},
            },
        )
        if r.status_code >= 400:
            raise MAError(f"Login failed: HTTP {r.status_code}: {r.text[:200]}")
        data = r.json()
        if not data.get("success") or not data.get("token"):
            raise MAError("Login rejected (bad credentials?).")
        self._token = data["token"]

    # ── commands ────────────────────────────────────────────────────────────
    async def api(self, command: str, args: dict[str, Any] | None = None) -> Any:
        """Execute an MA command and return its (JSON) result."""
        if not self._token:
            await self._login()
        body = {"command": command, "args": args or {}}

        async def _post() -> httpx.Response:
            return await self._http.post(
                f"{self.cfg.url}/api",
                json=body,
                headers={"Authorization": f"Bearer {self._token}"},
            )

        r = await _post()
        # token expired/invalid — try one re-login if we have credentials
        if r.status_code == 401 and self.cfg.username and self.cfg.password:
            await self._login()
            r = await _post()
        if r.status_code == 403:
            raise MAError(f"{command}: forbidden (403) — the authenticated user lacks permission.")
        if r.status_code >= 400:
            raise MAError(f"{command}: HTTP {r.status_code}: {r.text[:300]}")
        if not r.content:
            return None
        try:
            return r.json()
        except ValueError:
            return r.text

    async def info(self) -> Any:
        """Server info (unauthenticated)."""
        r = await self._http.get(f"{self.cfg.url}/info")
        r.raise_for_status()
        return r.json()
