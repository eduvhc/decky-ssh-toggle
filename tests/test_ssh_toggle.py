import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "py_modules"))

import ssh_toggle  # noqa: E402

IP_OUTPUT = """\
3: wlan0    inet 192.168.1.20/24 brd 192.168.1.255 scope global dynamic noprefixroute wlan0\\       valid_lft 86000sec preferred_lft 86000sec
5: tailscale0    inet 100.64.0.7/32 scope global tailscale0\\       valid_lft forever preferred_lft forever
"""


class ParseAddressesTest(unittest.TestCase):
    def test_reads_interface_and_address(self):
        self.assertEqual(
            ssh_toggle.parse_addresses(IP_OUTPUT),
            [
                ssh_toggle.Address("wlan0", "192.168.1.20"),
                ssh_toggle.Address("tailscale0", "100.64.0.7"),
            ],
        )

    def test_ignores_empty_and_malformed_lines(self):
        self.assertEqual(ssh_toggle.parse_addresses("\nnot an address line\n"), [])


class FirstLineTest(unittest.TestCase):
    def test_uses_first_line(self):
        self.assertEqual(ssh_toggle.first_line("denied\ndetails", "x"), "denied")

    def test_falls_back_when_empty(self):
        self.assertEqual(ssh_toggle.first_line("", "fallback"), "fallback")


class SettingsTest(unittest.TestCase):
    def test_defaults_off_and_round_trips(self):
        with tempfile.TemporaryDirectory() as directory:
            settings = ssh_toggle.Settings(os.path.join(directory, "nested"))
            settings.load()
            self.assertFalse(settings.end_sessions)
            settings.end_sessions = True
            settings.save()
            reloaded = ssh_toggle.Settings(os.path.join(directory, "nested"))
            reloaded.load()
            self.assertTrue(reloaded.end_sessions)

    def test_corrupt_file_reads_as_off(self):
        with tempfile.TemporaryDirectory() as directory:
            with open(os.path.join(directory, "settings.json"), "w") as f:
                f.write("{not json")
            settings = ssh_toggle.Settings(directory)
            settings.load()
            self.assertFalse(settings.end_sessions)


class StatusTest(unittest.TestCase):
    def test_no_service_is_unavailable(self):
        import asyncio

        status = asyncio.run(ssh_toggle.read_status(None))
        self.assertEqual(status.to_dict(), ssh_toggle.ServerStatus().to_dict())


if __name__ == "__main__":
    unittest.main()
