import json
import re

import pytest
from django.urls import reverse
from pytest_django.asserts import assertContains, assertNotContains

from product.models import Product


def ld_json(response):
    match = re.search(r'<script type="application/ld\+json">(.*?)</script>', response.content.decode(), re.S)
    assert match, "No JSON-LD block found"
    return json.loads(match.group(1))


@pytest.fixture
def product(db):
    return Product.objects.create(name="Halde K64", slug="k64", tagline="Single-dose. Flat burr.", summary="A grinder.")


@pytest.mark.django_db
class TestPageMeta:
    @pytest.mark.parametrize("url_name", ["core:home", "core:privacy", "waitlist:pre_order"])
    def test_public_pages_have_canonical_and_social_tags(self, client, url_name):
        url = reverse(url_name)
        response = client.get(url)
        assertContains(response, f'<link rel="canonical" href="http://testserver{url}">')
        assertContains(response, f'<meta property="og:url" content="http://testserver{url}">')
        assertContains(response, '<meta property="og:image" content="http://testserver/static/img/og-k64.png">')
        assertContains(response, '<meta name="twitter:card" content="summary_large_image">')
        assertContains(response, '<meta name="description"', count=1)

    def test_specs_page_has_its_own_title_and_canonical(self, client, product):
        response = client.get(reverse("core:specs"))
        assertContains(response, '<meta property="og:title" content="Specs · Halde K64">')
        assertContains(response, '<link rel="canonical" href="http://testserver/specs/">')

    def test_canonical_ignores_query_strings(self, client):
        response = client.get(reverse("core:home") + "?utm_source=test")
        assertContains(response, '<link rel="canonical" href="http://testserver/">')

    def test_https_behind_a_proxy_gives_https_urls(self, client, settings):
        settings.SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
        # SERVER_PORT matches what the proxy forwards to, so no ":80" ends up in the host
        response = client.get(reverse("core:home"), headers={"x-forwarded-proto": "https"}, SERVER_PORT="443")
        assertContains(response, '<link rel="canonical" href="https://testserver/">')

    def test_favicon_is_linked(self, client):
        response = client.get(reverse("core:home"))
        assertContains(response, 'rel="icon" href="/static/img/favicon.svg"')
        assertContains(response, 'rel="apple-touch-icon"')

    def test_dashboard_is_not_indexed_and_has_no_social_tags(self, client):
        response = client.get(reverse("dashboard:login"))
        assertContains(response, '<meta name="robots" content="noindex, nofollow">')
        assertNotContains(response, 'rel="canonical"')
        assertNotContains(response, "og:image")


@pytest.mark.django_db
class TestStructuredData:
    def test_home_describes_an_item_page_not_a_product(self, client, product):
        data = ld_json(client.get(reverse("core:home")))
        assert data["@context"] == "https://schema.org"
        assert data["@type"] == "ItemPage"
        assert data["url"] == "http://testserver/"
        assert data["about"]["name"] == "Halde K64"
        assert "offers" not in json.dumps(data)

    def test_home_works_without_a_product(self, client):
        data = ld_json(client.get(reverse("core:home")))
        assert "about" not in data

    def test_database_text_cannot_break_out_of_the_script(self, client, product):
        product.tagline = "</script><script>alert(1)</script>"
        product.save()
        response = client.get(reverse("core:home"))
        assertNotContains(response, "</script><script>alert(1)")
        assert ld_json(response)["about"]["description"] == product.tagline


@pytest.mark.django_db
class TestRobotsAndSitemap:
    def test_robots_txt(self, client):
        response = client.get("/robots.txt")
        assert response.status_code == 200
        assert response["Content-Type"].startswith("text/plain")
        body = response.content.decode()
        assert "Disallow: /dashboard/" in body
        assert "Disallow: /admin/" in body
        assert "Sitemap: http://testserver/sitemap.xml" in body

    def test_robots_txt_rejects_post(self, client):
        assert client.post("/robots.txt").status_code == 405

    def test_sitemap_lists_public_pages_only(self, client, product):
        response = client.get("/sitemap.xml")
        assert response.status_code == 200
        body = response.content.decode()
        for path in ["/", "/specs/", "/pre-order/", "/privacy/"]:
            assert f"<loc>http://testserver{path}</loc>" in body
        assert "dashboard" not in body
        assert "admin" not in body

    def test_sitemap_leaves_out_specs_without_a_product(self, client):
        body = client.get("/sitemap.xml").content.decode()
        assert "/specs/" not in body
        assert "<loc>http://testserver/</loc>" in body