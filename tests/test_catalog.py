import re
import unittest
from wifi_cli.catalog import all_actions, load_catalog, pages, resolve_action
from wifi_cli.errors import ActionError


class CatalogTests(unittest.TestCase):
    def test_catalog_integrity(self):
        c = load_catalog()
        ps = c["pages"]
        self.assertGreaterEqual(len(ps), 40)
        ids = [p["id"] for p in ps]
        self.assertEqual(len(ids), len(set(ids)), "duplicate page ids")
        for p in ps:
            self.assertTrue(p.get("control_file"), p["id"])
            aids = [a["id"] for a in p["actions"]]
            self.assertEqual(len(aids), len(set(aids)), f"duplicate action ids in {p['id']}")
            for a in p["actions"]:
                self.assertRegex(a["action"], r"^[A-Za-z0-9_./?=&%-]+$", f"bad target {p['id']}.{a['id']}")
                self.assertIn(a["method"], ("GET", "POST"))
                for f in a.get("fields", []):
                    self.assertRegex(str(f.get("name")), r"^[A-Za-z0-9_.\-\[\]]+$",
                                     f"bad field in {p['id']}.{a['id']}: {f.get('name')!r}")
                    self.assertNotEqual(f.get("name"), "csrfMask")

    def test_known_actions_resolve(self):
        p, a = resolve_action("net_lan.lan_save_ipv4")
        self.assertEqual(p["id"], "net_lan")
        self.assertEqual(a["action"], "boaform/getASPdata/formDhcpd")
        self.assertTrue(any(f["name"] == "uIp" and f.get("required") for f in a["fields"]))
        p, a = resolve_action("mgmt_device.commit_reboot")
        self.assertTrue(a["destructive"])
        p, a = resolve_action("app_nat.virtual_server_add")
        self.assertEqual(a["action"], "boaform/admin/formVrtsrv")

    def test_ambiguous_or_unknown(self):
        with self.assertRaises(ActionError):
            resolve_action("no.such.action")
        with self.assertRaises(ActionError):
            resolve_action("save")  # matches many actions -> ambiguous
        p, a = resolve_action("commit_reboot")  # unique after dedupe
        self.assertTrue(a["destructive"])

    def test_destructive_actions_flagged(self):
        _, reboot = resolve_action("mgmt_device.commit_reboot")
        _, reset = resolve_action("mgmt_device.restore_factory_configuration")
        _, upload = resolve_action("mgmt_device.upload_config")
        _, fw = resolve_action("mgmt_device.firmware_upload")
        for a in (reboot, reset, upload, fw):
            self.assertTrue(a["destructive"], a["id"])
        _, ping = resolve_action("diag_net.ping_test")
        self.assertFalse(ping["destructive"])


if __name__ == "__main__":
    unittest.main()
