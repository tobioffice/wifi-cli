"""Command line interface for wifi-cli."""
from __future__ import annotations

import argparse
import getpass
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Optional

from . import __version__
from .catalog import all_actions, get_page, pages, resolve_action, load_catalog
from .client import RouterClient, normalize_endpoint
from .errors import ActionError, AuthRequired, RouterError
from .ops import (build_action_fields, dynamic_init_request, fetch_endpoint, make_client,
                  perform_action, save_backup)
from .curated import (lan_show, wifi_security_entries, wifi_set_basic, wifi_set_security,
                      wifi_show)
from .parse import (decode_text, normalize_config_export, parse_asp, parse_config_tuples,
                    parse_config_xml, parse_json_or_asp, parse_nested)
from .session import Session, backup_dir, normalize_cookie, session_path
from .ui import BOLD, CYAN, GREEN, RED, YELLOW, color, eprint, print_json, print_kv, print_sections, print_table

COMMON = argparse.ArgumentParser(add_help=False)
COMMON.add_argument("--host", default=argparse.SUPPRESS, help="router host/URL (default 192.168.1.1)")
COMMON.add_argument("--timeout", type=float, default=argparse.SUPPRESS, help="HTTP timeout seconds")
COMMON.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="JSON output")
COMMON.add_argument("--raw", action="store_true", default=argparse.SUPPRESS, help="raw response output")


def flag(args: argparse.Namespace, name: str) -> bool:
    return bool(getattr(args, name, False))


def output(args: argparse.Namespace, obj: Any) -> None:
    if flag(args, "json"):
        print_json(obj)
    else:
        if isinstance(obj, dict):
            print_kv(obj)
        elif isinstance(obj, list) and obj and all(isinstance(x, dict) for x in obj):
            print_table(obj)
        else:
            print(obj)


# --------------------------------------------------------------------------
# auth
# --------------------------------------------------------------------------

def cmd_auth_status(args: argparse.Namespace) -> int:
    session = Session.load()
    client = make_client(args)
    authenticated, detail = client.check_auth()
    info: dict[str, Any] = {
        "host": client.host,
        "session_file": str(session_path()),
        "cookie_saved": bool(session.cookie),
        "authenticated": authenticated,
        "detail": detail,
    }
    if authenticated:
        try:
            asp = parse_asp(client.asp_text("dev_basic_info"))
            info["device"] = asp.get("basic_info", asp)
        except Exception as e:
            info["device_error"] = str(e)
        # Remember the authenticated host/mode; no secret is stored for IP-bound sessions.
        if not session.cookie:
            session.host = client.host
            session.source = "browser-ip-session"
            session.saved_at = time.time()
            try:
                session.save()
            except Exception:
                pass
    if flag(args, "json"):
        print_json(info)
    else:
        status = color("authenticated", GREEN) if authenticated else color("not authenticated", YELLOW)
        print(f"router: {client.host}")
        print(f"status: {status} ({detail})")
        print(f"session file: {info['session_file']}")
        if info.get("device"):
            print_kv(info["device"])
    return 0


def cmd_auth_login(args: argparse.Namespace) -> int:
    session = Session.load()
    host = getattr(args, "host", None) or session.host or "192.168.1.1"
    username = args.username or os.environ.get("WIFI_CLI_USERNAME") or input("Username [admin]: ").strip() or "admin"
    password = args.password
    if password == "-":
        password = sys.stdin.readline().rstrip("\n")
    elif password is None:
        password = os.environ.get("WIFI_CLI_PASSWORD")
    if password is None:
        password = getpass.getpass(f"Password for {username}@{host}: ")
    session.host = host
    session.username = username
    client = RouterClient(host=host, session=session, timeout=getattr(args, "timeout", 15.0))
    try:
        resp = client.login(username, password)
    except RouterError as e:
        eprint(color(f"login failed: {e}", RED))
        return 1
    out = {"authenticated": True, "host": host, "username": username,
           "session_file": str(session_path()), "router_response": resp}
    if flag(args, "json"):
        print_json(out)
    else:
        print(color(f"login successful; sessionid saved to {session_path()}", GREEN))
    return 0


