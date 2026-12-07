from unittest import mock

import pytest
from django.urls import reverse
from pytest_django.asserts import assertContains, assertNotContains, assertTemplateUsed

from waitlist.models import WaitlistSignup

pytestmark = pytest.mark.django_db

HTMX = {"HTTP_HX_REQUEST": "true"}


@pytest.fixture
def join(client, product, django_capture_on_commit_callbacks):
    """Post a signup through HTMX, running anything queued for after the save (the email)."""

    def _join(htmx=True, **data):
        values = {"email": "will@example.com", "consent": "on", "website": ""}
        values.update(data)
        headers = HTMX if htmx else {}
        with django_capture_on_commit_callbacks(execute=True):
            return client.post(reverse("waitlist:join"), values, **headers)

    return _join


class TestValidSignup:
    def test_saves_and_sends_the_confirmation(self, join, mailoutbox):
        response = join()
        signup = WaitlistSignup.objects.get()
        assert signup.email == "will@example.com"
        assert signup.consent is True
        assertContains(response, "You're on the list.")
        assert len(mailoutbox) == 1
        signup.refresh_from_db()
        assert signup.confirmation_sent is True

    def test_email_is_saved_lower_case(self, join):
        join(email="  Will@Example.COM ")
        assert WaitlistSignup.objects.get().email == "will@example.com"

    def test_preferred_finish_is_saved(self, join, make_finish):
        oxide = make_finish(name="Oxide", slug="oxide")
        join(preferred_finish=oxide.pk)
        assert WaitlistSignup.objects.get().preferred_finish == oxide

    def test_not_sure_yet_saves_no_finish(self, join, make_finish):
        make_finish()
        join(preferred_finish="")
        assert WaitlistSignup.objects.get().preferred_finish is None

    def test_htmx_gets_only_the_signup_block(self, join):
        response = join()
        assertTemplateUsed(response, "waitlist/partials/signup.html")
        assertNotContains(response, "<html")

    def test_without_javascript_gets_the_whole_page(self, join):
        response = join(htmx=False)
        assertTemplateUsed(response, "waitlist/pre_order.html")
        assertContains(response, "You're on the list.")


class TestDuplicates:
    @pytest.mark.parametrize("email", ["will@example.com", "WILL@example.com", " Will@Example.Com "])
    def test_already_on_the_list_in_any_case_is_friendly(self, join, make_signup, mailoutbox, email):
        make_signup(email="will@example.com")
        response = join(email=email)
        assert response.status_code == 200
        assertContains(response, "You're already on the list.")
        assert WaitlistSignup.objects.count() == 1
        assert mailoutbox == []


class TestRejected:
    def test_honeypot_looks_like_success_but_saves_nothing(self, join, mailoutbox):
        response = join(website="https://spam.example")
        assertContains(response, "You're on the list.")
        assert WaitlistSignup.objects.count() == 0
        assert mailoutbox == []

    def test_missing_consent_shows_an_inline_error(self, join):
        response = join(consent="")
        assert response.status_code == 200  # HTMX only swaps 2xx responses
        assertContains(response, "Tick the box so we&#x27;re allowed to email you.")  # error messages are escaped
        assertContains(response, 'aria-describedby="waitlist-consent-error"')
        assert WaitlistSignup.objects.count() == 0

    @pytest.mark.parametrize("email", ["", "not-an-email", "will@"])
    def test_bad_email_shows_an_inline_error_and_keeps_the_input(self, join, email):
        response = join(email=email)
        assertContains(response, 'aria-describedby="waitlist-email-error"')
        assertContains(response, f'value="{email}"')
        assert WaitlistSignup.objects.count() == 0

    def test_get_is_not_allowed(self, client):
        assert client.get(reverse("waitlist:join")).status_code == 405


class TestConfirmationEmail:
    def test_has_plain_text_and_html_versions(self, join, mailoutbox, make_finish):
        oxide = make_finish(name="Oxide", slug="oxide")
        join(preferred_finish=oxide.pk)
        message = mailoutbox[0]
        assert message.to == ["will@example.com"]
        assert message.subject == "You're on the Halde K64 list"
        assert "you'd like Oxide" in message.body
        assert "fictional brand" in message.body
        html, mimetype = message.alternatives[0]
        assert mimetype == "text/html"
        assert "You're on the list." in html

    def test_not_sent_until_the_signup_is_saved(self, client, product, mailoutbox, django_capture_on_commit_callbacks):
        with django_capture_on_commit_callbacks(execute=False) as callbacks:
            client.post(reverse("waitlist:join"), {"email": "will@example.com", "consent": "on"}, **HTMX)
        assert mailoutbox == []
        assert len(callbacks) == 1

    def test_failure_keeps_the_signup_and_records_the_error(self, join, mailoutbox, caplog):
        with mock.patch("waitlist.emails.EmailMultiAlternatives.send", side_effect=ConnectionError("SendGrid down")):
            response = join()
        assertContains(response, "You're on the list.")
        signup = WaitlistSignup.objects.get()
        assert signup.confirmation_sent is False
        assert signup.confirmation_error == "SendGrid down"
        assert "confirmation email failed" in caplog.text


class TestPages:
    def test_pre_order_page(self, client, make_finish):
        make_finish(is_default=True)
        response = client.get(reverse("waitlist:pre_order"))
        assert response.status_code == 200
        assertContains(response, "[SHIP DATE]")
        assertContains(response, "[view-transition-name:k64]")
        assertContains(response, 'name="consent"')
        assertContains(response, "js/waitlist.js")

    def test_launch_page_has_the_signup(self, client, product):
        response = client.get(reverse("core:home"))
        assertTemplateUsed(response, "waitlist/partials/signup.html")
        assertContains(response, reverse("waitlist:join"))

    def test_finish_choices_come_from_the_product(self, client, make_finish):
        make_finish(name="Bone", slug="bone")
        response = client.get(reverse("waitlist:pre_order"))
        assertContains(response, 'data-finish-choice="bone"')
        assertContains(response, "Not sure yet")

    def test_navbar_pre_order_goes_to_the_page(self, client):
        response = client.get(reverse("core:home"))
        assertContains(response, f'href="{reverse("waitlist:pre_order")}"')

    def test_consent_links_to_privacy_and_footer_too(self, client, product):
        response = client.get(reverse("core:home"))
        assertContains(response, reverse("core:privacy"), count=2)

    def test_privacy_page(self, client):
        response = client.get(reverse("core:privacy"))
        assert response.status_code == 200
        assertContains(response, "Halde is a fictional brand.")
        assertContains(response, "How long it's kept")