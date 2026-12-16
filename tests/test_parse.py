import unittest
from wifi_cli.parse import (normalize_config_export, parse_asp, parse_config_xml,
                            parse_nested, xor_tecomtec)
from wifi_cli.session import normalize_cookie
from wifi_cli.client import normalize_endpoint
from wifi_cli.errors import ActionError


class ParseTests(unittest.TestCase):
    def test_parse_asp_amp_and_indexed(self):
        text = (
            "basic_info=devModel=XPON+1GE+1FE+WiFi&stVer=V3.0.00-240926&\n"
            "dhcp_cli[0]=devname=host1&ipAddr=192.168.1.4&\n"
            "dhcp_cli[1]=devname=host2&ipAddr=192.168.1.5&\n"
            "wlan_cli[aa:bb:cc:dd:ee:ff]=rssi=-40&txrate=300&\n"
            "wlan_info[0][0]=ssidname=Test&channel=5&\n"
            "plain=42\n"
        )
        d = parse_asp(text)
        self.assertEqual(d["basic_info"]["stVer"], "V3.0.00-240926")
        self.assertEqual(d["dhcp_cli"][1]["devname"], "host2")
        self.assertEqual(d["dhcp_cli"][1]["index"], "1")
        self.assertEqual(d["wlan_cli"][0]["index"], "aa:bb:cc:dd:ee:ff")
        self.assertEqual(d["wlan_info"][0]["index"], "0][0")
        self.assertEqual(d["plain"], "42")

    def test_parse_nested(self):
        d = parse_nested("basic_info=a=1&b=2&")
        self.assertEqual(d, {"a": "1", "b": "2"})

    def test_config_export_roundtrip(self):
        xml = b'<Config_Information_File_8671>\n<Value Name="LAN_IP_ADDR" Value="192.168.1.1"/>\n</Config_Information_File_8671>'
        enc = xor_tecomtec(xml)
        plain, was = normalize_config_export(enc)
        self.assertTrue(was)
        self.assertEqual(plain, xml)
        self.assertEqual(parse_config_xml(plain)["LAN_IP_ADDR"], "192.168.1.1")

    def test_cookie_normalization(self):
        self.assertEqual(normalize_cookie("sessionid=abc123; Path=/; HttpOnly"), "abc123")
        self.assertEqual(normalize_cookie("Set-Cookie: sessionid=xyz; Path=/"), "xyz")
        self.assertEqual(normalize_cookie("Cookie: foo=1; sessionid=bar"), "bar")
        self.assertEqual(normalize_cookie("baretoken"), "baretoken")
        with self.assertRaises(ActionError):
            normalize_cookie("foo=1; bar=2")

    def test_endpoint_normalization(self):
        self.assertEqual(normalize_endpoint("getASPdata/FMask"), "/boaform/getASPdata/FMask")
        self.assertEqual(normalize_endpoint("FMask"), "/boaform/getASPdata/FMask")
        self.assertEqual(normalize_endpoint("boaform/admin/formLogin"), "/boaform/admin/formLogin")
        self.assertEqual(normalize_endpoint("/login.html"), "/login.html")
        self.assertEqual(normalize_endpoint("login.html"), "/login.html")


if __name__ == "__main__":
    unittest.main()
