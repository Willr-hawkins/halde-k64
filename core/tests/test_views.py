import pytest
from django.urls import reverse
from pytest_django.asserts import assertContains, assertNotContains, assertTemplateUsed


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

    def test_home_page_does_not_load_three(self, client):
        response = client.get(reverse("core:home"))
        assertNotContains(response, "importmap")


class TestThreeCheckPage:
    @pytest.mark.django_db
    def test_loads_with_import_map_in_debug(self, client, settings):
        settings.DEBUG = True
        response = client.get(reverse("core:three_check"))
        assertContains(response, '<script type="importmap">')
        assertContains(response, "vendor/three/build/three.module.js")
        assertContains(response, "data-lab-stage")
        assertContains(response, "js/k64/lab-boot.js")

    def test_hidden_when_debug_off(self, client, settings):
        settings.DEBUG = False
        response = client.get(reverse("core:three_check"))
        assert response.status_code == 404

    @pytest.mark.django_db
    def test_passes_grinder_data_as_json(self, client, settings, make_finish, make_part):
        settings.DEBUG = True
        make_finish(is_default=True)
        make_part()
        response = client.get(reverse("core:three_check"))
        data = response.context["grinder_data"]
        assert [f["slug"] for f in data["finishes"]] == ["graphite"]
        assert [p["key"] for p in data["parts"]] == ["lid"]
        assertContains(response, '<script id="grinder-data" type="application/json">')
        assertContains(response, 'data-finish="graphite"')
        assertContains(response, "data-explode")

    @pytest.mark.django_db
    def test_works_with_no_product(self, client, settings):
        settings.DEBUG = True
        response = client.get(reverse("core:three_check"))
        assert response.context["grinder_data"] == {"finishes": [], "parts": []}
        assertContains(response, "seed_data")