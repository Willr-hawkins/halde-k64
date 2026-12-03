import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db


class TestWaitlistSignupAdmin:
    def test_changelist_loads(self, admin_client, make_signup):
        make_signup()
        response = admin_client.get(reverse("admin:waitlist_waitlistsignup_changelist"))
        assert response.status_code == 200
        assert b"will@example.com" in response.content

    def test_search_by_email(self, admin_client, make_signup):
        make_signup(email="will@example.com")
        make_signup(email="someone@example.com")
        response = admin_client.get(reverse("admin:waitlist_waitlistsignup_changelist"), {"q": "someone"})
        assert b"someone@example.com" in response.content
        assert b"will@example.com" not in response.content

    def test_filter_by_confirmation_sent(self, admin_client, make_signup):
        make_signup(email="sent@example.com", confirmation_sent=True)
        make_signup(email="pending@example.com")
        response = admin_client.get(reverse("admin:waitlist_waitlistsignup_changelist"), {"confirmation_sent__exact": "0"})
        assert b"pending@example.com" in response.content
        assert b"sent@example.com" not in response.content