def cmd_auth_set_cookie(args: argparse.Namespace) -> int:
    raw = args.cookie
    if raw is None:
        if sys.stdin.isatty():
            eprint("Paste the sessionid cookie (or Set-Cookie header), then press Enter + Ctrl-D:")
        raw = sys.stdin.read()
    try:
        cookie = normalize_cookie(raw)
    except ActionError as e:
        eprint(color(f"invalid cookie: {e}", RED))
        return 1
    session = Session.load()
    host = getattr(args, "host", None) or session.host or "192.168.1.1"
    session.host = host
    session.cookie = cookie
    session.source = args.source or "browser-capture"
    session.saved_at = time.time()
    client = RouterClient(host=host, session=session, timeout=getattr(args, "timeout", 15.0))
    authenticated, detail = client.check_auth()
    if not authenticated and not args.no_verify:
        eprint(color(f"cookie rejected by router ({detail}); not saved", RED))
        return 1
    p = session.save()
    out = {"saved": True, "session_file": str(p), "host": host,
           "authenticated": authenticated, "detail": detail}
    if flag(args, "json"):
        print_json(out)
    else:
        print(color(f"session cookie saved to {p} ({detail})", GREEN))
    return 0


def cmd_auth_logout(args: argparse.Namespace) -> int:
    client = make_client(args)
    ok = False
    err = ""
    try:
        resp = client.logout()
        ok = resp.status < 400 and resp.text.strip() != "false" and "login" not in resp.header("location").lower()
    except Exception as e:
        err = str(e)
    Session.clear()
    out = {"logged_out": ok, "error": err or None, "session_cleared": True}
    if flag(args, "json"):
        print_json(out)
    else:
        print("logout sent; local session cleared" if ok else "local session cleared" + (f" ({err})" if err else ""))
    return 0


def cmd_auth_clear(args: argparse.Namespace) -> int:
    Session.clear()
    if flag(args, "json"):
        print_json({"session_cleared": True, "session_file": str(session_path())})
    else:
        print(f"cleared {session_path()}")
    return 0


# --------------------------------------------------------------------------
# generic reads
# --------------------------------------------------------------------------

def cmd_get(args: argparse.Namespace) -> int:
    client = make_client(args)
    params = {}
    for item in (args.param or []):
        if "=" not in item:
            raise ActionError(f"--param expects key=value, got {item!r}")
        k, v = item.split("=", 1)
        params[k] = v
    resp = client.get(args.endpoint, params=params or None)
    if flag(args, "raw"):
        sys.stdout.write(resp.text)
        if not resp.text.endswith("\n"):
            sys.stdout.write("\n")
        return 0
    text = resp.text
    if flag(args, "json"):
        print_json(parse_json_or_asp(text))
    else:
        parsed = parse_asp(text)
        if parsed:
            print_kv(parsed)
        else:
            print(text.strip())
    return 0


# --------------------------------------------------------------------------
# catalog: pages / actions / page / action / apply
# --------------------------------------------------------------------------

def cmd_pages(args: argparse.Namespace) -> int:
    rows = []
    for p in pages():
        rows.append({
            "id": p.get("id", ""),
            "title": p.get("title", ""),
            "access": ",".join(p.get("access") or []),
            "control": p.get("control_file", ""),
            "reads": len(p.get("init_requests") or []),
            "actions": len(p.get("actions") or []),
        })
    if flag(args, "json"):
        print_json(rows)
    else:
        print_table(rows, ["id", "title", "access", "reads", "actions", "control"])
    return 0


def cmd_actions(args: argparse.Namespace) -> int:
    if args.page:
        plist = [get_page(args.page)]
    else:
        plist = pages()
    rows = []
    for p in plist:
        for a in p.get("actions") or []:
            fields = a.get("fields") or []
            fnames = ", ".join(f.get("name", "?") for f in fields[:6])
            if len(fields) > 6:
                fnames += f", +{len(fields) - 6} more"
            rows.append({
                "ref": f"{p.get('id')}.{a.get('id')}",
                "title": a.get("title", ""),
                "target": str(a.get("action", "")).replace("boaform/", ""),
                "destructive": "YES" if a.get("destructive") else "",
                "fields": fnames,
            })
    if flag(args, "json"):
        print_json(rows)
    else:
        print_table(rows, ["ref", "title", "target", "destructive", "fields"], max_width=45)
    return 0


