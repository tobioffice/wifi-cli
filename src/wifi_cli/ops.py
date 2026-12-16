"""High-level operations built on RouterClient and the page catalog."""
from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from .client import RouterClient, normalize_endpoint
from .errors import ActionError, AuthRequired, RouterError
from .parse import parse_asp, parse_json_or_asp, parse_nested
from .session import Session, backup_dir


def make_client(args: Any) -> RouterClient:
    session = Session.load()
    host = getattr(args, "host", None) or session.host or "192.168.1.1"
    timeout = getattr(args, "timeout", None) or 15.0
    return RouterClient(host=host, session=session, timeout=timeout)


def timestamp() -> str:
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def save_backup(client: RouterClient, out: Optional[str] = None, label: str = "config") -> Path:
    """Export the router config (plaintext XML) and save it safely."""
    data = client.export_config_raw()
    if out:
        p = Path(out).expanduser()
    else:
        d = backup_dir()
        d.mkdir(parents=True, exist_ok=True)
        try:
            os.chmod(d, 0o700)
        except OSError:
            pass
        p = d / f"{label}-{timestamp()}.xml"
    p.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(data)
    try:
        os.chmod(p, 0o600)
    except OSError:
        pass
    return p


def fetch_endpoint(client: RouterClient, req: dict[str, Any]) -> Any:
    """Execute one init_request from the catalog and parse the response."""
    path = req.get("path") or ""
    if not path or any(ch in path for ch in ('"', "'", " ", "+", "(")) and not path.startswith("http"):
        # dynamic JS expression; let caller decide
        pass
    method = (req.get("method") or "GET").upper()
    query = req.get("query")
    if query and isinstance(query, str) and "?" not in path:
        if not any(ch in query for ch in ('"', "'", "+")):
            path = path + "?" + query.lstrip("?")
    if method == "POST":
        form = req.get("form") or {}
        if not isinstance(form, dict):
            form = {}
        resp = client.post_form(path, {k: v for k, v in form.items()},
                                csrf=req.get("needs_csrfMask", True))
    else:
        resp = client.get(path)
    text = resp.text
    fmt = (req.get("returns") or "").lower()
    if "json" in fmt:
        try:
            return json.loads(text)
        except Exception:
            pass
    if "keyvalue" in fmt or "amp" in fmt or not fmt:
        parsed = parse_asp(text)
        if parsed and not (len(parsed) == 1 and next(iter(parsed.values())) == ""):
            return parsed if len(parsed) > 1 or isinstance(next(iter(parsed.values())), (dict, list)) else next(iter(parsed.values()))
        return text.strip()
    return text.strip() if fmt in ("text", "html") else text


def dynamic_init_request(req: dict[str, Any]) -> bool:
    path = str(req.get("path") or "")
    query = req.get("query")
    if any(ch in path for ch in ("+", "'", '"', "(", ")", " ")):
        return True
    if isinstance(query, str) and any(ch in query for ch in ("+", "'", '"', "(", ")")):
        return True
    if "{" in path or "}" in path or "$" in path:
        return True
    return False


def build_action_fields(action: dict[str, Any], sets: dict[str, str],
                        files: Optional[dict[str, str]] = None,
                        base_values: Optional[dict[str, str]] = None) -> tuple[dict[str, str], dict[str, str]]:
    fields_spec = action.get("fields") or []
    known = {f.get("name") for f in fields_spec if f.get("name")}
    values: dict[str, str] = {}
    types: dict[str, str] = {}
    for f in fields_spec:
        name = f.get("name")
        if not name:
            continue
        types[name] = (f.get("type") or "text").lower()
        if "default" in f and f["default"] is not None and f.get("type") != "file":
            values[name] = str(f["default"])
    for k, v in (base_values or {}).items():
        if (not known or k in known) and types.get(k) != "file":
            values[k] = str(v)
    # Accept --set keys for hidden computed fields that the spec may list only as a note;
    # reject unknown keys unless they look like valid form field names? Be strict with hint.
    allow_extra = bool(action.get("allow_extra_fields"))
    for k, v in (sets or {}).items():
        if known and k not in known and not allow_extra:
            raise ActionError(
                f"unknown field '{k}' for action. Known fields: {', '.join(sorted(known)) or '(none)'}"
            )
        values[k] = v
    file_map: dict[str, str] = {}
    file_fields = {f.get("name") for f in fields_spec if (f.get("type") or "").lower() == "file" and f.get("name")}
    for k, v in (files or {}).items():
        if file_fields and k not in file_fields and known and k not in known:
            raise ActionError(f"unknown file field '{k}'. File fields: {', '.join(sorted(file_fields))}")
        file_map[k] = v
        values.pop(k, None)
    # Required check
    missing = []
    for f in fields_spec:
        name = f.get("name")
        if not name:
            continue
        if f.get("required") is True:
            if (f.get("type") or "").lower() == "file":
                if name not in file_map:
                    missing.append(name)
            elif name not in values or values[name] == "":
                if name not in file_map:
                    missing.append(name)
    if missing:
        raise ActionError(f"missing required field(s): {', '.join(missing)}. Use --set name=value / --file name=path.")
    return values, file_map


