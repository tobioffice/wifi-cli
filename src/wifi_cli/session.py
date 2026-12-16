"""Session and state persistence for wifi-cli."""
from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from .errors import ActionError

DEFAULT_HOST = "192.168.1.1"


def state_dir() -> Path:
    env = os.environ.get("WIFI_CLI_STATE_DIR")
    if env:
        return Path(env).expanduser()
    xdg = os.environ.get("XDG_STATE_HOME")
    if xdg:
        return Path(xdg).expanduser() / "wifi-cli"
    return Path.home() / ".local" / "state" / "wifi-cli"


def backup_dir() -> Path:
    env = os.environ.get("WIFI_CLI_BACKUP_DIR")
    if env:
        return Path(env).expanduser()
    return state_dir() / "backups"


def session_path() -> Path:
    return state_dir() / "session.json"


def default_host() -> str:
    return os.environ.get("WIFI_CLI_HOST", DEFAULT_HOST)


def normalize_cookie(raw: str) -> str:
    """Extract the sessionid cookie value from assorted inputs.

    Accepts:
      - a raw value: 'abc123...'
      - 'sessionid=abc123...'
      - 'sessionid=abc123...; Path=/; HttpOnly'
      - 'Cookie: sessionid=abc123...; ...'
      - a whole Set-Cookie line
    """
    if raw is None:
        raise ActionError("empty cookie")
    s = raw.strip()
    if not s:
        raise ActionError("empty cookie")
    # Drop a leading 'Cookie:' / 'Set-Cookie:' header name
    low = s.lower()
    for prefix in ("set-cookie:", "cookie:"):
        if low.startswith(prefix):
            s = s[len(prefix):].strip()
            break
    for part in s.split(";"):
        part = part.strip()
        if not part:
            continue
        if part.lower().startswith("sessionid="):
            val = part.split("=", 1)[1].strip().strip('"')
            if val:
                _validate_cookie_value(val)
                return val
    # A bare value (no '=') is accepted as the sessionid value.
    if "=" not in s and ";" not in s and " " not in s:
        _validate_cookie_value(s)
        return s
    raise ActionError("could not find sessionid=... in cookie input")


def _validate_cookie_value(val: str) -> None:
    if not val or any(c in val for c in "\r\n\t ;"):
        raise ActionError("invalid sessionid value")


@dataclass
class Session:
    host: str = field(default_factory=default_host)
    cookie: Optional[str] = None
    saved_at: float = 0.0
    source: str = ""
    username: Optional[str] = None

    @property
    def authenticated(self) -> bool:
        return bool(self.cookie)

    def to_dict(self) -> dict:
        return {
            "host": self.host,
            "cookie": self.cookie,
            "saved_at": self.saved_at,
            "source": self.source,
            "username": self.username,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Session":
        cookie = d.get("cookie") or d.get("sessionid")
        if cookie:
            try:
                cookie = normalize_cookie(cookie)
            except ActionError:
                cookie = None
        return cls(
            host=d.get("host") or default_host(),
            cookie=cookie,
            saved_at=float(d.get("saved_at") or 0),
            source=d.get("source") or "",
            username=d.get("username"),
        )

    @classmethod
    def load(cls, path: Optional[Path] = None) -> "Session":
        p = path or session_path()
        if not p.exists():
            return cls()
        try:
            data = json.loads(p.read_text())
        except Exception as e:
            raise ActionError(f"cannot read session file {p}: {e}")
        return cls.from_dict(data)

    def save(self, path: Optional[Path] = None) -> Path:
        p = path or session_path()
        p.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.chmod(p.parent, 0o700)
        except OSError:
            pass
        tmp = p.with_suffix(".tmp")
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            json.dump(self.to_dict(), f, indent=2)
            f.write("\n")
        os.replace(tmp, p)
        try:
            os.chmod(p, 0o600)
        except OSError:
            pass
        return p

    @staticmethod
    def clear(path: Optional[Path] = None) -> None:
        p = path or session_path()
        try:
            p.unlink()
        except FileNotFoundError:
            pass

    def touch(self) -> None:
        self.saved_at = time.time()
