"""Low-level HTTP client for the router's BOA web server."""
from __future__ import annotations

import http.client
import json
import os
import re
import socket
import ssl
import time
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Optional

from .errors import ActionError, AuthRequired, RouterError
from .parse import decode_text, normalize_config_export, xor_tecomtec
from .session import Session

USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) wifi-cli/1.0"


@dataclass
class Response:
    status: int
    reason: str
    headers: list[tuple[str, list[str]]] = field(default_factory=list)
    body: bytes = b""
    url: str = ""

    @property
    def text(self) -> str:
        return decode_text(self.body)

    def header(self, name: str, default: str = "") -> str:
        vals = self.header_all(name)
        return vals[0] if vals else default

    def header_all(self, name: str) -> list[str]:
        lname = name.lower()
        out: list[str] = []
        for k, vs in self.headers:
            if k.lower() == lname:
                out.extend(vs)
        return out

    def set_cookies(self) -> dict[str, str]:
        out: dict[str, str] = {}
        for raw in self.header_all("set-cookie"):
            first = raw.split(";", 1)[0]
            if "=" in first:
                k, v = first.split("=", 1)
                out[k.strip()] = v.strip()
        return out

    def looks_like_login(self) -> bool:
        if self.status in (301, 302, 303, 307, 308):
            loc = self.header("location")
            if "login" in loc.lower():
                return True
        text = self.body[:8192].decode("utf-8", "replace")
        if 'action=/boaform/admin/formLogin' in text or 'id="login_form"' in text:
            return True
        return False

    def is_redirect(self) -> bool:
        return self.status in (301, 302, 303, 307, 308)


def parse_host(host: str) -> tuple[str, str, int]:
    """Return (scheme, hostname, port) from a host/IP/URL string."""
    host = (host or "").strip().rstrip("/")
    if "://" not in host:
        host = "http://" + host
    u = urllib.parse.urlsplit(host)
    scheme = u.scheme or "http"
    if scheme not in ("http", "https"):
        raise ActionError(f"unsupported scheme: {scheme}")
    if not u.hostname:
        raise ActionError(f"invalid host: {host!r}")
    port = u.port or (443 if scheme == "https" else 80)
    return scheme, u.hostname, port


def normalize_endpoint(path: str) -> str:
    """Normalize a router path or getASPdata name into an absolute HTTP path."""
    if not path:
        raise ActionError("empty endpoint")
    p = path.strip()
    if p.startswith("http://") or p.startswith("https://"):
        u = urllib.parse.urlsplit(p)
        p = u.path + (("?" + u.query) if u.query else "")
    if not p.startswith("/"):
        if p.startswith("boaform/"):
            p = "/" + p
        elif p.startswith("getASPdata/"):
            p = "/boaform/" + p
        elif p.startswith("admin/"):
            p = "/boaform/" + p
        elif "/" not in p and "." not in p:
            # bare endpoint name, e.g. 'dev_basic_info' or 'FMask'
            p = "/boaform/getASPdata/" + p
        else:
            p = "/" + p
    # Clean up duplicate prefixes/slashes seen in JS quirks (e.g. boaform//boaform/...)
    path_part, sep, query = p.partition("?")
    while "//" in path_part:
        path_part = path_part.replace("//", "/")
    if path_part.startswith("/boaform/boaform/"):
        path_part = "/boaform/" + path_part[len("/boaform/boaform/"):]
    p = path_part + (sep + query if sep else "")
    return p


def build_multipart(fields: Iterable[tuple[str, str]], files: list[tuple[str, str, bytes, str]]) -> tuple[bytes, str]:
    boundary = "----wificli" + os.urandom(12).hex()
    out = bytearray()
    for name, value in fields:
        out += f"--{boundary}\r\n".encode()
        out += f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode()
        out += str(value).encode("utf-8")
        out += b"\r\n"
    for field_name, filename, content, content_type in files:
        out += f"--{boundary}\r\n".encode()
        out += f'Content-Disposition: form-data; name="{field_name}"; filename="{filename}"\r\n'.encode()
        out += f"Content-Type: {content_type or 'application/octet-stream'}\r\n\r\n".encode()
        out += content
        out += b"\r\n"
    out += f"--{boundary}--\r\n".encode()
    return bytes(out), f"multipart/form-data; boundary={boundary}"


def decode_chunked(data: bytes) -> bytes:
    out = bytearray()
    i = 0
    while True:
        j = data.find(b"\r\n", i)
        if j == -1:
            break
        try:
            size = int(data[i:j].split(b";")[0].strip(), 16)
        except ValueError:
            break
        i = j + 2
        if size == 0:
            break
        out += data[i:i + size]
        i += size + 2
    return bytes(out)


