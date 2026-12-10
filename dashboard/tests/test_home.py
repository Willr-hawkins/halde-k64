from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone
from pytest_django.asserts import assertContains

from waitlist.models import WaitlistSignup

pytestmark = pytest.mark.django_db


@pytest.fixture
def staff_client(client, staff_user):
    client.force_login(staff_user)
    return client


class TestOverview:
    def test_counts(self, staff_client, make_signup):
        make_signup(email="new@example.com")
        old = make_signup(email="old@example.com")
        WaitlistSignup.objects.filter(pk=old.pk).update(created_at=timezone.now() - timedelta(days=10))
        make_signup(email="failed@example.com", confirmation_error="SendGrid down")

        response = staff_client.get(reverse("dashboard:home"))
        assert response.context["total"] == 3
        assert response.context["this_week"] == 2
        assert response.context["failed"] == 1
        assertContains(response, "Review and resend")

    def test_finish_breakdown_includes_no_preference(self, staff_client, make_finish, make_signup):
        bone = make_finish(name="Bone", slug="bone")
        make_finish(name="Oxide", slug="oxide")
        make_signup(email="a@example.com", preferred_finish=bone)
        make_signup(email="b@example.com", preferred_finish=bone)
        make_signup(email="c@example.com")
        make_signup(email="d@example.com")

        breakdown = staff_client.get(reverse("dashboard:home")).context["breakdown"]
        assert [(row["name"], row["count"], row["percent"]) for row in breakdown] == [
            ("Bone", 2, 50),
            ("Oxide", 0, 0),
            ("No preference", 2, 50),
        ]

    def test_recent_signups_newest_first(self, staff_client, make_signup):
        for n in range(7):
            make_signup(email=f"person{n}@example.com")
        recent = list(staff_client.get(reverse("dashboard:home")).context["recent"])
        assert len(recent) == 5
        assert recent[0].email == "person6@example.com"

    def test_empty_state(self, staff_client):
        assertContains(staff_client.get(reverse("dashboard:home")), "No one has signed up yet.")

    def test_links_to_the_waitlist(self, staff_client):
        assertContains(staff_client.get(reverse("dashboard:home")), reverse("dashboard:waitlist"))