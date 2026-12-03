import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from waitlist.models import WaitlistSignup

pytestmark = pytest.mark.django_db


class TestWaitlistSignup:
    def test_str_is_email(self, make_signup):
        assert str(make_signup()) == "will@example.com"

    def test_email_lower_cased_and_trimmed_on_save(self, make_signup):
        signup = make_signup(email="  Will@Example.COM ")
        signup.refresh_from_db()
        assert signup.email == "will@example.com"

    def test_confirmation_defaults(self, make_signup):
        signup = make_signup()
        assert signup.confirmation_sent is False
        assert signup.confirmation_error == ""

    def test_created_at_set_automatically(self, make_signup):
        assert make_signup().created_at is not None

    def test_newest_first(self, make_signup):
        make_signup(email="first@example.com")
        make_signup(email="second@example.com")
        assert [s.email for s in WaitlistSignup.objects.all()] == ["second@example.com", "first@example.com"]

    def test_duplicate_email_rejected(self, make_signup):
        make_signup()
        with pytest.raises(IntegrityError), transaction.atomic():
            make_signup()

    def test_duplicate_email_in_different_case_rejected(self, make_signup):
        make_signup(email="will@example.com")
        with pytest.raises(IntegrityError), transaction.atomic():
            make_signup(email="WILL@Example.com")

    def test_database_rejects_case_duplicate_even_without_save(self, make_signup):
        make_signup(email="will@example.com")
        with pytest.raises(IntegrityError), transaction.atomic():
            WaitlistSignup.objects.bulk_create([WaitlistSignup(email="Will@Example.com", consent=True)])

    def test_case_duplicate_gives_friendly_validation_error(self, make_signup):
        make_signup(email="will@example.com")
        signup = WaitlistSignup(email="Will@Example.com", consent=True)
        with pytest.raises(ValidationError, match="already on the waitlist"):
            signup.full_clean()

    def test_invalid_email_fails_validation(self):
        signup = WaitlistSignup(email="not-an-email", consent=True)
        with pytest.raises(ValidationError) as error:
            signup.full_clean()
        assert "email" in error.value.message_dict

    def test_consent_required_by_database(self, make_signup):
        with pytest.raises(IntegrityError), transaction.atomic():
            make_signup(consent=False)

    def test_preferred_finish_is_optional(self, make_signup):
        assert make_signup().preferred_finish is None

    def test_preferred_finish_can_be_set(self, make_signup, make_finish):
        finish = make_finish()
        signup = make_signup(preferred_finish=finish)
        assert finish.waitlist_signups.get() == signup

    def test_signup_kept_when_finish_deleted(self, make_signup, make_finish):
        finish = make_finish()
        signup = make_signup(preferred_finish=finish)
        finish.delete()
        signup.refresh_from_db()
        assert signup.preferred_finish is None