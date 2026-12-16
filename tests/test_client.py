import http.server
import os
import socketserver
import tempfile
import threading
import unittest
from unittest import mock

from wifi_cli.client import RouterClient, parse_host, build_multipart
from wifi_cli.errors import AuthRequired, RouterError
from wifi_cli.ops import perform_action
from wifi_cli.session import Session


class MockRouter(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"
    calls = []
    authenticated = True
    csrf_counter = 0

    def log_message(self, *args):
        pass

    def _send(self, status, body, headers=None):
        if isinstance(body, str):
            body = body.encode()
        self.send_response(status)
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        MockRouter.calls.append(("GET", self.path, None, self.headers.get("Cookie")))
        if self.path == "/":
            if MockRouter.authenticated:
                self._send(200, "<html>index</html>")
            else:
                self._send(302, "moved", {"Location": "/login.html"})
        elif self.path == "/boaform/getASPdata/FMask":
            MockRouter.csrf_counter += 1
            self._send(200, f"tok{MockRouter.csrf_counter:029d}")
        elif self.path == "/boaform/getASPdata/dev_basic_info":
            if not MockRouter.authenticated:
                self._send(302, "", {"Location": "/login.html"})
            else:
                self._send(200, "basic_info=devModel=Test&stVer=1&\n")
        elif self.path == "/boaform/getASPdata/init_dhcpmain_page":
            self._send(200, "uIp=192.168.1.1\nuMask=255.255.255.0\nuDhcpType=1\n")
        else:
            self._send(404, "no")

    def do_POST(self):
        n = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(n)
        MockRouter.calls.append(("POST", self.path, body, self.headers.get("Cookie")))
        if self.path == "/boaform/admin/formLogin":
            if b"username=admin&password=good" in body:
                self._send(302, "", {"Location": "/", "Set-Cookie": "sessionid=abc123; Path=/"})
            elif b"password=default" in body:
                self._send(200, "DEFAULT_PASSWD")
            elif b"password=another" in body:
                self._send(200, "ANOTHER_USER_LOGINED")
            else:
                self._send(200, "PW_OR_NAME_FALSE")
        elif self.path == "/boaform/getASPdata/FMask":
            self._send(200, "x")
        elif self.path == "/boaform/getASPdata/formDhcpd":
            if b"CSRF TOKEN ERROR" in body or b"csrfMask=stale" in body:
                self._send(200, "CSRF TOKEN ERROR")
            elif b"csrfMask=tok" in body:
                self._send(200, "success")
            else:
                self._send(200, "CSRF TOKEN ERROR")
        elif self.path == "/boaform/getASPdata/formMgmConfig":
            # simulate HTTP/0.9 headerless response
            self.wfile.write(b'<Config_Information_File_8671>\n<Value Name="LAN_IP_ADDR" Value="192.168.1.1"/>\n</Config_Information_File_8671>\n')
        elif self.path == "/boaform/admin/formLogout":
            self._send(200, "success")
        else:
            self._send(404, "no")


class ClientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._state_tmp = tempfile.TemporaryDirectory()
        cls._old_state = os.environ.get("WIFI_CLI_STATE_DIR")
        os.environ["WIFI_CLI_STATE_DIR"] = cls._state_tmp.name
        cls.httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), MockRouter)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        if cls._old_state is None:
            os.environ.pop("WIFI_CLI_STATE_DIR", None)
        else:
            os.environ["WIFI_CLI_STATE_DIR"] = cls._old_state
        cls._state_tmp.cleanup()

    def setUp(self):
        MockRouter.calls.clear()
        MockRouter.authenticated = True
        MockRouter.csrf_counter = 0
        self.session = Session(host=f"127.0.0.1:{self.port}", cookie=None)
        self.client = RouterClient(host=f"127.0.0.1:{self.port}", session=self.session, timeout=5)

    def test_auth_detection_without_cookie(self):
        ok, detail = self.client.check_auth()
        self.assertTrue(ok)
        self.assertIn("source-IP", detail)
        MockRouter.authenticated = False
        ok, detail = self.client.check_auth()
        self.assertFalse(ok)
        with self.assertRaises(AuthRequired):
            self.client.asp("dev_basic_info")

    def test_csrf_injected_and_retried(self):
        data = self.client.asp_text("dev_basic_info")
        self.assertIn("devModel=Test", data)
        # force stale cached token: csrf_mask cached tok...1, server accepts any tok*
        resp = self.client.post_form("formDhcpd", {"uIp": "192.168.1.1"})
        self.assertEqual(resp.text.strip(), "success")
        post = [c for c in MockRouter.calls if c[0] == "POST" and c[1].endswith("formDhcpd")][0]
        self.assertIn(b"csrfMask=tok", post[2])
        self.assertIn(b"uIp=192.168.1.1", post[2])

    def test_login_cookie_and_errors(self):
        resp = self.client.login("admin", "good")
        self.assertEqual(self.session.cookie, "abc123")
        self.assertIn("POST /boaform/admin/formLogin", [f"{c[0]} {c[1]}" for c in MockRouter.calls])
        self.session.cookie = None
        with self.assertRaises(RouterError) as ctx:
            self.client.login("admin", "bad")
        self.assertIn("wrong username", str(ctx.exception))
        with self.assertRaises(RouterError) as ctx:
            self.client.login("admin", "default")
        self.assertIn("default password", str(ctx.exception))
        with self.assertRaises(RouterError) as ctx:
            self.client.login("admin", "another")
        self.assertIn("another user", str(ctx.exception))

    def test_export_config_raw_headerless(self):
        xml = self.client.export_config_raw()
        self.assertTrue(xml.startswith(b"<Config_Information_File_8671>"))
        self.assertIn(b"LAN_IP_ADDR", xml)

    def test_apply_action_dry_run_and_apply_with_merge(self):
        page = {"id": "net_lan", "title": "LAN"}
        action = {"id": "lan_save_ipv4", "title": "IPv4", "action": "boaform/getASPdata/formDhcpd",
                  "method": "POST", "destructive": False, "fields": [
                      {"name": "uIp", "type": "text", "required": True},
                      {"name": "uMask", "type": "text"},
                      {"name": "uDhcpType", "type": "text"},
                      {"name": "dhcpRangeEnd", "type": "text"}]}
        dry = perform_action(self.client, page, action, {"dhcpRangeEnd": "192.168.1.200"},
                             apply=False, merge_sources=["init_dhcpmain_page"])
        self.assertTrue(dry["dry_run"])
        self.assertEqual(dry["fields"]["uIp"], "192.168.1.1")
        self.assertEqual(dry["fields"]["dhcpRangeEnd"], "192.168.1.200")
        self.assertFalse(any(c[0] == "POST" and "formDhcpd" in c[1] for c in MockRouter.calls))
        res = perform_action(self.client, page, action, {"dhcpRangeEnd": "192.168.1.200"},
                             apply=True, backup=False, merge_sources=["init_dhcpmain_page"])
        self.assertTrue(res["success"])
        # destructive gate
        dest = dict(action, destructive=True)
        with self.assertRaises(Exception):
            perform_action(self.client, page, dest, {}, apply=True, backup=False)


if __name__ == "__main__":
    unittest.main()