class RouterClient:
    def __init__(self, host: Optional[str] = None, session: Optional[Session] = None,
                 timeout: float = 15.0):
        self.session = session or Session.load()
        self.host = host or self.session.host or "192.168.1.1"
        self.scheme, self.hostname, self.port = parse_host(self.host)
        self.timeout = timeout
        self._csrf_cache: tuple[str, float] = ("", 0.0)

    # ---- low-level -----------------------------------------------------
    @property
    def base_url(self) -> str:
        if (self.scheme == "http" and self.port == 80) or (self.scheme == "https" and self.port == 443):
            return f"{self.scheme}://{self.hostname}"
        return f"{self.scheme}://{self.hostname}:{self.port}"

    @property
    def cookie_header(self) -> Optional[str]:
        if not self.session.cookie:
            return None
        return f"sessionid={self.session.cookie}"

    def _connect(self) -> http.client.HTTPConnection:
        if self.scheme == "https":
            return http.client.HTTPSConnection(self.hostname, self.port, timeout=self.timeout,
                                               context=ssl._create_unverified_context())
        return http.client.HTTPConnection(self.hostname, self.port, timeout=self.timeout)

    def request(self, method: str, path: str, data: Optional[bytes] = None,
                headers: Optional[dict[str, str]] = None, *, check_auth: bool = True,
                send_cookie: bool = True) -> Response:
        url = normalize_endpoint(path)
        hdrs = {
            "Host": self.hostname if self.port in (80, 443) else f"{self.hostname}:{self.port}",
            "User-Agent": USER_AGENT,
            "Accept": "*/*",
            "Connection": "close",
        }
        if send_cookie and self.cookie_header:
            hdrs["Cookie"] = self.cookie_header
        if data is not None:
            hdrs["Content-Type"] = "application/x-www-form-urlencoded"
            hdrs["X-Requested-With"] = "XMLHttpRequest"
            hdrs["Origin"] = self.base_url
            hdrs["Referer"] = self.base_url + "/"
            hdrs["Content-Length"] = str(len(data))
        if headers:
            hdrs.update({k: v for k, v in headers.items() if v is not None})
        conn = self._connect()
        try:
            conn.request(method.upper(), url, body=data, headers=hdrs)
            r = conn.getresponse()
            body = r.read()
            hdrs_list: list[tuple[str, list[str]]] = []
            # http.client merges duplicate headers; getheaders() preserves duplicates
            for k, v in r.getheaders():
                hdrs_list.append((k, [v]))
            resp = Response(status=r.status, reason=r.reason, headers=hdrs_list, body=body,
                            url=url)
        except (ConnectionError, socket.timeout, OSError) as e:
            raise RouterError(f"cannot reach router at {self.host}: {e}") from e
        finally:
            conn.close()
        if check_auth and resp.looks_like_login():
            raise AuthRequired(
                "not authenticated (session missing or expired). "
                "Run the router-login skill flow to log in in a browser and capture sessionid, "
                "or use: wifi-cli auth login"
            )
        return resp

    def raw_request(self, method: str, path: str, body: bytes = b"",
                    content_type: str = "application/x-www-form-urlencoded; charset=UTF-8",
                    send_cookie: bool = True) -> Response:
        """HTTP/1.0 request over a raw socket, tolerating HTTP/0.9 style responses.

        BOA serves formMgmConfig (config export) as a body without HTTP headers,
        which curl and http.client reject.
        """
        url = normalize_endpoint(path)
        host_arg = self.hostname if self.port in (80, 443) else f"{self.hostname}:{self.port}"
        lines = [f"{method.upper()} {url} HTTP/1.0", f"Host: {host_arg}",
                 f"User-Agent: {USER_AGENT}", "Accept: */*"]
        if send_cookie and self.cookie_header:
            lines.append(f"Cookie: {self.cookie_header}")
        if method.upper() == "POST":
            lines.append(f"Content-Type: {content_type}")
            lines.append("X-Requested-With: XMLHttpRequest")
            lines.append(f"Referer: {self.base_url}/")
            lines.append(f"Content-Length: {len(body)}")
        lines.append("Connection: close")
        raw = ("\r\n".join(lines) + "\r\n\r\n").encode() + body
        try:
            sock = socket.create_connection((self.hostname, self.port), timeout=self.timeout)
        except OSError as e:
            raise RouterError(f"cannot reach router at {self.host}: {e}") from e
        if self.scheme == "https":
            ctx = ssl._create_unverified_context()
            sock = ctx.wrap_socket(sock, server_hostname=self.hostname)
        try:
            sock.sendall(raw)
            chunks = []
            while True:
                chunk = sock.recv(65536)
                if not chunk:
                    break
                chunks.append(chunk)
        except OSError as e:
            raise RouterError(f"connection error while reading from router: {e}") from e
        finally:
            try:
                sock.close()
            except OSError:
                pass
        data = b"".join(chunks)
        if data.startswith(b"HTTP/"):
            head, _, rest = data.partition(b"\r\n\r\n")
            head_lines = head.split(b"\r\n")
            status_line = head_lines[0].decode("latin-1", "replace")
            parts = status_line.split(" ", 2)
            status = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 200
            reason = parts[2] if len(parts) > 2 else ""
            hdrs: list[tuple[str, list[str]]] = []
            for hl in head_lines[1:]:
                if b":" in hl:
                    k, v = hl.split(b":", 1)
                    hdrs.append((k.decode("latin-1"), [v.decode("latin-1").strip()]))
            chunked = any(k.lower() == "transfer-encoding" and "chunked" in v[0].lower()
                          for k, v in hdrs)
            if chunked:
                rest = decode_chunked(rest)
            return Response(status=status, reason=reason, headers=hdrs, body=rest, url=url)
        # HTTP/0.9 style: the entire payload is the body.
        return Response(status=200, reason="OK (raw)", headers=[], body=data, url=url)

    # ---- helpers -------------------------------------------------------
    def get(self, path: str, params: Optional[dict[str, Any]] = None) -> Response:
        url = normalize_endpoint(path)
        if params:
            qs = urllib.parse.urlencode(params)
            url += ("&" if "?" in url else "?") + qs
        return self.request("GET", url)

    def asp(self, endpoint: str, params: Optional[dict[str, Any]] = None) -> Response:
        return self.get(normalize_endpoint(endpoint), params=params)

    def asp_text(self, endpoint: str) -> str:
        return self.asp(endpoint).text

    def csrf_mask(self, fresh: bool = False) -> str:
        if not fresh and self._csrf_cache[0] and time.time() - self._csrf_cache[1] < 30:
            return self._csrf_cache[0]
        r = self.asp("getASPdata/FMask")
        tok = r.text.strip()
        if not tok or len(tok) > 128 or "<" in tok or " " in tok or "\n" in tok:
            raise RouterError(f"unexpected CSRF FMask response: {tok[:80]!r}")
        self._csrf_cache = (tok, time.time())
        return tok

    def post_form(self, path: str, fields: dict[str, Any] | list[tuple[str, Any]],
                  csrf: bool = True) -> Response:
        items: list[tuple[str, str]] = []
        if isinstance(fields, dict):
            items = [(str(k), "" if v is None else str(v)) for k, v in fields.items()]
        else:
            items = [(str(k), "" if v is None else str(v)) for k, v in fields]
        if csrf:
            items = [("csrfMask", self.csrf_mask(fresh=True))] + [(k, v) for k, v in items if k != "csrfMask"]
        body = urllib.parse.urlencode(items).encode()
        resp = self.request("POST", path, data=body)
        if csrf and resp.text.strip() == "CSRF TOKEN ERROR":
            # token may have rotated since we fetched it; refresh once and retry
            items[0] = ("csrfMask", self.csrf_mask(fresh=True))
            body = urllib.parse.urlencode(items).encode()
            resp = self.request("POST", path, data=body)
        return resp

    def post_multipart(self, path: str, fields: dict[str, Any] | list[tuple[str, Any]],
                       files: list[tuple[str, str, bytes, str]], csrf: bool = True) -> Response:
        items: list[tuple[str, str]] = []
        if isinstance(fields, dict):
            items = [(str(k), "" if v is None else str(v)) for k, v in fields.items()]
        else:
            items = [(str(k), "" if v is None else str(v)) for k, v in fields]
        if csrf:
            items = [("csrfMask", self.csrf_mask(fresh=True))] + [(k, v) for k, v in items if k != "csrfMask"]
        body, ctype = build_multipart(items, files)
        resp = self.request("POST", path, data=body, headers={"Content-Type": ctype})
        if csrf and resp.text.strip() == "CSRF TOKEN ERROR":
            items[0] = ("csrfMask", self.csrf_mask(fresh=True))
            body, ctype = build_multipart(items, files)
            resp = self.request("POST", path, data=body, headers={"Content-Type": ctype})
        return resp

    # ---- auth ----------------------------------------------------------
    def check_auth(self) -> tuple[bool, str]:
        """Return (authenticated, detail) using a harmless GET /.

        On this firmware auth is tracked server-side by client source IP
        (no sessionid cookie is issued): after a browser login on this host,
        plain HTTP requests from the same host are authenticated. Builds that
        issue a sessionid cookie are supported too.
        """
        try:
            r = self.request("GET", "/", check_auth=False)
        except RouterError as e:
            return False, str(e)
        if r.looks_like_login():
            msg = "session expired or rejected (router redirected to login)"
            if not self.session.cookie:
                msg += "; log in via the browser window on this machine"
            return False, msg
        if r.status == 200:
            if self.session.cookie:
                return True, "session accepted (sessionid cookie)"
            return True, "session accepted (source-IP session; no sessionid cookie issued)"
        return False, f"unexpected HTTP {r.status} {r.reason}"

    def login(self, username: str, password: str) -> str:
        """Log in with credentials, capture sessionid cookie and save it.

        Returns the success response text (or 'ok' when only a cookie was returned).
        Raises RouterError with a friendly message on known failures.
        """
        body = urllib.parse.urlencode({"username": username, "password": password}).encode()
        r = self.request("POST", "/boaform/admin/formLogin", data=body, check_auth=False,
                         send_cookie=False)
        text = r.text.strip()
        cookies = r.set_cookies()
        cookie_val = cookies.get("sessionid") or cookies.get("SESSIONID")
        errors = {
            "PW_OR_NAME_FALSE": "wrong username or password",
            "ANOTHER_USER_LOGINED": "another user is already logged in (only one admin session allowed)",
            "ANOTHER_SUSER_LOGINED": "another super-admin user is already logged in",
            "YOU_HAVE_LOGINED": "already logged in (try reusing the existing session)",
            "ADMINISTRATOR_ONLY": "this account is not allowed to log in from this interface",
            "DEFAULT_ERROR": "router reported a login error (DEFAULT_ERROR)",
            "DEFAULT_PASSWD": "router requires changing the default password first: log in via the browser on FT_Login.html",
        }
        for token, msg in errors.items():
            if token in text:
                if token == "LOGINED_ERROR_3" or "LOGINED_ERROR_3" in text:
                    pass
                raise RouterError(msg)
        m = re.search(r"LOGINED_ERROR_3=(\d+)", text)
        if m or "LOGINED_ERROR_3" in text:
            wait = m.group(1) if m else "?"
            raise RouterError(f"too many failed logins; try again in {wait} seconds")
        # Success on this firmware = 302 to "/" (no cookie), or a cookie being set.
        loc = r.header("location")
        if not cookie_val:
            ok_text = text.lower() in ("success", "ok", "login_success", "") or "login successfully" in text.lower() or "login success" in text.lower()
            if not ok_text and not (r.is_redirect() and "login" not in loc.lower()):
                raise RouterError(f"login failed: router replied {text[:120]!r} (HTTP {r.status}, location={loc!r})")
        self.session.cookie = cookie_val or None
        self.session.host = self.host
        self.session.username = username
        self.session.source = "password"
        self.session.saved_at = time.time()
        self.session.save()
        return text or "ok"

    def logout(self) -> Response:
        try:
            return self.post_form("/boaform/admin/formLogout", {})
        finally:
            pass

    # ---- config export / download -------------------------------------
    def export_config_raw(self) -> bytes:
        """Download raw configuration export. Returns plaintext XML bytes.

        Raises AuthRequired if the router returns a login page instead.
        """
        tok = self.csrf_mask(fresh=True)
        body = urllib.parse.urlencode({"csrfMask": tok}).encode()
        r = self.raw_request("POST", "/boaform/getASPdata/formMgmConfig", body=body)
        data = r.body
        if r.is_redirect() and "login" in r.header("location").lower():
            raise AuthRequired("not authenticated (config export redirected to login)")
        if b"<Config" not in data[:4096]:
            probe = normalize_config_export(data)[0]
            if b"<Config" not in probe[:4096]:
                snippet = data[:200].decode("utf-8", "replace")
                if "login" in snippet.lower() or "<html" in snippet.lower():
                    raise AuthRequired("not authenticated (config export returned login page)")
                raise RouterError(f"config export did not look like XML: {snippet!r}")
            data = probe
        xml, _ = normalize_config_export(data)
        return xml

    def download_raw(self, path: str, params: Optional[dict[str, Any]] = None) -> bytes:
        """GET a binary/text download endpoint using raw socket handling."""
        url = normalize_endpoint(path)
        if params:
            qs = urllib.parse.urlencode(params)
            url += ("&" if "?" in url else "?") + qs
        r = self.raw_request("GET", url, body=b"")
        if r.is_redirect() and "login" in r.header("location").lower():
            raise AuthRequired("not authenticated")
        return r.body
