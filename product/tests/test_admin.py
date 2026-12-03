import pytest
from django.urls import reverse

from product.models import PartKey

pytestmark = pytest.mark.django_db


class TestProductAdmin:
    def test_changelist_loads(self, admin_client, product):
        response = admin_client.get(reverse("admin:product_product_changelist"))
        assert response.status_code == 200
        assert b"Halde K64" in response.content

    def test_add_page_loads(self, admin_client):
        response = admin_client.get(reverse("admin:product_product_add"))
        assert response.status_code == 200

    def test_change_page_shows_finish_part_and_spec_inlines(self, admin_client, product, make_finish, make_part, make_spec):
        make_finish()
        make_part(key=PartKey.CUP, number=5, title="Straight into the basket.")
        make_spec()
        response = admin_client.get(reverse("admin:product_product_change", args=[product.pk]))
        assert response.status_code == 200
        content = response.content.decode()
        assert "Graphite" in content
        assert "Straight into the basket." in content
        assert "64 mm flat, hardened steel" in content


class TestBrewMethodAdmin:
    def test_changelist_loads(self, admin_client, make_brew_method):
        make_brew_method()
        response = admin_client.get(reverse("admin:product_brewmethod_changelist"))
        assert response.status_code == 200
        assert b"Espresso" in response.content

    def test_search(self, admin_client, make_brew_method):
        make_brew_method(name="Espresso")
        make_brew_method(name="French press", dial_position=1, particle_size=1000)
        response = admin_client.get(reverse("admin:product_brewmethod_changelist"), {"q": "french"})
        assert b"French press" in response.content
        assert b"Espresso" not in response.content