def cmd_action(args: argparse.Namespace) -> int:
    page, action = resolve_action(args.ref)
    if flag(args, "json"):
        print_json({"page": page.get("id"), **action})
        return 0
    print(color(f"{page.get('id')}.{action.get('id')} — {action.get('title', '')}", BOLD))
    print(f"target: {action.get('method', 'POST')} /{str(action.get('action', '')).lstrip('/')}")
    print(f"destructive: {'YES' if action.get('destructive') else 'no'}")
    if action.get("notes"):
        print(f"notes: {action.get('notes')}")
    fields = action.get("fields") or []
    if fields:
        print()
        rows = []
        for f in fields:
            opts = f.get("options")
            opt_s = ""
            if opts:
                opt_s = ", ".join(f"{o.get('value')}={o.get('label')}" if isinstance(o, dict) else str(o) for o in opts[:8])
                if len(opts) > 8:
                    opt_s += ", ..."
            row = {"name": f.get("name", ""), "type": f.get("type", ""),
                   "required": "yes" if f.get("required") else "",
                   "default": f.get("default", ""),
                   "label": f.get("label", "") or f.get("constraints", "")}
            if opt_s:
                row["options"] = opt_s
            rows.append(row)
        print_table(rows)
    return 0


def cmd_page(args: argparse.Namespace) -> int:
    client = make_client(args)
    page = get_page(args.page)
    reqs = page.get("init_requests") or []
    results: dict[str, Any] = {}
    sections: list[tuple[str, Any]] = []
    skipped = []
    for i, req in enumerate(reqs):
        path = req.get("path", "")
        label = f"{req.get('method', 'GET')} /{str(path).lstrip('/')}"
        if dynamic_init_request(req):
            skipped.append({"request": req, "reason": "dynamic JS path/query"})
            continue
        try:
            data = fetch_endpoint(client, req)
        except AuthRequired:
            raise
        except Exception as e:
            results[path] = {"error": str(e)}
            sections.append((label, f"ERROR: {e}"))
            continue
        results[path] = data
        sections.append((label, data))
    if flag(args, "json"):
        print_json({"page": page.get("id"), "title": page.get("title"), "data": results,
                    "skipped": skipped})
    else:
        print(color(f"== {page.get('id')} — {page.get('title', '')} ==", BOLD))
        if page.get("notes"):
            print(f"notes: {page.get('notes')}")
        print()
        for title, data in sections:
            print(color(f"-- {title} --", CYAN))
            if isinstance(data, dict):
                print_kv(data)
            elif isinstance(data, list) and data and all(isinstance(x, dict) for x in data):
                print_table(data)
            else:
                print(data)
            print()
        for s in skipped:
            print(color(f"(skipped dynamic request: {s['request'].get('path')})", YELLOW))
    return 0


def parse_sets(items: list[str] | None) -> dict[str, str]:
    out: dict[str, str] = {}
    for item in items or []:
        if "=" not in item:
            raise ActionError(f"--set expects name=value, got {item!r}")
        k, v = item.split("=", 1)
        out[k.strip()] = v
    return out


def parse_files(items: list[str] | None) -> dict[str, str]:
    out: dict[str, str] = {}
    for item in items or []:
        if "=" not in item:
            raise ActionError(f"--file expects field=path, got {item!r}")
        k, v = item.split("=", 1)
        out[k.strip()] = v
    return out


def cmd_apply(args: argparse.Namespace) -> int:
    page, action = resolve_action(args.ref)
    client = make_client(args)
    sets = parse_sets(args.set)
    files = parse_files(args.file)
    # Special-case the headerless XML config export: use the dedicated raw-socket backup path.
    if page.get("id") == "mgmt_device" and action.get("id") == "download_config":
        if not args.apply:
            out = {"page": "mgmt_device", "action": "download_config", "dry_run": True,
                   "hint": "use 'wifi-cli backup --out FILE' (or re-run with --apply) to export config XML safely"}
            print_json(out) if flag(args, "json") else print_kv(out)
            return 0
        p = save_backup(client, out=sets.get("out"), label="config")
        out = {"applied": True, "path": str(p), "bytes": p.stat().st_size}
        print_json(out) if flag(args, "json") else print(color(f"config exported: {p}", GREEN))
        return 0
    res = perform_action(
        client, page, action, sets, files,
        apply=bool(args.apply), allow_destructive=bool(args.allow_destructive),
        backup=not args.no_backup, merge_sources=args.from_ or None,
    )
    if flag(args, "json"):
        print_json(res)
    else:
        print(color(f"{page.get('id')}.{action.get('id')} — {action.get('title', '')}", BOLD))
        print(f"{res['method']} {res['url']} ({res['enctype']})")
        for k, v in res["fields"].items():
            types = {f.get("name"): (f.get("type") or "").lower() for f in action.get("fields") or []}
            shown = "***" if types.get(k) == "password" and v else v
            print(f"  {k} = {shown}")
        for k, v in res.get("files", {}).items():
            print(f"  {k} = @{v}")
        if res["dry_run"]:
            print(color(res.get("hint", "dry run"), YELLOW))
        elif res.get("applied"):
            print(f"backup: {res.get('backup')}")
            print(f"HTTP {res.get('status')}: {res.get('response')!r}")
            if res.get("success"):
                print(color("OK: router reported success", GREEN))
            else:
                print(color("router did not return the literal 'success'; inspect response above", YELLOW))
    return 0 if (res.get("dry_run") or res.get("success") or not res.get("applied")) else 0


