"""Per-client pilot configuration (Sprint 8 package).

The same setup code builds every client site; `manthan_hrms_client` in the site's site_config.json
picks the client. A site without it has no client and setup refuses to run (never another firm's name by
default). The desk brand does not come from here: branding/brands.py reads the site's own Firm Branding.

    bench --site nswealth.localhost set-config manthan_hrms_client ns-wealth

Kept free of site-level imports: the branding boot hook reads it on every desk load.
"""

import frappe

MODULE_PROFILE = "Manthan HR Only"

CLIENTS = {
	"prudeno-wealth": {
		"company_name": "Prudeno Wealth",
		"company_abbr": "PW",
		"company_domain": "prudenowealth.example",  # fake domain: no real client data in the pilot
	},
	"ns-wealth": {
		"company_name": "NS Wealth",
		"company_abbr": "NSW",
		"company_domain": "nswealth.example",
	},
}


def get_client_key(strict=False):
	"""The site's client key, or None when site_config has none. strict (setup code): refuse to run
	without one, so a site is never built as some other firm."""
	key = frappe.conf.get("manthan_hrms_client")
	if not key:
		if strict:
			frappe.throw(
				f"Site {frappe.local.site} has no manthan_hrms_client in site_config.json. "
				f"Set it before running setup:\n"
				f"    bench --site {frappe.local.site} set-config manthan_hrms_client <{'|'.join(CLIENTS)}>"
			)
		return None
	if key not in CLIENTS:
		frappe.throw(f"Unknown manthan_hrms_client {key!r} in site_config.json, expected one of: {', '.join(CLIENTS)}")
	return key


def get_client(strict=False):
	key = get_client_key(strict)
	return frappe._dict(CLIENTS[key], key=key) if key else None
