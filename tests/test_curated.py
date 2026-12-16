import os
import tempfile
import unittest

from wifi_cli.curated import lan_show, parse_kv_lines, wifi_set_basic, wifi_set_security, wifi_show


class FakeClient:
    def __init__(self):
        self.posts = []
        self.responses = {
            "boaform/getASPdata/wlanPageInit_2G": (
                "ctlband=0\nWiFiTest=0\nwlanDisabled=0\nssid=OldNet\nwlHide=0\nband=10\n"
                "mode=0\nwl_access=0\nwl_wmm_func=1\npowerincrease=0\npowersaving=0\n"
                "regdomain_demo=13\nchanwid=2\nchan=0\ntxpower=0\n"
            ),
            "boaform/getASPdata/wlanPageInit_5G": (
                "ctlband=0\nWiFiTest=0\nwlanDisabled=0\nssid=OldNet5\nwlHide=0\nband=10\n"
                "mode=0\nwl_access=0\nwl_wmm_func=1\npowerincrease=0\npowersaving=0\n"
                "regdomain_demo=13\nchanwid=1\nchan=0\ntxpower=0\n"
            ),
            "boaform/getASPdata/initWlWpa_data_2G": (
                "OldNet=index=0&security_method=6&use1x=0&wpaAuth=2&pskFormat=0&"
                "pskValue=SuperSecret1&radiusPort=1812&radiusIP=0.0.0.0&radiusPass=&"
                "ciphersuite_t=1&ciphersuite_a=0&wpa2ciphersuite_t=0&wpa2ciphersuite_a=1&"
                "auth_type=2&length0=0&wepKeyLen=0&format0=1&key0=&\n"
            ),
            "boaform/getASPdata/initWlWpa_data_5G": (
                "OldNet5=index=0&security_method=6&use1x=0&wpaAuth=2&pskFormat=0&"
                "pskValue=SuperSecret2&radiusPort=1812&radiusIP=0.0.0.0&radiusPass=&"
                "ciphersuite_t=1&ciphersuite_a=0&wpa2ciphersuite_t=0&wpa2ciphersuite_a=1&"
                "auth_type=2&length0=0&wepKeyLen=0&format0=1&key0=&\n"
            ),
            "boaform/getASPdata/Wlan_Adv_Data_init_2G": "beaconInterval=100\n",
            "boaform/getASPdata/Wlan_Adv_Data_init_5G": "beaconInterval=100\n",
            "boaform/getASPdata/WPS_Page_init_2G": "localPin=12345670\ndisableWPS=0\n",
            "boaform/getASPdata/WPS_Page_init_5G": "localPin=12345670\ndisableWPS=0\n",
            "boaform/getASPdata/Multi_AP_Page_init_2G": "wl_disable1=1\n",
            "boaform/getASPdata/Multi_AP_Page_init_5G": "wl_disable1=1\n",
            "boaform/getASPdata/wlStatus_parm": (
                "wlan_info[0][0]=ssidname=OldNet&wlan_ssid_attr=LANG_VISIBLE&"
                "encryptState=LANG_ENABLED&channel=5&BSSID=00:11:22:33:44:55&mode=2.4 GHz (B+G+N)&\n"
            ),
            "boaform/getASPdata/init_dhcpmain_page": "uIp=192.168.1.1\nuMask=255.255.255.0\n",
            "boaform/getASPdata/IPv6_LAN_Page_init": "ipv6landnsmode=1\n",
            "boaform/getASPdata/showMACBaseTable": "list[0]=mac=aa:bb:cc:dd:ee:ff&ip=192.168.1.9&\n",
            "boaform/getASPdata/IPv6_RA_Config_init": "radvd_enable=1\n",
        }

    def asp_text(self, endpoint):
        from wifi_cli.client import normalize_endpoint
        key = normalize_endpoint(endpoint).lstrip("/")
        if key not in self.responses:
            raise AssertionError(f"unexpected endpoint {endpoint}")
        return self.responses[key]

    def post_form(self, path, fields, csrf=True):
        self.posts.append((path, fields, csrf))

        class R:
            status = 200
            text = "success"
        return R()

    def export_config_raw(self):
        return b'<Config_Information_File_8671>\n<Value Name="X" Value="1"/>\n</Config_Information_File_8671>\n'


class CuratedTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._old = os.environ.get("WIFI_CLI_STATE_DIR")
        os.environ["WIFI_CLI_STATE_DIR"] = self._tmp.name
        self.client = FakeClient()

    def tearDown(self):
        if self._old is None:
            os.environ.pop("WIFI_CLI_STATE_DIR", None)
        else:
            os.environ["WIFI_CLI_STATE_DIR"] = self._old
        self._tmp.cleanup()

    def test_parse_kv_and_show_redacts_secrets(self):
        self.assertEqual(parse_kv_lines("a=1\nb=2=3\n"), {"a": "1", "b": "2=3"})
        data = wifi_show(self.client)
        self.assertEqual(data["2.4G"]["basic"]["ssid"], "OldNet")
        sec = data["2.4G"]["security"][0]
        self.assertEqual(sec["pskValue"], "***")
        self.assertEqual(data["2.4G"]["wps"]["localPin"], "***")
        # --show-secrets reveals
        data2 = wifi_show(self.client, "2g", show_secrets=True)
        self.assertEqual(data2["2.4G"]["security"][0]["pskValue"], "SuperSecret1")

    def test_wifi_set_basic_dry_run_and_apply(self):
        dry = wifi_set_basic(self.client, "2g", {"ssid": "NewNet", "channel": "6"})
        self.assertTrue(dry["dry_run"])
        self.assertEqual(dry["changes"]["ssid"], ["OldNet", "NewNet"])
        self.assertEqual(dry["changes"]["chan"], ["0", "6"])
        self.assertEqual(dry["payload"]["wlan_idx"], "0")
        self.assertEqual(dry["payload"]["ssid"], "NewNet")
        self.assertEqual(self.client.posts, [])
        res = wifi_set_basic(self.client, "2g", {"ssid": "NewNet"}, apply=True, backup=True)
        self.assertTrue(res["success"])
        self.assertEqual(len(self.client.posts), 1)
        path, fields, csrf = self.client.posts[0]
        self.assertEqual(path, "formWlanSetup")
        self.assertEqual(fields["ssid"], "NewNet")
        self.assertEqual(fields["wlan_idx"], "0")
        self.assertEqual(fields["Band2G5GSupport"], "1")
        self.assertTrue(csrf)
        self.assertTrue(os.path.exists(res["backup"]))
        # 5g uses wlan_idx=1
        res5 = wifi_set_basic(self.client, "5g", {"ssid": "New5"}, apply=True, backup=False)
        self.assertEqual(self.client.posts[-1][1]["wlan_idx"], "1")

    def test_wifi_set_security_masks_secrets_and_merges(self):
        dry = wifi_set_security(self.client, "2g", "OldNet", None, {"pskValue": "NewSecret99"})
        self.assertTrue(dry["dry_run"])
        self.assertEqual(dry["changes"]["pskValue"], ["***", "***"])
        self.assertNotIn("SuperSecret1", repr(dry))
        self.assertNotIn("NewSecret99", repr(dry))
        self.assertEqual(dry["payload"]["pskValue"], "***")
        self.assertEqual(dry["payload"]["wpaSSID"], "0")
        self.assertEqual(dry["payload"]["wlan_idx"], "0")
        self.assertEqual(self.client.posts, [])
        res = wifi_set_security(self.client, "2g", "OldNet", None, {"pskValue": "NewSecret99"},
                                apply=True, backup=False)
        self.assertTrue(res["success"])
        path, fields, csrf = self.client.posts[0]
        self.assertEqual(path, "formWlEncrypt")
        self.assertEqual(fields["pskValue"], "NewSecret99")
        self.assertEqual(fields["security_method"], "6")
        self.assertEqual(fields["wpa2ciphersuite_a"], "1")
        with self.assertRaises(Exception):
            wifi_set_security(self.client, "2g", None, None, {"pskValue": "short"}, apply=True, backup=False)

    def test_lan_show(self):
        data = lan_show(self.client)
        self.assertEqual(data["ipv4"]["uIp"], "192.168.1.1")
        self.assertEqual(data["reservations"][0]["mac"], "aa:bb:cc:dd:ee:ff")
        self.assertEqual(data["ra"]["radvd_enable"], "1")


if __name__ == "__main__":
    unittest.main()
