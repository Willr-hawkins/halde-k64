import pytest
from django.contrib.auth import get_user_model

from core.models import User


def test_custom_user_model_is_active():
    assert get_user_model() is User


@pytest.mark.django_db
def test_create_user_hashes_password(django_user_model):
    user = django_user_model.objects.create_user(username="will", password="test-pass-123")
    assert user.password != "test-pass-123"
    assert user.check_password("test-pass-123")
    assert not user.is_staff


@pytest.mark.django_db
def test_staff_user_fixture(staff_user):
    assert staff_user.is_staff
    assert not staff_user.is_superuser