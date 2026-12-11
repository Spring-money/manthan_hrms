"""apply_site_branding never writes app_name: Website/System Settings app_name is the platform name ("Manthan by
Spring Money", owner rule 10 Dec 2026), not the firm's. Mocks only; no site needed.

	PYTHONPATH=. ~/frappe-bench/env/bin/python -m unittest manthan_hrms.tests.test_branding_no_app_name
"""

import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from manthan_hrms.branding import boot


class TestApplySiteBranding(unittest.TestCase):
	def test_never_writes_app_name(self):
		brand = SimpleNamespace(name="Acme", logo="/l.png", favicon="/f.ico", nav_logo="/n.png", primary="#111", button="#222")
		website = MagicMock()
		website.get.return_value = None
		db = MagicMock()
		db.get_single_value.return_value = None
		with patch.object(boot, "is_dedicated_site", return_value=True), patch.object(boot, "get_brand", return_value=brand), \
			patch.object(boot, "get_client", return_value=SimpleNamespace(brand="acme")), \
			patch.object(boot.frappe, "get_single", return_value=website), patch.object(boot.frappe, "db", db):
			boot.apply_site_branding()
		written = website.update.call_args[0][0]
		self.assertNotIn("app_name", written)
		self.assertEqual(written["app_logo"], "/l.png")
		for call in db.set_single_value.call_args_list:
			self.assertNotEqual(call.args[1], "app_name")
		db.set_single_value.assert_called_once_with("Navbar Settings", "app_logo", "/n.png")


if __name__ == "__main__":
	unittest.main()