def perform_action(client: RouterClient, page: dict[str, Any], action: dict[str, Any],
                   sets: dict[str, str], files: Optional[dict[str, str]] = None,
                   *, apply: bool = False, allow_destructive: bool = False,
                   backup: bool = True, merge_sources: Optional[list[str]] = None) -> dict[str, Any]:
    base_values: dict[str, str] = {}
    fetched_sources: list[str] = []
    for src in (merge_sources or []):
        r = client.get(src)
        lines = parse_asp(r.text)
        # Only flat/simple key=value lines can be merged safely into a form.
        flat: dict[str, str] = {}
        for k, v in lines.items():
            if not isinstance(v, (dict, list)):
                flat[k] = str(v)
        # Also merge one-level nested dicts (e.g. basic_info=devId=..&..)
        for k, v in lines.items():
            if isinstance(v, dict):
                for kk, vv in v.items():
                    flat.setdefault(kk, str(vv))
        base_values.update(flat)
        fetched_sources.append(src)
    values, file_map = build_action_fields(action, sets, files, base_values)
    merge_note = ""
    if fetched_sources:
        fields_spec = action.get("fields") or []
        known = {f.get("name") for f in fields_spec if f.get("name")}
        used = {k: v for k, v in base_values.items() if (not known or k in known)}
        merge_note = (f"merged {len(used)} field(s) from {', '.join(fetched_sources)}" if used
                      else f"no matching fields from {', '.join(fetched_sources)}")
    target = action.get("action") or action.get("path") or ""
    if not target:
        raise ActionError("action has no target endpoint in catalog")
    target = normalize_endpoint(target)
    is_destructive = bool(action.get("destructive"))
    method = (action.get("method") or "POST").upper()
    multipart = (action.get("enctype") == "multipart") or bool(file_map)
    needs_csrf = False if method == "GET" else action.get("needs_csrfMask", True)
    field_specs = action.get("fields") or []
    types = {f.get("name"): (f.get("type") or "text").lower() for f in field_specs}
    result: dict[str, Any] = {
        "page": page.get("id"),
        "action": action.get("id"),
        "title": action.get("title"),
        "destructive": is_destructive,
        "url": target,
        "method": action.get("method", "POST"),
        "enctype": "multipart/form-data" if multipart else "application/x-www-form-urlencoded",
        "fields": values,
        "files": {k: str(Path(v).expanduser()) for k, v in file_map.items()},
        "needs_csrfMask": needs_csrf,
        "applied": False,
    }
    if merge_sources:
        result["merge_sources"] = fetched_sources
        result["merge_note"] = merge_note
    if not apply:
        result["dry_run"] = True
        result["hint"] = "dry run only; pass --apply to send" + (
            " (and --allow-destructive for destructive actions)" if is_destructive else "")
        return result
    if is_destructive and not allow_destructive:
        raise ActionError(
            f"action '{page.get('id')}.{action.get('id')}' is destructive ({action.get('title')}). "
            "Re-run with --allow-destructive if you are sure."
        )
    if backup and method != "GET":
        try:
            p = save_backup(client, label="pre-action")
            result["backup"] = str(p)
        except AuthRequired:
            raise
        except Exception as e:
            raise ActionError(f"could not create safety backup before change ({e}); aborting. Use --no-backup to override.")
    if method == "GET":
        resp = client.get(target, params=values or None)
    elif multipart:
        file_items = []
        for field_name, path in file_map.items():
            fp = Path(path).expanduser()
            if not fp.exists():
                raise ActionError(f"file not found: {fp}")
            content = fp.read_bytes()
            file_items.append((field_name, fp.name, content, "application/octet-stream"))
        resp = client.post_multipart(target, values, file_items, csrf=needs_csrf)
    else:
        resp = client.post_form(target, values, csrf=needs_csrf)
    text = resp.text
    result["applied"] = True
    result["status"] = resp.status
    result["response"] = text.strip()
    result["success"] = (text.strip() == "success") or resp.status in (301, 302, 303)
    if resp.is_redirect():
        result["redirect"] = resp.header("location")
    return result
