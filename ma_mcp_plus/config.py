"""Configuration for music-assistant-mcp-plus, read from environment variables."""
from __future__ import annotations

import os
from dataclasses import dataclass


def _bool(name: str, default: bool = False) -> bool:
    v = os.getenv(name)
    if v is None:
        return default
    return v.strip().lower() in ("1", "true", "yes", "on")


def _load_dotenv() -> None:
    """Best-effort load of KEY=VALUE lines from a .env file (no dependency).

    Path comes from MA_ENV_FILE, else ``.env`` in the working directory. Real environment
    variables always take precedence (we only setdefault). Keep secrets like MA_TOKEN here —
    ``.env`` is gitignored, so the token stays on disk and out of source control.
    """
    path = os.getenv("MA_ENV_FILE", ".env")
    try:
        with open(path, encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, val = line.split("=", 1)
                os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))
    except FileNotFoundError:
        pass


@dataclass
class Config:
    url: str
    token: str | None
    username: str | None
    password: str | None
    auth_provider: str
    read_only: bool
    enable_admin: bool
    enable_raw: bool
    timeout: float

    @classmethod
    def from_env(cls) -> "Config":
        _load_dotenv()
        return cls(
            # Base URL of the Music Assistant *server* (not the HA UI). Default add-on port is 8095.
            url=os.getenv("MA_URL", "http://localhost:8095").rstrip("/"),
            # Preferred: a long-lived token (MA -> your profile -> Access tokens).
            token=os.getenv("MA_TOKEN"),
            # Fallback: builtin username/password login (used if MA_TOKEN is unset).
            username=os.getenv("MA_USERNAME"),
            password=os.getenv("MA_PASSWORD"),
            auth_provider=os.getenv("MA_AUTH_PROVIDER", "builtin"),
            # Safety gates:
            read_only=_bool("MA_READ_ONLY", False),      # only expose read tools
            enable_admin=_bool("MA_ENABLE_ADMIN", False), # expose destructive tools (delete user, remove provider)
            enable_raw=_bool("MA_ENABLE_RAW", False),     # expose the raw command escape hatch
            timeout=float(os.getenv("MA_TIMEOUT", "15")),
        )

    def require_auth(self) -> None:
        if not self.token and not (self.username and self.password):
            raise RuntimeError(
                "No auth configured. Set MA_TOKEN, or MA_USERNAME + MA_PASSWORD."
            )
