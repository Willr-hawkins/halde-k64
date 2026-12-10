import pytest
from django.test import RequestFactory
from django.views.defaults import server_error
from pytest_django.asserts import assertContains, assertTemplateUsed


@pytest.mark.django_db
class TestNotFound:
    def test_unknown_page_uses_the_custom_404(self, client):
        response = client.get("/no-such-page/")
        assert response.status_code == 404
        assertTemplateUsed(response, "404.html")
        assertContains(response, "Nothing ground here.", status_code=404)

    def test_404_keeps_the_site_navigation_and_is_not_indexed(self, client):
        response = client.get("/no-such-page/")
        assertTemplateUsed(response, "partials/navbar.html")
        assertContains(response, '<meta name="robots" content="noindex">', status_code=404)
        assertContains(response, 'href="/"', status_code=404)

    def test_specs_without_a_product_shows_the_404(self, client):
        response = client.get("/specs/")
        assert response.status_code == 404
        assertTemplateUsed(response, "404.html")


# No django_db mark: any database query here fails the test, proving the
# 500 page still renders when the database is the thing that's broken.
class TestServerError:
    def test_500_page_renders_without_the_database(self):
        response = server_error(RequestFactory().get("/"))
        assert response.status_code == 500
        content = response.content.decode()
        assert "Something jammed on our side." in content
        assert '<meta name="robots" content="noindex">' in content

    def test_500_page_has_no_scripts(self):
        content = server_error(RequestFactory().get("/")).content.decode()
        assert "<script" not in content