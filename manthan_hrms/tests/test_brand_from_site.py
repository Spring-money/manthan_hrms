"""The desk brand is the site's own, read from its backend (Firm Branding / Firm Legal Details / Navbar and Website
Settings), never a firm table in code (owner rule 10-11 Dec 2026). Mocks only; no site needed.

	PYTHONPATH=. ~/frappe-bench/env/bin/python -m unittest manthan_hrms.tests.test_brand_from_site
"""

import os
import unittest
from unittest.mock import MagicMock, patch

from manthan_hrms.branding import brands


def fake_db(singles):
	db = MagicMock()
	db.exists.side_effect = lambda _doctype, name: name in singles
	db.get_singles_dict.side_effect = lambda name: singles[name]
	return db


class TestBrandFromSite(unittest.TestCase):
	def brand(self, singles):
		with patch.object(brands.frappe, "db", fake_db(singles)):
			return brands.get_brand()

	def test_firm_branding_values(self):
		brand = self.brand({
			"Firm Branding": {"brand_name": "Acme", "logo": "/files/l.png", "nav_logo": "/files/n.png",
				"favicon": "/files/f.ico", "primary_color": "#1DB390", "primary_dark_color": "#0C7987"},
			"Navbar Settings": {}, "Website Settings": {},
		})
		self.assertEqual((brand.name, brand.logo, brand.nav_logo, brand.favicon), ("Acme", "/files/l.png", "/files/n.png", "/files/f.ico"))
		self.assertEqual((brand.primary, brand.button), ("#1DB390", "#0C7987"))  # first shade too light for white text

	def test_legal_name_and_settings_fallback(self):
		brand = self.brand({
			"Firm Legal Details": {"legal_name": "Acme Pvt Ltd"},
			"Navbar Settings": {"app_logo": "/files/nav.png"}, "Website Settings": {"favicon": "/files/w.ico"},
		})  # client_onboarding not installed: no Firm Branding doctype
		self.assertEqual((brand.name, brand.nav_logo, brand.favicon), ("Acme Pvt Ltd", "/files/nav.png", "/files/w.ico"))

	def test_nothing_set_is_neutral_manthan(self):
		brand = self.brand({"Navbar Settings": {}, "Website Settings": {}})
		self.assertEqual(brand.name, "Manthan")
		self.assertEqual(brand.primary, brands.NEUTRAL["shades"][0])

	def test_no_firm_brand_files_or_names_in_app(self):
		app = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
		self.assertEqual(os.listdir(os.path.join(app, "public", "images", "brands")), ["manthan"])
		source = open(brands.__file__).read().lower()
		for firm in ("prudeno", "nswealth", "ns wealth"):
			self.assertNotIn(firm, source)


if __name__ == "__main__":
	unittest.main()
