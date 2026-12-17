"""Sitemap XML for public soft-launch Gadly pages."""

from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from . import gadly_catalog

_GADLY_PAGE_NAMES = (
    "home",
    "gadly_products_en",
    "drose_awakening_privacy",
    "drose_awakening_terms",
    "drose_awakening_contact",
)


class GadlyPageSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.7

    def items(self):
        return _GADLY_PAGE_NAMES

    def location(self, item):
        return reverse(item)


class GadlyProductSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.8

    def items(self):
        return [p["slug"] for p in gadly_catalog._browser_products()]

    def location(self, item):
        return reverse("gadly_product_en", kwargs={"slug": item})


gadly_sitemaps = {
    "pages": GadlyPageSitemap,
    "products": GadlyProductSitemap,
}
