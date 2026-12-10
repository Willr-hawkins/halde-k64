import csv
import io
from datetime import timedelta
from unittest import mock

import pytest
from django.urls import reverse
from django.utils import timezone
from pytest_django.asserts import assertContains, assertNotContains, assertRedirects, assertTemplateUsed

from waitlist.models import WaitlistSignup

pytestmark = pytest.mark.django_db

HTMX = {"HTTP_HX_REQUEST": "true"}


@pytest.fixture
def staff_client(client, staff_user):
    client.force_login(staff_user)
    return client


@pytest.fixture
def signups(make_finish, make_signup):
    bone = make_finish(name="Bone", slug="bone")
    a = make_signup(email="anna@gmail.com", preferred_finish=bone)
    b = make_signup(email="ben@example.com")
    c = make_signup(email="cara@gmail.com")
    # Spread the signup times out so sorting is predictable
    for n, signup in enumerate([a, b, c]):
        WaitlistSignup.objects.filter(pk=signup.pk).update(created_at=timezone.now() - timedelta(days=3 - n))
    return a, b, c


def emails(response):
    return [signup.email for signup in response.context["page"].object_list]


class TestList:
    def test_newest_first_by_default(self, staff_client, signups):
        response = staff_client.get(reverse("dashboard:waitlist"))
        assert emails(response) == ["cara@gmail.com", "ben@example.com", "anna@gmail.com"]

    def test_search(self, staff_client, signups):
        response = staff_client.get(reverse("dashboard:waitlist"), {"q": "GMAIL"})
        assert emails(response) == ["cara@gmail.com", "anna@gmail.com"]
        assertContains(response, "2 OF 3 SIGNUPS MATCH")

    def test_filter_by_finish_and_no_preference(self, staff_client, signups):
        assert emails(staff_client.get(reverse("dashboard:waitlist"), {"finish": "bone"})) == ["anna@gmail.com"]
        assert emails(staff_client.get(reverse("dashboard:waitlist"), {"finish": "none"})) == [
            "cara@gmail.com",
            "ben@example.com",
        ]

    @pytest.mark.parametrize(
        "sort, expected",
        [
            ("oldest", ["anna@gmail.com", "ben@example.com", "cara@gmail.com"]),
            ("email", ["anna@gmail.com", "ben@example.com", "cara@gmail.com"]),
        ],
    )
    def test_sort(self, staff_client, signups, sort, expected):
        assert emails(staff_client.get(reverse("dashboard:waitlist"), {"sort": sort})) == expected

    def test_unknown_sort_falls_back_to_newest(self, staff_client, signups):
        response = staff_client.get(reverse("dashboard:waitlist"), {"sort": "hacker"})
        assert emails(response)[0] == "cara@gmail.com"

    def test_pagination_keeps_the_filters(self, staff_client, make_signup):
        for n in range(30):
            make_signup(email=f"person{n:02}@gmail.com")
        response = staff_client.get(reverse("dashboard:waitlist"), {"q": "gmail"})
        assert len(emails(response)) == 25
        assertContains(response, "PAGE 1 OF 2")
        assertContains(response, "?q=gmail&amp;page=2")
        assert len(emails(staff_client.get(reverse("dashboard:waitlist"), {"q": "gmail", "page": 2}))) == 5

    def test_htmx_gets_only_the_results(self, staff_client, signups):
        response = staff_client.get(reverse("dashboard:waitlist"), {"q": "ben"}, **HTMX)
        assertTemplateUsed(response, "dashboard/partials/waitlist_results.html")
        assertNotContains(response, "<html")
        assertContains(response, 'hx-swap-oob="true"')  # the export link follows the filters

    def test_full_page_has_one_export_link(self, staff_client, signups):
        assertContains(staff_client.get(reverse("dashboard:waitlist")), 'id="waitlist-export"', count=1)

    def test_empty_states(self, staff_client, signups):
        assertContains(staff_client.get(reverse("dashboard:waitlist"), {"q": "nobody"}), "No signups match.")
        WaitlistSignup.objects.all().delete()
        assertContains(staff_client.get(reverse("dashboard:waitlist")), "No one has signed up yet.")

    def test_shows_confirmation_status(self, staff_client, make_signup):
        make_signup(email="sent@example.com", confirmation_sent=True)
        make_signup(email="failed@example.com", confirmation_error="SendGrid down")
        response = staff_client.get(reverse("dashboard:waitlist"))
        assertContains(response, "Sent")
        assertContains(response, "Failed")
        assertContains(response, "Resend<span class=\"sr-only\"> confirmation to failed@example.com")
        assertNotContains(response, "confirmation to sent@example.com")


