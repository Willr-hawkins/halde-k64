import pytest


@pytest.fixture
def staff_user(django_user_model):
    """A staff account for testing the dashboard and other staff-only pages."""
    return django_user_model.objects.create_user(
        username="staff",
        password="test-pass-123",
        is_staff=True,
    )