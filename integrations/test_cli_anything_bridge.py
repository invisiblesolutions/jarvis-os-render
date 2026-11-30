import unittest
from unittest.mock import patch
import cli_anything_bridge as bridge

class BridgeTest(unittest.TestCase):
    def test_status_without_installs(self):
        with patch.object(bridge.shutil, "which", return_value=None):
            result = bridge.execute("status")
            self.assertTrue(result["ok"])
            self.assertFalse(result["hub_installed"])
            self.assertFalse(any(result["adapters"].values()))

    def test_reject_install(self):
        self.assertFalse(bridge.execute("install", "blender")["ok"])

    def test_reject_unapproved_app(self):
        self.assertFalse(bridge.execute("help", "../../bin/sh")["ok"])

    def test_reject_search_option_and_shell(self):
        for value in ("--help", "x; id", "x\nwhoami"):
            self.assertFalse(bridge.execute("search", value)["ok"])

    def test_missing_adapter(self):
        with patch.object(bridge.shutil, "which", return_value=None):
            self.assertFalse(bridge.execute("help", "blender")["ok"])

if __name__ == "__main__":
    unittest.main()