# --------------------------------------------------------------------------
# status / info / wan / pon / clients
# --------------------------------------------------------------------------

STATUS_ENDPOINTS = [
    ("device", "dev_basic_info"),
    ("resources", "dev_resource_info"),
    ("wan_v4", "listWanConfig"),
    ("wan_v6", "listWanConfigIpv6"),
    ("pppoe", "get_pppoe_status"),
    ("pon", "ponGetStatus"),
    ("lan", "get_lan_interface_info"),
    ("dhcp_leases", "E8BDhcpClientList"),
    ("wifi_status", "wlStatus_parm"),
    ("wifi_clients", "wirelessClientList"),
    ("catv", "catvGetStatus"),
]


def collect_status(client: RouterClient, keys: list[tuple[str, str]]) -> list[tuple[str, Any, str]]:
    out = []
    for name, ep in keys:
        try:
            text = client.asp_text(ep)
            out.append((name, parse_asp(text), ep))
        except AuthRequired:
            raise
        except Exception as e:
            out.append((name, {"error": str(e)}, ep))
    return out


def cmd_status(args: argparse.Namespace) -> int:
    client = make_client(args)
    data = collect_status(client, STATUS_ENDPOINTS)
    if flag(args, "json") or flag(args, "raw"):
        print_json({name: val for name, val, _ in data})
        return 0
    for name, val, ep in data:
        print(color(f"== {name} (getASPdata/{ep}) ==", BOLD))
        if isinstance(val, dict) and "error" in val and len(val) == 1:
            print(color(val["error"], RED))
        else:
            print_kv(val) if isinstance(val, dict) else print(val)
        print()
    return 0


def cmd_info(args: argparse.Namespace) -> int:
    client = make_client(args)
    data = collect_status(client, [("device", "dev_basic_info"), ("resources", "dev_resource_info"),
                                   ("custom", "custom_page")])
    if flag(args, "json") or flag(args, "raw"):
        print_json({name: val for name, val, _ in data})
    else:
        for name, val, ep in data:
            print(color(f"== {name} ==", BOLD))
            print_kv(val) if isinstance(val, dict) else print(val)
            print()
    return 0


def cmd_wan(args: argparse.Namespace) -> int:
    client = make_client(args)
    data = collect_status(client, [("wan_v4", "listWanConfig"), ("wan_v6", "listWanConfigIpv6"),
                                   ("pppoe", "get_pppoe_status")])
    if flag(args, "json") or flag(args, "raw"):
        print_json({name: val for name, val, _ in data})
    else:
        for name, val, ep in data:
            print(color(f"== {name} ==", BOLD))
            print_kv(val) if isinstance(val, dict) else print(val)
            print()
    return 0


def cmd_pon(args: argparse.Namespace) -> int:
    client = make_client(args)
    val = parse_asp(client.asp_text("ponGetStatus"))
    if flag(args, "json") or flag(args, "raw"):
        print_json(val)
    else:
        print_kv(val)
    return 0


def cmd_clients(args: argparse.Namespace) -> int:
    client = make_client(args)
    leases = parse_asp(client.asp_text("E8BDhcpClientList")).get("dhcp_cli", [])
    wl = parse_asp(client.asp_text("wirelessClientList")).get("wlan_cli", [])
    if flag(args, "json"):
        print_json({"dhcp_leases": leases, "wireless_clients": wl})
        return 0
    print(color("== DHCP leases ==", BOLD))
    print_table(leases, ["index", "devname", "macAddr", "ipAddr", "liveTime"])
    print()
    print(color("== Wireless clients ==", BOLD))
    print_table(wl, ["index", "ssidname", "rssi", "txrate", "tx_pack", "rx_pack", "expired_time"])
    return 0