class TestExport:
    def test_csv_of_the_filtered_list(self, staff_client, signups):
        response = staff_client.get(reverse("dashboard:waitlist_export"), {"q": "gmail", "sort": "email"})
        assert response["Content-Type"].startswith("text/csv")
        assert "attachment;" in response["Content-Disposition"]
        rows = list(csv.reader(io.StringIO(response.content.decode())))
        assert rows[0] == ["Email", "Preferred finish", "Signed up", "Confirmation sent", "Confirmation error"]
        assert [row[0] for row in rows[1:]] == ["anna@gmail.com", "cara@gmail.com"]
        assert rows[1][1] == "Bone"

    def test_cells_cannot_become_spreadsheet_formulas(self, staff_client, make_signup):
        make_signup(email="=cmd@example.com", confirmation_error="=HYPERLINK(1)")
        rows = list(csv.reader(io.StringIO(staff_client.get(reverse("dashboard:waitlist_export")).content.decode())))
        assert rows[1][0] == "'=cmd@example.com"
        assert rows[1][4] == "'=HYPERLINK(1)"


class TestRemove:
    def test_asks_first(self, staff_client, signups):
        anna = signups[0]
        response = staff_client.get(reverse("dashboard:waitlist_remove", args=[anna.pk]))
        assertContains(response, "Remove this signup?")
        assertContains(response, "anna@gmail.com")
        assert WaitlistSignup.objects.filter(pk=anna.pk).exists()

    def test_post_removes_and_confirms(self, staff_client, signups):
        anna = signups[0]
        response = staff_client.post(reverse("dashboard:waitlist_remove", args=[anna.pk]), follow=True)
        assertRedirects(response, reverse("dashboard:waitlist"))
        assertContains(response, "anna@gmail.com has been removed from the waitlist.")
        assert not WaitlistSignup.objects.filter(pk=anna.pk).exists()

    def test_missing_signup_is_a_404(self, staff_client):
        assert staff_client.get(reverse("dashboard:waitlist_remove", args=[999])).status_code == 404


class TestResend:
    def test_htmx_resend_returns_the_updated_row(self, staff_client, make_signup, mailoutbox):
        signup = make_signup(email="failed@example.com", confirmation_error="SendGrid down")
        response = staff_client.post(reverse("dashboard:waitlist_resend", args=[signup.pk]), **HTMX)
        assertTemplateUsed(response, "dashboard/partials/waitlist_row.html")
        assertContains(response, "Sent just now")
        assert len(mailoutbox) == 1
        signup.refresh_from_db()
        assert signup.confirmation_sent and signup.confirmation_error == ""

    def test_failing_again_is_shown(self, staff_client, make_signup):
        signup = make_signup(email="failed@example.com", confirmation_error="SendGrid down")
        with mock.patch("waitlist.emails.EmailMultiAlternatives.send", side_effect=ConnectionError("Still down")):
            response = staff_client.post(reverse("dashboard:waitlist_resend", args=[signup.pk]), **HTMX)
        assertContains(response, "Failed again")
        signup.refresh_from_db()
        assert signup.confirmation_error == "Still down"

    def test_without_javascript_redirects_with_a_message(self, staff_client, make_signup, mailoutbox):
        signup = make_signup(email="failed@example.com", confirmation_error="SendGrid down")
        response = staff_client.post(reverse("dashboard:waitlist_resend", args=[signup.pk]), follow=True)
        assertRedirects(response, reverse("dashboard:waitlist"))
        assertContains(response, "Confirmation sent to failed@example.com.")

    def test_get_is_not_allowed(self, staff_client, make_signup):
        signup = make_signup()
        assert staff_client.get(reverse("dashboard:waitlist_resend", args=[signup.pk])).status_code == 405