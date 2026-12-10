from unittest import mock

import frappe
from frappe.tests.utils import FrappeTestCase

from manthan_hrms.branding import boot
from manthan_hrms.setup import clients


class TestNoDefaultClient(FrappeTestCase):
	def _conf(self, **values):
		return mock.patch.object(frappe.local, "conf", frappe._dict(values))

	def test_unset_site_has_no_client_and_no_brand(self):
		with self._conf():
			self.assertIsNone(clients.get_client())
			self.assertIsNone(boot.get_desk_brand("someone@example.com"))

	def test_setup_refuses_without_client(self):
		with self._conf(), self.assertRaises(frappe.ValidationError):
			clients.get_client(strict=True)

	def test_configured_client_is_used(self):
		with self._conf(manthan_hrms_client="ns-wealth"):
			self.assertEqual(clients.get_client().key, "ns-wealth")
