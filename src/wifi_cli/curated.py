"""Curated read/write helpers for common tasks (WiFi, LAN)."""
from __future__ import annotations

from typing import Any, Optional

from .client import RouterClient
from .errors import ActionError, AuthRequired, RouterError
from .ops import save_backup
from .parse import parse_asp


def parse_kv_lines(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v
    return out


BAND_CODES = {"2g": ("2.4G", "2G"), "5g": ("5GHz", "5G")}


def _norm_band(band: str) -> str:
    b = band.lower().replace("2.4", "2").replace("ghz", "g").replace(" ", "")
    if b in ("2g", "2"):
        return "2g"
    if b in ("5g", "5"):
        return "5g"
    raise ActionError("band must be 2g or 5g")


def wifi_show(client: RouterClient, band: Optional[str] = None,
              show_secrets: bool = False) -> dict[str, Any]:
    bands = [_norm_band(band)] if band else ["2g", "5g"]
    out: dict[str, Any] = {}
    for b in bands:
        label, code = BAND_CODES[b]
        basic = parse_kv_lines(client.asp_text(f"wlanPageInit_{code}"))
        sec_raw = parse_asp(client.asp_text(f"initWlWpa_data_{code}"))
        security = []
        for ssid, val in sec_raw.items():
            if not isinstance(val, dict):
                continue
            item = {"ssid": ssid}
            for k, v in val.items():
                if k == "pskValue" and v and not show_secrets:
                    item[k] = "***"
                elif k == "radiusPass" and v and not show_secrets:
                    item[k] = "***"
                else:
                    item[k] = v
            security.append(item)
        try:
            adv = parse_kv_lines(client.asp_text(f"Wlan_Adv_Data_init_{code}"))
        except AuthRequired:
            raise
        except Exception as e:
            adv = {"error": str(e)}
        try:
            wps = parse_kv_lines(client.asp_text(f"WPS_Page_init_{code}"))
            if wps.get("localPin") and not show_secrets:
                wps["localPin"] = "***"
        except AuthRequired:
            raise
        except Exception as e:
            wps = {"error": str(e)}
        try:
            multi = parse_kv_lines(client.asp_text(f"Multi_AP_Page_init_{code}"))
        except AuthRequired:
            raise
        except Exception as e:
            multi = {"error": str(e)}
        out[label] = {"basic": basic, "security": security, "advanced": adv,
                      "wps": wps, "multiple_ap": multi}
    try:
        status = parse_asp(client.asp_text("wlStatus_parm")).get("wlan_info", [])
    except AuthRequired:
        raise
    except Exception as e:
        status = [{"error": str(e)}]
    out["status"] = status
    return out


WIFI_FLAG_MAP = {
    "ssid": "ssid",
    "channel": "chan",
    "hidden": "wlHide",
    "disabled": "wlanDisabled",
    "bandwidth": "chanwid",
    "txpower": "txpower",
    "band": "band",
    "wmm": "wl_wmm_func",
    "ctlband": "ctlband",
    "mode": "mode",
    "regdomain": "regdomain_demo",
}


def wifi_set_basic(client: RouterClient, band: str, overrides: dict[str, str],
                   apply: bool = False, backup: bool = True) -> dict[str, Any]:
    b = _norm_band(band)
    label, code = BAND_CODES[b]
    init = parse_kv_lines(client.asp_text(f"wlanPageInit_{code}"))
    if not init:
        raise RouterError(f"wlanPageInit_{code} returned no settings")
    payload = dict(init)
    payload.setdefault("basicrates", "")
    payload.setdefault("operrates", "")
    payload["wlan_idx"] = "0" if b == "2g" else "1"
    payload.setdefault("Band2G5GSupport", "1")
    payload.setdefault("WiFiTest", "0")
    changes: dict[str, list[str]] = {}
    for key, val in overrides.items():
        field = WIFI_FLAG_MAP.get(key)
        if not field:
            raise ActionError(
                f"unknown option '{key}'. Valid: {', '.join(sorted(WIFI_FLAG_MAP))}")
        old = payload.get(field, "")
        if old != val:
            changes[field] = [old, val]
        payload[field] = val
    if "ssid" in payload and len(payload["ssid"]) > 32:
        raise ActionError("ssid must be at most 32 characters")
    if payload.get("ssid") == "":
        raise ActionError("ssid cannot be empty")
    if "chan" in payload and not str(payload["chan"]).isdigit():
        raise ActionError("channel must be a number (0 = auto)")
    result: dict[str, Any] = {
        "band": label,
        "url": "/boaform/getASPdata/formWlanSetup",
        "changes": changes,
        "payload": payload,
    }
    if not apply:
        result["dry_run"] = True
        result["hint"] = "dry run only; pass --apply to send (backs up config first)"
        return result
    if not changes:
        result["dry_run"] = False
        result["skipped"] = "no changes requested"
        return result
    if backup:
        result["backup"] = str(save_backup(client, label="pre-wifi"))
    resp = client.post_form("formWlanSetup", payload)
    text = resp.text.strip()
    result.update({"applied": True, "status": resp.status, "response": text,
                   "success": text == "success"})
    return result


WIFI_SEC_FORM_FIELDS = [
    "wpaSSID", "security_method", "use1x", "auth_type", "length0", "format0", "key0",
    "wpaAuth", "ciphersuite_t", "ciphersuite_a", "wpa2ciphersuite_t", "wpa2ciphersuite_a",
    "wpa3ciphersuite_a", "pskFormat", "pskValue", "wepKeyLen", "radiusIP", "radiusPort",
    "radiusPass", "wlan_idx",
]

WIFI_SEC_DEFAULTS = {
    "ciphersuite_t": "", "ciphersuite_a": "", "wpa2ciphersuite_t": "", "wpa2ciphersuite_a": "",
    "wpa3ciphersuite_a": "", "key0": "", "wepKeyLen": "1", "length0": "0", "format0": "1",
    "pskFormat": "0", "wpaAuth": "2", "auth_type": "2", "use1x": "0",
    "radiusIP": "0.0.0.0", "radiusPort": "1812", "radiusPass": "",
}


def wifi_security_entries(client: RouterClient, band: str) -> list[dict[str, Any]]:
    b = _norm_band(band)
    _, code = BAND_CODES[b]
    raw = parse_asp(client.asp_text(f"initWlWpa_data_{code}"))
    out = []
    for ssid, val in raw.items():
        if isinstance(val, dict):
            item = {"ssid": ssid}
            item.update(val)
            out.append(item)
    return out


def wifi_set_security(client: RouterClient, band: str, ssid: Optional[str],
                      index: Optional[str], overrides: dict[str, str],
                      apply: bool = False, backup: bool = True,
                      show_secrets: bool = False) -> dict[str, Any]:
    b = _norm_band(band)
    label, code = BAND_CODES[b]
    entries = wifi_security_entries(client, b)
    if not entries:
        raise RouterError(f"initWlWpa_data_{code} returned no SSIDs")
    match = None
    if index is not None:
        match = next((e for e in entries if str(e.get("index")) == str(index)), None)
    elif ssid is not None:
        match = next((e for e in entries if e["ssid"] == ssid), None)
    else:
        match = entries[0]
    if not match:
        opts = ", ".join(f"{e['ssid']}(index={e.get('index')})" for e in entries)
        raise ActionError(f"no such SSID/index on {label}. Available: {opts}")
    payload = dict(WIFI_SEC_DEFAULTS)
    for k in WIFI_SEC_FORM_FIELDS:
        if k in match and k != "wpaSSID":
            payload[k] = str(match[k])
    payload["wpaSSID"] = str(match.get("index", "0"))
    payload["wlan_idx"] = "0" if b == "2g" else "1"
    mapping = {"psk": "pskValue", "security-method": "security_method",
               "security_method": "security_method", "wpa-auth": "wpaAuth",
               "wpaAuth": "wpaAuth", "psk-format": "pskFormat", "pskFormat": "pskFormat",
               "radius-ip": "radiusIP", "radius-port": "radiusPort",
               "radius-pass": "radiusPass"}
    changes: dict[str, list[str]] = {}
    for key, val in overrides.items():
        field = mapping.get(key, key if key in WIFI_SEC_FORM_FIELDS else None)
        if not field:
            raise ActionError("unknown security option '%s'. Valid: %s" % (key, ", ".join(sorted(set(mapping.values())))))
        old = payload.get(field, "")
        if old != val:
            if field in ("pskValue", "radiusPass", "key0"):
                changes[field] = ["***" if old else "", "***" if val else ""]
            else:
                changes[field] = [old, val]
        payload[field] = val
    if payload.get("pskValue") is not None and payload.get("pskFormat", "0") == "0":
        psk = payload.get("pskValue", "")
        if payload.get("security_method") != "0" and psk and not (8 <= len(psk) <= 63):
            raise ActionError("WPA passphrase must be 8-63 characters (or use pskFormat=1 for 64-char hex)")
    result: dict[str, Any] = {
        "band": label, "ssid": match["ssid"], "url": "/boaform/getASPdata/formWlEncrypt",
        "changes": changes,
        "payload": {k: ("***" if k in ("pskValue", "radiusPass") and v and not show_secrets else v)
                    for k, v in payload.items()},
    }
    if not apply:
        result["dry_run"] = True
        result["hint"] = "dry run only; pass --apply to send (backs up config first)"
        return result
    if not changes:
        result["dry_run"] = False
        result["skipped"] = "no changes requested"
        return result
    if backup:
        result["backup"] = str(save_backup(client, label="pre-wifi-security"))
    resp = client.post_form("formWlEncrypt", payload)
    text = resp.text.strip()
    result.update({"applied": True, "status": resp.status, "response": text,
                   "success": text == "success"})
    return result


def lan_show(client: RouterClient) -> dict[str, Any]:
    out: dict[str, Any] = {}
    out["ipv4"] = parse_kv_lines(client.asp_text("init_dhcpmain_page"))
    try:
        out["ipv6"] = parse_asp(client.asp_text("IPv6_LAN_Page_init"))
    except AuthRequired:
        raise
    except Exception as e:
        out["ipv6"] = {"error": str(e)}
    try:
        out["reservations"] = parse_asp(client.asp_text("showMACBaseTable")).get("list", [])
    except AuthRequired:
        raise
    except Exception as e:
        out["reservations"] = {"error": str(e)}
    try:
        out["ra"] = parse_kv_lines(client.asp_text("IPv6_RA_Config_init"))
    except AuthRequired:
        raise
    except Exception as e:
        out["ra"] = {"error": str(e)}
    return out
