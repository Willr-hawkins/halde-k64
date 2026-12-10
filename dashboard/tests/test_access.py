import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.urls import reverse
from pytest_django.asserts import assertContains, assertRedirects, assertTemplateUsed

pytestmark = pytest.mark.django_db


def dashboard_urls(signup):
    """Every dashboard page, so new ones can't be added without being access-tested."""
    finish = signup.preferred_finish
    manage = [
        ("get", reverse("dashboard:manage_list", args=["finishes"])),
        ("get", reverse("dashboard:manage_add", args=["finishes"])),
        ("post", reverse("dashboard:manage_add", args=["finishes"])),
        ("get", reverse("dashboard:manage_edit", args=["finishes", finish.pk])),
        ("post", reverse("dashboard:manage_edit", args=["finishes", finish.pk])),
        ("get", reverse("dashboard:manage_delete", args=["finishes", finish.pk])),
        ("post", reverse("dashboard:manage_delete", args=["finishes", finish.pk])),
        ("post", reverse("dashboard:manage_move", args=["finishes", finish.pk, "up"])),
    ]
    return manage + [
        ("get", reverse("dashboard:home")),
        ("get", reverse("dashboard:waitlist")),
        ("get", reverse("dashboard:waitlist_export")),
        ("get", reverse("dashboard:waitlist_remove", args=[signup.pk])),
        ("post", reverse("dashboard:waitlist_remove", args=[signup.pk])),
        ("post", reverse("dashboard:waitlist_resend", args=[signup.pk])),
    ]


@pytest.fixture
def regular_user(django_user_model):
    return django_user_model.objects.create_user(username="visitor", password="test-pass-123")


class TestAccess:
    def test_signed_out_visitors_are_sent_to_login(self, client, make_signup, make_finish):
        signup = make_signup(preferred_finish=make_finish())
        for method, url in dashboard_urls(signup):
            response = getattr(client, method)(url)
            assertRedirects(response, f"{reverse('dashboard:login')}?next={url}", fetch_redirect_response=False)
        signup.refresh_from_db()  # the POST to remove didn't delete anything

    def test_non_staff_are_forbidden(self, client, regular_user, make_signup, make_finish):
        signup = make_signup(preferred_finish=make_finish())
        client.force_login(regular_user)
        for method, url in dashboard_urls(signup):
            assert getattr(client, method)(url).status_code == 403
        signup.refresh_from_db()

    def test_staff_can_see_the_overview(self, client, staff_user):
        client.force_login(staff_user)
        response = client.get(reverse("dashboard:home"))
        assert response.status_code == 200
        assertTemplateUsed(response, "dashboard/home.html")

    def test_dashboard_pages_are_not_indexed(self, client, staff_user):
        client.force_login(staff_user)
        assertContains(client.get(reverse("dashboard:home")), '<meta name="robots" content="noindex, nofollow">')


class TestLogin:
    def test_staff_can_log_in_and_land_on_the_overview(self, client, staff_user):
        response = client.post(reverse("dashboard:login"), {"username": "staff", "password": "test-pass-123"})
        assertRedirects(response, reverse("dashboard:home"))

    def test_goes_back_to_the_page_they_wanted(self, client, staff_user):
        wanted = reverse("dashboard:waitlist")
        response = client.post(
            reverse("dashboard:login"), {"username": "staff", "password": "test-pass-123", "next": wanted}
        )
        assertRedirects(response, wanted)

    def test_wrong_password_shows_an_error(self, client, staff_user):
        response = client.post(reverse("dashboard:login"), {"username": "staff", "password": "nope"})
        assertContains(response, "don&#x27;t match a staff account")
        assertContains(response, 'role="alert"')

    def test_non_staff_cannot_log_in(self, client, regular_user):
        response = client.post(reverse("dashboard:login"), {"username": "visitor", "password": "test-pass-123"})
        assertContains(response, "don&#x27;t match a staff account")
        assert "_auth_user_id" not in client.session

    def test_log_out(self, client, staff_user):
        client.force_login(staff_user)
        response = client.post(reverse("dashboard:logout"))
        assertRedirects(response, reverse("dashboard:login"))
        assert "_auth_user_id" not in client.session

    def test_no_public_registration(self, client):
        assert client.get("/dashboard/register/").status_code == 404


class TestCreateStaffUserCommand:
    def test_creates_a_staff_user_who_is_not_a_superuser(self, django_user_model):
        call_command("create_staff_user", "maya", "--email", "maya@example.com", "--password", "a-long-safe-pass-77")
        user = django_user_model.objects.get(username="maya")
        assert user.is_staff and not user.is_superuser
        assert user.check_password("a-long-safe-pass-77")

    def test_rejects_a_weak_password(self, django_user_model):
        with pytest.raises(CommandError):
            call_command("create_staff_user", "maya", "--password", "123")
        assert not django_user_model.objects.filter(username="maya").exists()

    def test_rejects_an_existing_username(self, staff_user):
        with pytest.raises(CommandError, match="already an account"):
            call_command("create_staff_user", "STAFF", "--password", "a-long-safe-pass-77")