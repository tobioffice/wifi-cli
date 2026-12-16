#!/usr/bin/env python3
"""Merge reverse-engineering spec JSON files into src/wifi_cli/catalog.json and docs/CONTROLS.md."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPECS = ROOT / "specs"
OUT = ROOT / "src" / "wifi_cli" / "catalog.json"
DOCS = ROOT / "docs" / "CONTROLS.md"


def clean_path(p):
    if not isinstance(p, str):
        return p
    s = p.strip()
    if s.startswith("http://") or s.startswith("https://"):
        return s
    s = s.lstrip("/")
    while "//" in s:
        s = s.replace("//", "/")
    if s.startswith("boaform/boaform/"):
        s = "boaform/" + s[len("boaform/boaform/"):]
    if s.startswith("getASPdata/"):
        s = "boaform/" + s
    elif s.startswith("admin/"):
        s = "boaform/" + s
    return s


def slugify(s):
    s = re.sub(r"[^a-zA-Z0-9]+", "_", str(s)).strip("_").lower()
    return s or "item"


def normalize_page(page, src):
    pid = page.get("id") or slugify(page.get("control_file", "").replace("_control.js", ""))
    page["id"] = pid
    page.setdefault("access", [])
    page.setdefault("title", page.get("control_file", pid))
    page.setdefault("notes", "")
    # init requests
    new_inits = []
    seen = set()
    for req in page.get("init_requests") or []:
        if not isinstance(req, dict):
            continue
        path = clean_path(req.get("path") or "")
        method = (req.get("method") or "GET").upper()
        form = req.get("form")
        query = req.get("query")
        key = (method, path, json.dumps(form, sort_keys=True) if isinstance(form, dict) else None, str(query))
        if key in seen:
            continue
        # drop standalone CSRF token fetches from page data lists
        if path.rstrip("/").lower().endswith("getaspdata/fmask") or path.rstrip("/").lower() == "boaform/getaspdata/fmask":
            continue
        seen.add(key)
        req["path"] = path
        req["method"] = method
        req.setdefault("returns", "keyvalue_lines")
        new_inits.append(req)
    page["init_requests"] = new_inits
    # actions
    new_actions = []
    seen_ids = set()
    for i, act in enumerate(page.get("actions") or []):
        if not isinstance(act, dict):
            continue
        target = clean_path(act.get("action") or act.get("path") or "")
        m = str(act.get("method") or "POST").upper()
        if not target or m not in ("GET", "POST"):
            # client-only UI navigation/toggle action with no server endpoint
            continue
        act["action"] = target
        act["method"] = m
        aid = act.get("id") or act.get("form_id") or slugify(target.rsplit("/", 1)[-1] or f"action{i}")
        aid = re.sub(r"[^a-zA-Z0-9_.-]+", "_", str(aid)).strip("_") or f"action{i}"
        base = aid
        n = 2
        while aid in seen_ids:
            aid = f"{base}_{n}"
            n += 1
        seen_ids.add(aid)
        act["id"] = aid
        act.setdefault("title", aid)
        if act.get("enctype") not in ("urlencoded", "multipart"):
            act["enctype"] = "urlencoded"
        act.setdefault("needs_csrfMask", True)
        act["destructive"] = bool(act.get("destructive"))
        fields = []
        for f in act.get("fields") or []:
            if not isinstance(f, dict):
                continue
            fname = str(f.get("name") or "")
            if fname == "csrfMask":
                # injected automatically by the client; keep needs_csrfMask
                continue
            if not fname or not re.fullmatch(r"[A-Za-z0-9_.\-\[\]]+", fname):
                # dynamic/placeholder pseudo-field described in notes; allow --set for it
                act["allow_extra_fields"] = True
                continue
            fields.append(f)
        act["fields"] = fields
        act.setdefault("notes", "")
        new_actions.append(act)
    page["actions"] = new_actions
    page["_source_file"] = src
    return page


def main():
    merged = {}
    order = []
    sources = sorted(SPECS.glob("*.json"))
    for sp in sources:
        try:
            data = json.loads(sp.read_text())
        except Exception as e:
            print(f"WARN {sp.name}: invalid JSON: {e}", file=sys.stderr)
            continue
        for page in data.get("pages", []):
            p = normalize_page(page, sp.name)
            pid = p["id"]
            if pid not in merged:
                merged[pid] = p
                order.append(pid)
            else:
                existing = merged[pid]
                # Merge access union, init_requests and actions without duplicate paths/ids.
                for a in p["access"]:
                    if a not in existing["access"]:
                        existing["access"].append(a)
                seen_paths = {(r.get("method"), r.get("path")) for r in existing["init_requests"]}
                for r in p["init_requests"]:
                    if (r.get("method"), r.get("path")) not in seen_paths:
                        existing["init_requests"].append(r)
                        seen_paths.add((r.get("method"), r.get("path")))
                existing_by_id = {a["id"]: a for a in existing["actions"]}
                for a in p["actions"]:
                    if a["id"] in existing_by_id:
                        prev = existing_by_id[a["id"]]
                        if (prev.get("action") == a.get("action")
                                and prev.get("method") == a.get("method")):
                            # Same action duplicated in admin/user variant page: keep richer record.
                            for f in a.get("fields", []):
                                if f.get("name") not in {x.get("name") for x in prev.get("fields", [])}:
                                    prev.setdefault("fields", []).append(f)
                            if a.get("allow_extra_fields"):
                                prev["allow_extra_fields"] = True
                            if not prev.get("notes") and a.get("notes"):
                                prev["notes"] = a["notes"]
                            continue
                        n = 2
                        cand = f"{a['id']}_{n}"
                        while cand in existing_by_id:
                            n += 1
                            cand = f"{a['id']}_{n}"
                        a["id"] = cand
                    existing["actions"].append(a)
                    existing_by_id[a["id"]] = a
                if p.get("notes") and p["notes"] not in existing.get("notes", ""):
                    existing["notes"] = (existing.get("notes", "") + " | " + p["notes"]).strip(" |")
    pages = []
    for pid in order:
        p = merged[pid]
        p.pop("_source_file", None)
        pages.append(p)
    catalog = {"version": 1, "generator": "scripts/build_catalog.py", "pages": pages}
    OUT.write_text(json.dumps(catalog, indent=1, ensure_ascii=False) + "\n")
    # stats
    n_actions = sum(len(p["actions"]) for p in pages)
    n_reads = sum(len(p["init_requests"]) for p in pages)
    n_destr = sum(1 for p in pages for a in p["actions"] if a.get("destructive"))
    print(f"pages={len(pages)} actions={n_actions} read_endpoints={n_reads} destructive_actions={n_destr} -> {OUT}")

    # docs/CONTROLS.md
    lines = ["# Router control catalog", "",
             f"Generated from {len(pages)} control pages; {n_actions} actions, {n_reads} read endpoints ({n_destr} destructive).", "",
             "## Pages", "", "| Page id | Title | Access | Reads | Actions | Control JS |", "|---|---|---|---|---|---|"]
    for p in pages:
        lines.append(f"| `{p['id']}` | {p.get('title','')} | {', '.join(p.get('access') or [])} | {len(p['init_requests'])} | {len(p['actions'])} | {p.get('control_file','')} |")
    lines.append("")
    for p in pages:
        lines.append(f"## `{p['id']}` — {p.get('title','')}")
        lines.append("")
        if p.get("control_file"):
            lines.append(f"Control JS: `{p['control_file']}` · Access: {', '.join(p.get('access') or []) or '-'}")
            lines.append("")
        if p.get("init_requests"):
            lines.append("**Read endpoints**")
            for r in p["init_requests"]:
                lines.append(f"- `{r.get('method','GET')} {r.get('path')}` — {r.get('returns','')}")
            lines.append("")
        if p.get("actions"):
            lines.append("**Actions**")
            lines.append("")
            lines.append("| Action | Title | Target | Destructive | Key fields |")
            lines.append("|---|---|---|---|---|")
            for a in p["actions"]:
                fnames = ", ".join(f.get("name", "?") for f in a.get("fields", [])[:8])
                if len(a.get("fields", [])) > 8:
                    fnames += f", +{len(a['fields']) - 8}"
                lines.append(f"| `{a['id']}` | {a.get('title','')} | `{a.get('method','POST')} {a.get('action','')}` | {'YES' if a.get('destructive') else 'no'} | {fnames} |")
            lines.append("")
        if p.get("notes"):
            lines.append(f"Notes: {p['notes']}")
            lines.append("")
    DOCS.write_text("\n".join(lines) + "\n")
    print(f"docs -> {DOCS}")


if __name__ == "__main__":
    main()