# --------------------------------------------------------------------------
# curated wifi / lan
# --------------------------------------------------------------------------

def cmd_wifi(args: argparse.Namespace) -> int:
    client = make_client(args)
    sub = args.wifi_cmd
    if sub == "show":
        data = wifi_show(client, band=args.band, show_secrets=args.show_secrets)
        if flag(args, "json"):
            print_json(data)
        else:
            for label in ("2.4G", "5GHz"):
                if label not in data:
                    continue
                block = data[label]
                print(color(f"== {label} basic ==", BOLD))
                print_kv(block["basic"])
                print(color(f"== {label} security (SSIDs) ==", BOLD))
                print_table(block["security"], ["ssid", "index", "security_method", "wpaAuth",
                                                 "pskFormat", "pskValue", "wpa2ciphersuite_a"])
                print(color(f"== {label} advanced ==", BOLD))
                print_kv(block["advanced"])
                print(color(f"== {label} WPS ==", BOLD))
                print_kv(block["wps"])
                print()
            print(color("== live SSID status ==", BOLD))
            print_table(data.get("status") or [], ["index", "ssidname", "channel", "mode",
                                                    "BSSID", "encryptState", "wlan_ssid_attr"])
        return 0
    if sub == "set":
        overrides = parse_sets(args.set)
        for cli_key, field in (("ssid", "ssid"), ("channel", "channel"), ("hidden", "hidden"),
                               ("disabled", "disabled"), ("bandwidth", "bandwidth"),
                               ("txpower", "txpower"), ("wmm", "wmm"), ("band_code", "band")):
            val = getattr(args, cli_key, None)
            if val is not None:
                overrides[field] = str(val)
        res = wifi_set_basic(client, args.band, overrides, apply=bool(args.apply),
                             backup=not args.no_backup)
    elif sub == "security":
        overrides = parse_sets(args.set)
        for cli_key, field in (("psk", "pskValue"), ("security_method", "security_method"),
                               ("wpa_auth", "wpaAuth"), ("psk_format", "pskFormat"),
                               ("radius_ip", "radiusIP"), ("radius_port", "radiusPort"),
                               ("radius_pass", "radiusPass")):
            val = getattr(args, cli_key, None)
            if val is not None:
                overrides[field] = str(val)
        res = wifi_set_security(client, args.band, args.ssid, args.ssid_index, overrides,
                                apply=bool(args.apply), backup=not args.no_backup,
                                show_secrets=args.show_secrets)
    elif sub == "list-ssids":
        res = {"band": args.band, "ssids": wifi_security_entries(client, args.band)}
        for item in res["ssids"]:
            item["pskValue"] = "***" if item.get("pskValue") else item.get("pskValue")
    else:
        raise ActionError("unknown wifi subcommand")
    if flag(args, "json"):
        print_json(res)
    else:
        if "dry_run" in res and res.get("dry_run"):
            print(color(f"{res.get('band', '')}: DRY RUN — no request sent", YELLOW))
            if res.get("changes"):
                for k, (old, new) in res["changes"].items():
                    print(f"  {k}: {old!r} -> {new!r}")
            else:
                print("  (no changes requested)")
            print(f"  target: POST {res.get('url')}")
            print(res.get("hint", ""))
        elif "applied" in res:
            print(color(f"applied to {res.get('band')}: HTTP {res.get('status')} -> {res.get('response')!r}", GREEN if res.get("success") else YELLOW))
            if res.get("backup"):
                print(f"backup: {res['backup']}")
        else:
            print_kv(res)
    return 0


def cmd_lan(args: argparse.Namespace) -> int:
    client = make_client(args)
    data = lan_show(client)
    if flag(args, "json"):
        print_json(data)
    else:
        print(color("== IPv4 LAN / DHCP ==", BOLD))
        print_kv(data["ipv4"])
        print()
        print(color("== DHCP reservations ==", BOLD))
        res = data.get("reservations")
        if isinstance(res, list) and res:
            print_table(res, ["mac", "ip"])
        else:
            print(res if not isinstance(res, list) else "(none)")
        print()
        print(color("== IPv6 LAN ==", BOLD))
        print_kv(data["ipv6"]) if isinstance(data["ipv6"], dict) else print(data["ipv6"])
        print()
        print(color("== IPv6 RA ==", BOLD))
        print_kv(data["ra"]) if isinstance(data["ra"], dict) else print(data["ra"])
    return 0


