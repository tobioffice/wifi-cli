"""Load the reverse-engineered control/page catalog."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Optional

from .errors import ActionError

CATALOG_PATH = Path(__file__).with_name("catalog.json")


@lru_cache(maxsize=1)
def load_catalog(path: str | None = None) -> dict[str, Any]:
    p = Path(path) if path else CATALOG_PATH
    if not p.exists():
        return {"pages": []}
    data = json.loads(p.read_text())
    # Normalize a few fields
    for page in data.get("pages", []):
        page.setdefault("actions", [])
        page.setdefault("init_requests", [])
        for a in page["actions"]:
            a.setdefault("fields", [])
            a.setdefault("method", "POST")
            a.setdefault("needs_csrfMask", True)
            a.setdefault("destructive", False)
    return data


def pages() -> list[dict[str, Any]]:
    return load_catalog().get("pages", [])


def get_page(page_id: str) -> dict[str, Any]:
    for p in pages():
        if p.get("id") == page_id:
            return p
    # allow control file / title match
    low = page_id.lower()
    for p in pages():
        if low in (p.get("control_file", "").lower(), p.get("title", "").lower()):
            return p
    raise ActionError(f"unknown page: {page_id}. Run 'wifi-cli pages' to list pages.")


def _page_action_keys(page: dict[str, Any], action: dict[str, Any]) -> list[str]:
    pid = page.get("id", "")
    aid = action.get("id", "")
    return [f"{pid}.{aid}", f"{pid}:{aid}"]


def resolve_action(ref: str) -> tuple[dict[str, Any], dict[str, Any]]:
    """Resolve '<page>.<action>' or a unique action id to (page, action)."""
    if "." in ref or ":" in ref:
        sep = "." if "." in ref else ":"
        pid, aid = ref.split(sep, 1)
        for p in pages():
            if p.get("id") == pid:
                for a in p.get("actions", []):
                    if a.get("id") == aid:
                        return p, a
        # maybe action target path or form id was given
        for p in pages():
            for a in p.get("actions", []):
                if a.get("id") == aid or a.get("form_id") == aid or a.get("action") == aid:
                    if p.get("id") == pid or not pid:
                        return p, a
        raise ActionError(f"unknown action: {ref}")
    matches = []
    for p in pages():
        for a in p.get("actions", []):
            if a.get("id") == ref:
                matches.append((p, a))
    if len(matches) == 1:
        return matches[0]
    if not matches:
        # substring search
        for p in pages():
            for a in p.get("actions", []):
                if ref.lower() in a.get("id", "").lower():
                    matches.append((p, a))
        if len(matches) == 1:
            return matches[0]
    if len(matches) > 1:
        opts = ", ".join(f"{p['id']}.{a['id']}" for p, a in matches[:12])
        raise ActionError(f"ambiguous action '{ref}'; matches: {opts}")
    raise ActionError(f"unknown action: {ref}. Run 'wifi-cli actions' to list actions.")


def all_actions() -> list[tuple[dict[str, Any], dict[str, Any]]]:
    out = []
    for p in pages():
        for a in p.get("actions", []):
            out.append((p, a))
    return out
