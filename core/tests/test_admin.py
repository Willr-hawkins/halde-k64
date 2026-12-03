import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db


def test_admin_is_branded_halde(admin_client):
    response = admin_client.get(reverse("admin:index"))
    assert b"Halde admin" in response.content


def test_admin_requires_staff_login(client):
    response = client.get(reverse("admin:index"))
    assert response.status_code == 302
    assert "/admin/login/" in response.url