# --------------------------------------------------------------------------
# backup / config
# --------------------------------------------------------------------------

def cmd_backup(args: argparse.Namespace) -> int:
    client = make_client(args)
    if args.out:
        p = save_backup(client, out=args.out)
    else:
        p = save_backup(client, label=args.label or "config")
    values = parse_config_xml(p.read_bytes())
    out = {"path": str(p), "bytes": p.stat().st_size, "values": len(values)}
    if flag(args, "json"):
        print_json(out)
    else:
        print(color(f"config exported: {p} ({out['bytes']} bytes, {out['values']} values)", GREEN))
    return 0


def cmd_config_show(args: argparse.Namespace) -> int:
    if args.file:
        data = Path(args.file).expanduser().read_bytes()
        xml, was_xor = normalize_config_export(data)
    else:
        client = make_client(args)
        xml = client.export_config_raw()
        was_xor = False
    tuples = parse_config_tuples(xml)
    if args.filter:
        low = args.filter.lower()
        tuples = [(k, v) for k, v in tuples if low in k.lower() or low in v.lower()]
    if flag(args, "json"):
        print_json({k: v for k, v in tuples})
        return 0
    rows = []
    for k, v in tuples:
        if args.redact and any(s in k.upper() for s in ("PASS", "PSK", "SECRET", "KEY")):
            v = "***" if v else v
        rows.append({"key": k, "value": v})
    print_table(rows, ["key", "value"], max_width=80)
    return 0


def cmd_restore(args: argparse.Namespace) -> int:
    client = make_client(args)
    fp = Path(args.file).expanduser()
    if not fp.exists():
        raise ActionError(f"file not found: {fp}")
    if not args.apply:
        out = {"file": str(fp), "bytes": fp.stat().st_size, "dry_run": True,
               "hint": "pass --apply --allow-destructive to upload config and trigger restore"}
        if flag(args, "json"):
            print_json(out)
        else:
            print_kv(out)
        return 0
    if not args.allow_destructive:
        raise ActionError("config restore is destructive; pass --apply --allow-destructive")
    backup_path = None
    if not args.no_backup:
        backup_path = save_backup(client, label="pre-restore")
    data = fp.read_bytes()
    raw_lower = data[:200].lower()
    if data.lstrip().startswith(b"<") or b"<config" in raw_lower:
        from .parse import xor_tecomtec
        # Router expects the XOR-obfuscated form for upload (same as its export).
        from .parse import normalize_config_export
        # If plaintext XML, obfuscate with tecomtec XOR. If already encrypted, send as-is.
        upload = xor_tecomtec(data) if data.lstrip().startswith(b"<") else data
    else:
        upload = data
    resp = client.post_multipart("formMgmConfigUpload", {}, [("binary", fp.name, upload, "application/octet-stream")])
    text = resp.text.strip()
    out = {"applied": True, "status": resp.status, "response": text, "backup": str(backup_path) if backup_path else None}
    if flag(args, "json"):
        print_json(out)
    else:
        print(f"backup: {backup_path}")
        print(f"HTTP {resp.status}: {text!r}")
    return 0


