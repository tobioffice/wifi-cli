"""Parsers for the router's ASP/key-value responses and config export."""
from __future__ import annotations

import json
import re
from typing import Any

_INDEX_RE = re.compile(r"^([^\[]+)((?:\[[^\]]*\])+)$")
_BRACKET_RE = re.compile(r"\[([^\]]*)\]")


def decode_text(data: bytes) -> str:
    if isinstance(data, str):
        return data
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("latin-1", errors="replace")


def _split_kv(text: str) -> dict[str, str]:
    """Parse 'a=1&b=2&' (ampersand separated) preserving order/duplicates loosely."""
    out: dict[str, str] = {}
    for part in text.split("&"):
        if not part:
            continue
        if "=" in part:
            k, v = part.split("=", 1)
            out[k.strip()] = v
        else:
            out[part.strip()] = ""
    return out


def _is_amp_kv(value: str) -> bool:
    return "&" in value and "=" in value


def parse_asp(text: str) -> dict[str, Any]:
    """Parse the router's line-oriented ASP data.

    Formats seen live:
      key=value
      key=sub1=v1&sub2=v2&
      name[idx]=sub=v&...&        -> list under 'name' with 'index': idx
      name[i][j]=...              -> list under 'name' with 'index': 'i][j'
    """
    result: dict[str, Any] = {}
    buckets: dict[str, list[dict[str, str]]] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        m = _INDEX_RE.match(key)
        if m:
            base = m.group(1).strip()
            idx = "][".join(_BRACKET_RE.findall(m.group(2)))
            if _is_amp_kv(value):
                item: dict[str, str] = {"index": idx}
                item.update(_split_kv(value))
            else:
                item = {"index": idx, "value": value}
            buckets.setdefault(base, []).append(item)
            continue
        if _is_amp_kv(value):
            result[key] = _split_kv(value)
        else:
            result[key] = value
    for base, items in buckets.items():
        result[base] = items
    return result


def parse_asp_flat(text: str) -> list[tuple[str, str]]:
    """Flat (key, value) pairs from line-oriented data; nested & pairs are expanded."""
    out: list[tuple[str, str]] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        if _is_amp_kv(value):
            for k, v in _split_kv(value).items():
                out.append((f"{key}.{k}", v))
        else:
            out.append((key, value))
    return out


def parse_nested(text: str) -> dict[str, Any]:
    """Parse a single-key ASP payload into a flat dict.

    'basic_info=devId=..&devModel=..&' -> {'devId': '..', 'devModel': '..'}
    plain 'a=1&b=2' also works.
    """
    text = text.strip()
    if not text:
        return {}
    if "&" in text and "=" in text:
        # A single top-level key whose value is an & list, e.g. basic_info=devId=..&..
        if "\n" not in text and text.count("=") >= 2:
            first_key, first_val = text.split("=", 1)
            if "&" in first_val and "=" in first_val and "&" not in first_key:
                return _split_kv(first_val)
        return _split_kv(text)
    out: dict[str, str] = {}
    for line in text.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v
    return out


def parse_json_or_asp(text: str) -> Any:
    text = text.strip()
    if text[:1] in "[{":
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass
    return parse_asp(text)


def xor_tecomtec(data: bytes) -> bytes:
    key = b"tecomtec"
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))


def normalize_config_export(data: bytes) -> tuple[bytes, bool]:
    """Return (plaintext_xml, was_xor_encrypted).

    Some BOA builds export plaintext XML, others XOR it with 'tecomtec'.
    """
    data = data.lstrip(b"\r\n\x00\xef\xbb\xbf")
    if data.startswith(b"<"):
        return data, False
    dec = xor_tecomtec(data)
    dec2 = dec.lstrip(b"\r\n\xef\xbb\xbf")
    if dec2.startswith(b"<"):
        return dec2, True
    # Maybe HTTP headers slipped in; look for an XML declaration/root
    idx = data.find(b"<Config")
    if idx != -1:
        return data[idx:], False
    idx2 = dec.find(b"<Config")
    if idx2 != -1:
        return dec[idx2:], True
    return data, False


_VALUE_RE = re.compile(rb'<Value\s+Name="([^"]*)"\s+Value="([^"]*)"\s*/>')


def parse_config_xml(data: bytes) -> dict[str, str]:
    """Parse <Value Name=".." Value=".."/> entries from an exported config."""
    out: dict[str, str] = {}
    for k, v in _VALUE_RE.findall(data):
        try:
            key = k.decode("utf-8", "replace")
            val = v.decode("utf-8", "replace")
        except Exception:
            continue
        out[key] = val
    return out


def parse_config_tuples(data: bytes) -> list[tuple[str, str]]:
    return [(k.decode("utf-8", "replace"), v.decode("utf-8", "replace"))
            for k, v in _VALUE_RE.findall(data)]
