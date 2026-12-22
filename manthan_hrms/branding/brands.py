"""Desk brand of this site's own firm, read from the site's backend (owner rule 10-11 Dec 2026: no firm's
name, logo or colours in code, so no site can see another firm's brand).

Source: client_onboarding Firm Branding (brand_name, logo, nav_logo, favicon, primary/primary-dark colour), else
Firm Legal Details legal_name, else Navbar/Website Settings logos. Anything unset (or client_onboarding not
installed) falls back to the neutral Manthan look below.
"""

import frappe

ASSETS = "/assets/manthan_hrms/images/brands"

NEUTRAL = {
	"name": "Manthan",
	"logo": f"{ASSETS}/manthan/logo.svg",
	"nav_logo": f"{ASSETS}/manthan/nav-logo.svg",
	"favicon": f"{ASSETS}/manthan/favicon.ico",
	# primary, primaryDark, secondaryDark
	"shades": ["#30AB84", "#268A6A", "#1E6E55"],
}

# WCAG 1.4.3: Frappe draws white labels on --btn-primary
MIN_TEXT_CONTRAST = 4.5


def _single(doctype):
	"""The single's stored values, {} when its app is not installed on this site."""
	return (frappe.db.get_singles_dict(doctype) or {}) if frappe.db.exists("DocType", doctype) else {}


def get_brand():
	firm = _single("Firm Branding")
	website = _single("Website Settings")
	shades = [c for c in (firm.get("primary_color"), firm.get("primary_dark_color")) if c]
	brand = frappe._dict(
		name=firm.get("brand_name") or _single("Firm Legal Details").get("legal_name") or NEUTRAL["name"],
		logo=firm.get("logo") or website.get("app_logo") or NEUTRAL["logo"],
		nav_logo=firm.get("nav_logo") or _single("Navbar Settings").get("app_logo") or NEUTRAL["nav_logo"],
		favicon=firm.get("favicon") or website.get("favicon") or NEUTRAL["favicon"],
		shades=shades or NEUTRAL["shades"],
	)
	brand.primary = brand.shades[0]
	# first shade dark enough for white text, else the darkest one
	brand.button = next(
		(shade for shade in brand.shades if contrast_with_white(shade) >= MIN_TEXT_CONTRAST), brand.shades[-1]
	)
	return brand


def contrast_with_white(hex_color):
	def channel(value):
		value /= 255
		return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4

	red, green, blue = (channel(int(hex_color[i : i + 2], 16)) for i in (1, 3, 5))
	luminance = 0.2126 * red + 0.7152 * green + 0.0722 * blue
	return 1.05 / (luminance + 0.05)
