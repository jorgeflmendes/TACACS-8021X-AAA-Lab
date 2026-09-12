import importlib.util
import pathlib
import struct
import unittest


MODULE_PATH = pathlib.Path(__file__).parents[1] / "src" / "tacacs_server" / "tac_plus_lite.py"
SPEC = importlib.util.spec_from_file_location("tac_plus_lite", MODULE_PATH)
tac = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tac)


class CaptureSocket:
    def __init__(self):
        self.payload = b""

    def sendall(self, data):
        self.payload += data


def author_request(user, args, port="", rem_addr="", priv_lvl=15):
    encoded_args = [arg.encode() for arg in args]
    user_b, port_b, rem_addr_b = user.encode(), port.encode(), rem_addr.encode()
    return (
        struct.pack("!BBBBBBBB", 6, priv_lvl, 1, 1, len(user_b), len(port_b), len(rem_addr_b), len(encoded_args))
        + bytes(len(arg) for arg in encoded_args)
        + user_b + port_b + rem_addr_b + b"".join(encoded_args)
    )


class AuthorizationPacketTests(unittest.TestCase):
    def setUp(self):
        self.original_users = tac.USERS
        tac.USERS = {
            "gns3": {"password": "test", "priv": "15", "permit": "all"},
            "readonly": {"password": "test", "priv": "1", "permit": "show"},
        }

    def tearDown(self):
        tac.USERS = self.original_users

    def response_status(self, body):
        sock = CaptureSocket()
        request = (0xC0, tac.T_AUTHOR, 1, 1, 0x01020304, len(body))
        tac.handle_author(sock, request, body, "")
        return sock.payload[12], sock.payload[12:]

    def test_parses_rfc8907_authorization_layout(self):
        body = author_request("gns3", ["service=shell", "cmd=show ip interface"], port="vty0")
        parsed = tac.parse_author_request(body)
        self.assertEqual(parsed["user"], "gns3")
        self.assertEqual(parsed["port"], "vty0")
        self.assertEqual(parsed["args"], ["service=shell", "cmd=show ip interface"])

    def test_allows_permitted_shell_command(self):
        status, response = self.response_status(author_request("readonly", ["service=shell", "cmd=show version"]))
        self.assertEqual(status, tac.A_PASS_ADD)
        self.assertIn(b"priv-lvl=1", response)

    def test_denies_disallowed_shell_command(self):
        status, _ = self.response_status(author_request("readonly", ["service=shell", "cmd=configure terminal"]))
        self.assertEqual(status, tac.A_FAIL)

    def test_rejects_truncated_request(self):
        with self.assertRaises(ValueError):
            tac.parse_author_request(b"\x06\x0f\x01\x01\x04\x00\x00\x01\x0babc")

    def test_rejects_unconfigured_empty_password(self):
        tac.USERS["gns3"]["password"] = ""
        self.assertFalse(tac.valid_credentials("gns3", ""))


if __name__ == "__main__":
    unittest.main()