# --------------------------------------------------------------------------
# parser
# --------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="wifi-cli",
        description="CLI for the Netlink/V-SOL HG323RGW router portal (192.168.1.1) — read + guarded config control.",
    )
    p.add_argument("--version", action="version", version=f"wifi-cli {__version__}")
    p.add_argument("--host", default=None, help="router host/URL (default from session or 192.168.1.1)")
    p.add_argument("--timeout", type=float, default=15.0, help="HTTP timeout seconds")
    p.add_argument("--json", action="store_true", help="JSON output (where supported)")
    p.add_argument("--raw", action="store_true", help="raw output (where supported)")
    sub = p.add_subparsers(dest="cmd", metavar="COMMAND")

    # auth
    pa = sub.add_parser("auth", help="login / session cookie management", parents=[COMMON])
    sa = pa.add_subparsers(dest="auth_cmd", metavar="SUBCOMMAND")
    x = sa.add_parser("status", parents=[COMMON], help="check saved session against router")
    x.set_defaults(func=cmd_auth_status)
    x = sa.add_parser("login", parents=[COMMON], help="log in with username/password and capture sessionid")
    x.add_argument("--username", "-u", default=None)
    x.add_argument("--password", "-p", default=None, help="password (or '-' for stdin); omit to be prompted safely")
    x.set_defaults(func=cmd_auth_login)
    x = sa.add_parser("set-cookie", parents=[COMMON], help="save sessionid captured from a browser login")
    x.add_argument("--cookie", "-c", default=None, help="Set-Cookie header / 'sessionid=...' / raw value (or stdin)")
    x.add_argument("--source", default="browser-capture")
    x.add_argument("--no-verify", action="store_true", help="save without checking against the router")
    x.set_defaults(func=cmd_auth_set_cookie)
    x = sa.add_parser("logout", parents=[COMMON], help="log out on router and clear local session")
    x.set_defaults(func=cmd_auth_logout)
    x = sa.add_parser("clear", parents=[COMMON], help="remove local session file only")
    x.set_defaults(func=cmd_auth_clear)

    # reads
    x = sub.add_parser("status", parents=[COMMON], help="dashboard of key status endpoints")
    x.set_defaults(func=cmd_status)
    x = sub.add_parser("info", parents=[COMMON], help="device info and resources")
    x.set_defaults(func=cmd_info)
    x = sub.add_parser("wan", parents=[COMMON], help="WAN connection status (IPv4/IPv6/PPPoE)")
    x.set_defaults(func=cmd_wan)
    x = sub.add_parser("pon", parents=[COMMON], help="PON/optical status")
    x.set_defaults(func=cmd_pon)
    x = sub.add_parser("clients", aliases=["devices"], parents=[COMMON], help="DHCP leases and wireless clients")
    x.set_defaults(func=cmd_clients)
    x = sub.add_parser("get", parents=[COMMON], help="GET any router endpoint / getASPdata name")
    x.add_argument("endpoint")
    x.add_argument("--param", "-q", action="append", help="query parameter key=value (repeatable)")
    x.set_defaults(func=cmd_get)

    # catalog
    x = sub.add_parser("pages", parents=[COMMON], help="list all reverse-engineered control pages")
    x.set_defaults(func=cmd_pages)
    x = sub.add_parser("actions", parents=[COMMON], help="list actions (optionally for one page)")
    x.add_argument("page", nargs="?")
    x.set_defaults(func=cmd_actions)
    x = sub.add_parser("action", parents=[COMMON], help="show action fields/options")
    x.add_argument("ref")
    x.set_defaults(func=cmd_action)
    x = sub.add_parser("page", parents=[COMMON], help="read all data endpoints for a control page")
    x.add_argument("page")
    x.set_defaults(func=cmd_page)
    x = sub.add_parser("apply", parents=[COMMON], help="preview/apply a catalog action (auto-backup before writes)")
    x.add_argument("ref", help="page.action (e.g. net_lan.formDhcpd) or unique action id")
    x.add_argument("--set", "-s", action="append", metavar="NAME=VALUE")
    x.add_argument("--file", "-f", action="append", metavar="FIELD=PATH")
    x.add_argument("--apply", action="store_true", help="actually send the request (default is dry-run)")
    x.add_argument("--allow-destructive", action="store_true", help="permit actions marked destructive")
    x.add_argument("--no-backup", action="store_true", help="skip automatic config backup before applying")
    x.add_argument("--from", dest="from_", action="append", metavar="ENDPOINT",
                   help="merge current values from a GET endpoint (e.g. init_dhcpmain_page) before --set overrides")
    x.set_defaults(func=cmd_apply)

    # curated wifi
    x = sub.add_parser("wifi", parents=[COMMON], help="show or change WiFi (2.4G/5G)")
    sw = x.add_subparsers(dest="wifi_cmd", metavar="SUBCOMMAND")
    y = sw.add_parser("show", parents=[COMMON], help="show current WiFi settings and status")
    y.add_argument("band", nargs="?", default=None, help="2g or 5g (default both)")
    y.add_argument("--show-secrets", action="store_true", help="show PSK/passphrases")
    y.set_defaults(func=cmd_wifi)
    y = sw.add_parser("list-ssids", parents=[COMMON], help="list SSID entries for a band")
    y.add_argument("band", help="2g or 5g")
    y.add_argument("--show-secrets", action="store_true")
    y.set_defaults(func=cmd_wifi)
    y = sw.add_parser("set", parents=[COMMON], help="change basic WiFi settings (dry-run unless --apply)")
    y.add_argument("band", choices=["2g", "5g", "2.4g", "5g"])
    y.add_argument("--ssid")
    y.add_argument("--channel", help="channel number (0 = auto)")
    y.add_argument("--hidden", choices=["0", "1"], help="1 = hide SSID")
    y.add_argument("--disabled", choices=["0", "1"], help="1 = disable radio")
    y.add_argument("--bandwidth", choices=["0", "1", "2"], help="0=20MHz 1=40MHz 2=20/40MHz")
    y.add_argument("--txpower", choices=["0", "1", "2", "3", "4"])
    y.add_argument("--wmm", choices=["0", "1"])
    y.add_argument("--band", dest="band_code", help="band mode code (see 'page net_2g' band_init list)")
    y.add_argument("--set", "-s", action="append", metavar="KEY=VALUE", help="override any basic field")
    y.add_argument("--apply", action="store_true")
    y.add_argument("--no-backup", action="store_true")
    y.set_defaults(func=cmd_wifi)
    y = sw.add_parser("security", parents=[COMMON], help="change WiFi security for an SSID (dry-run unless --apply)")
    y.add_argument("band", choices=["2g", "5g", "2.4g", "5g"])
    y.add_argument("--ssid", help="SSID name (default first SSID)")
    y.add_argument("--index", dest="ssid_index", help="SSID index number (alternative to --ssid)")
    y.add_argument("--psk", help="new WPA passphrase / PSK")
    y.add_argument("--security-method", dest="security_method", help="security method code (0=None 1=WEP 2=WPA 4=WPA2 6=WPA+WPA2)")
    y.add_argument("--wpa-auth", dest="wpa_auth", help="1=Enterprise 2=Personal(PSK)")
    y.add_argument("--psk-format", dest="psk_format", help="0=Passphrase 1=HEX 64 chars")
    y.add_argument("--radius-ip", dest="radius_ip")
    y.add_argument("--radius-port", dest="radius_port")
    y.add_argument("--radius-pass", dest="radius_pass")
    y.add_argument("--set", "-s", action="append", metavar="KEY=VALUE", help="override form field (pskValue, security_method, wpaAuth, pskFormat, ...)")
    y.add_argument("--apply", action="store_true")
    y.add_argument("--no-backup", action="store_true")
    y.add_argument("--show-secrets", action="store_true")
    y.set_defaults(func=cmd_wifi)

    # curated lan
    x = sub.add_parser("lan", parents=[COMMON], help="show LAN / DHCP / reservations / IPv6 config")
    x.set_defaults(func=cmd_lan)

    # config / backup
    x = sub.add_parser("backup", parents=[COMMON], help="export router configuration XML (safe read-only)")
    x.add_argument("--out", "-o", default=None)
    x.add_argument("--label", default="config")
    x.set_defaults(func=cmd_backup)
    x = sub.add_parser("config", parents=[COMMON], help="show exported config values")
    sc = x.add_subparsers(dest="config_cmd", metavar="SUBCOMMAND")
    y = sc.add_parser("show", parents=[COMMON], help="print config key/values (live export or --file)")
    y.add_argument("--file", default=None)
    y.add_argument("--filter", default=None, help="substring filter on key or value")
    y.add_argument("--redact", action="store_true", help="mask values of password-like keys")
    y.set_defaults(func=cmd_config_show)
    x = sub.add_parser("restore", parents=[COMMON], help="upload a config file to restore (dangerous, gated)")
    x.add_argument("file")
    x.add_argument("--apply", action="store_true")
    x.add_argument("--allow-destructive", action="store_true")
    x.add_argument("--no-backup", action="store_true")
    x.set_defaults(func=cmd_restore)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    func = getattr(args, "func", None)
    if func is None:
        parser.print_help()
        return 0
    try:
        return func(args) or 0
    except AuthRequired as e:
        eprint(color(f"auth required: {e}", RED))
        return 2
    except (ActionError, RouterError) as e:
        eprint(color(f"error: {e}", RED))
        return 1
    except KeyboardInterrupt:
        eprint("interrupted")
        return 130
    except BrokenPipeError:
        return 0


if __name__ == "__main__":
    sys.exit(main())
