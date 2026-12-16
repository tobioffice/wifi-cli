"""Terminal output helpers (tables, key/value, JSON)."""
from __future__ import annotations

import json
import sys
from typing import Any, Iterable

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
CYAN = "\033[36m"


def _color_enabled() -> bool:
    return sys.stdout.isatty()


def color(text: str, code: str) -> str:
    if not _color_enabled():
        return text
    return f"{code}{text}{RESET}"


def print_json(obj: Any) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=False))


def _cell(v: Any) -> str:
    if v is None:
        return ""
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False)
    return str(v).replace("\n", "\\n").replace("\t", " ")


def print_table(rows: Iterable[dict[str, Any]], columns: list[str] | None = None,
                max_width: int | None = None) -> None:
    rows = list(rows)
    if not rows:
        print("(no rows)")
        return
    if columns is None:
        columns = []
        for r in rows:
            for k in r.keys():
                if k not in columns:
                    columns.append(k)
    widths = {c: len(c) for c in columns}
    for r in rows:
        for c in columns:
            widths[c] = min(max(widths[c], len(_cell(r.get(c)))), max_width or 60)
    header = "  ".join(c.ljust(widths[c]) for c in columns)
    print(color(header, BOLD))
    print("  ".join("-" * widths[c] for c in columns))
    for r in rows:
        cells = []
        for c in columns:
            s = _cell(r.get(c))
            if len(s) > widths[c]:
                s = s[: max(0, widths[c] - 1)] + "…"
            cells.append(s.ljust(widths[c]))
        print("  ".join(cells))


def print_kv(d: dict[str, Any], indent: int = 0) -> None:
    pad = " " * indent
    for k, v in d.items():
        if isinstance(v, dict):
            print(f"{pad}{color(str(k), CYAN)}:")
            print_kv(v, indent + 2)
        elif isinstance(v, list) and v and all(isinstance(x, dict) for x in v):
            print(f"{pad}{color(str(k), CYAN)}: [{len(v)} items]")
            print_table(v)
        else:
            print(f"{pad}{color(str(k), CYAN)}: {_cell(v)}")


def print_sections(sections: list[tuple[str, Any]]) -> None:
    for title, value in sections:
        print(color(f"== {title} ==", BOLD))
        if isinstance(value, dict):
            print_kv(value)
        elif isinstance(value, list) and value and all(isinstance(x, dict) for x in value):
            print_table(value)
        else:
            print(value if isinstance(value, str) else _cell(value))
        print()


def eprint(*args: Any, **kwargs: Any) -> None:
    print(*args, file=sys.stderr, **kwargs)
