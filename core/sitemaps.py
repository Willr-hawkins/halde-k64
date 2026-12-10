from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from product.models import Product


class PageSitemap(Sitemap):
    """The public pages. The dashboard, admin and form endpoints are left out on purpose."""

    changefreq = "monthly"

    def items(self):
        pages = ["core:home", "waitlist:pre_order", "core:privacy"]
        # The spec sheet 404s without an active product, so only list it when it exists
        if Product.objects.filter(is_active=True).exists():
            pages.insert(1, "core:specs")
        return pages

    def location(self, item):
        return reverse(item)