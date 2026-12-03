from django.urls import reverse
from pytest_django.asserts import assertContains, assertTemplateUsed


class TestHomePage:
    def test_home_page_loads(self, client):
        response = client.get(reverse("core:home"))
        assert response.status_code == 200

    def test_home_page_uses_base_and_partials(self, client):
        response = client.get(reverse("core:home"))
        assertTemplateUsed(response, "core/home.html")
        assertTemplateUsed(response, "base.html")
        assertTemplateUsed(response, "partials/navbar.html")
        assertTemplateUsed(response, "partials/footer.html")

    def test_home_page_has_accessibility_landmarks(self, client):
        response = client.get(reverse("core:home"))
        assertContains(response, 'href="#main"')
        assertContains(response, '<main id="main">')
        assertContains(response, 'aria-label="Main"')

    def test_home_page_has_csrf_meta_tag(self, client):
        response = client.get(reverse("core:home"))
        assertContains(response, '<meta name="csrf-token"')

    def test_footer_states_brand_is_fictional(self, client):
        response = client.get(reverse("core:home"))
        assertContains(response, "A fictional brand")