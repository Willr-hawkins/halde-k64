import pytest
from django.urls import reverse
from pytest_django.asserts import assertContains, assertNotContains, assertTemplateUsed


@pytest.mark.django_db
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
        assertTemplateUsed(response, "partials/grinder_poster.html")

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

    def test_three_is_never_loaded_eagerly(self, client):
        response = client.get(reverse("core:home"))
        content = response.content.decode()
        # Three.js is only mentioned inside the import map, never as a <script src>
        assert 'src="/static/vendor/three' not in content
        assertContains(response, "js/k64/hero-boot.js")
        assertNotContains(response, "js/k64/hero.js")

    def test_works_with_no_product(self, client):
        response = client.get(reverse("core:home"))
        assert response.context["grinder_data"] == {"finishes": [], "parts": []}
        assertContains(response, "Every particle, accounted for.")
        assertNotContains(response, "data-finish-swatch")


@pytest.mark.django_db
class TestHomeHero:
    @pytest.fixture
    def finishes(self, make_finish):
        make_finish(name="Graphite", slug="graphite", is_default=True, order=0)
        make_finish(name="Bone", slug="bone", body_colour="#DCD5C8", order=1)

    def test_copy_comes_from_the_product(self, client, product, finishes):
        response = client.get(reverse("core:home"))
        assertContains(response, product.tagline)
        assertContains(response, product.summary)

    def test_a_swatch_per_finish_with_default_pressed(self, client, finishes):
        response = client.get(reverse("core:home"))
        assertContains(response, 'data-finish-swatch="graphite" aria-pressed="true"')
        assertContains(response, 'data-finish-swatch="bone" aria-pressed="false"')
        assertContains(response, 'aria-label="Bone finish"')

    def test_poster_painted_in_the_default_finish(self, client, finishes):
        response = client.get(reverse("core:home"))
        assertContains(response, 'fill="#3A3B3E" data-poster-body')

    def test_grinder_data_for_the_3d_model(self, client, finishes):
        response = client.get(reverse("core:home"))
        assert [f["slug"] for f in response.context["grinder_data"]["finishes"]] == ["graphite", "bone"]
        assertContains(response, '<script id="grinder-data" type="application/json">')

    def test_backdrop_k64_is_hidden_from_screen_readers(self, client, finishes):
        response = client.get(reverse("core:home"))
        assertContains(response, '<p aria-hidden="true" class="hero-k64')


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


@pytest.mark.django_db
class TestInsideSection:
    @pytest.fixture
    def parts(self, make_part, make_finish):
        from product.models import PartKey

        make_finish(is_default=True)
        make_part(key=PartKey.LID, number=1, title="One press clears the chamber.", order=0)
        make_part(key=PartKey.CUP, number=7, title="Straight into the basket.", order=6)

    def test_a_card_per_part_in_order(self, client, parts):
        response = client.get(reverse("core:home"))
        content = response.content.decode()
        assert content.index('data-part-card="lid"') < content.index('data-part-card="cup"')
        assertContains(response, "01 · BELLOWS LID")
        assertContains(response, "Straight into the basket.")

    def test_pins_are_hidden_from_screen_readers(self, client, parts):
        response = client.get(reverse("core:home"))
        assertContains(response, '<div data-pin="lid" aria-hidden="true"')

    def test_static_illustration_and_lazy_3d(self, client, parts):
        response = client.get(reverse("core:home"))
        assertTemplateUsed(response, "partials/grinder_exploded.html")
        assertContains(response, "js/k64/inside-boot.js")
        assertNotContains(response, "js/k64/inside.js")

    def test_no_cards_without_a_product(self, client):
        response = client.get(reverse("core:home"))
        assertNotContains(response, "data-part-card")




@pytest.mark.django_db
class TestGrindSection:
    @pytest.fixture
    def methods(self, make_brew_method):
        make_brew_method(name="Turkish", grind_description="Powder-fine", dial_position=0.0, particle_size=100, order=0)
        make_brew_method(name="Espresso", grind_description="Fine", dial_position=0.2, particle_size=250, order=1)
        make_brew_method(name="French press", grind_description="Coarse", dial_position=1.0, particle_size=1000, order=2)

    def test_a_button_per_method_with_its_data(self, client, methods):
        response = client.get(reverse("core:home"))
        assertContains(response, 'data-method="', count=3)
        assertContains(response, 'data-position="1.000"')
        assertContains(response, 'data-size="1000"')

    def test_starts_on_espresso(self, client, methods):
        response = client.get(reverse("core:home"))
        assert response.context["default_method"].name == "Espresso"
        content = response.content.decode()
        espresso = content[content.index('data-name="Espresso"'):]
        assert espresso.index('aria-pressed="true"') < espresso.index("</button>")

    def test_dial_is_an_accessible_slider(self, client, methods):
        response = client.get(reverse("core:home"))
        assertContains(response, 'role="slider"')
        assertContains(response, 'aria-valuenow="20"')
        assertContains(response, 'aria-valuetext="Espresso, fine"')
        assertContains(response, "js/k64/grind.js")

    def test_no_dial_without_methods(self, client):
        response = client.get(reverse("core:home"))
        assertNotContains(response, 'role="slider"')


@pytest.mark.django_db
class TestSpecs:
    @pytest.fixture
    def specs(self, make_spec):
        from product.models import SpecGroup

        make_spec(label="Weight", value="[KG]", group=SpecGroup.BUILD, show_on_launch_page=True, order=2)
        make_spec(label="Burrs", value="64 mm flat", group=SpecGroup.GRINDING, show_on_launch_page=True, order=0)
        make_spec(label="Power supply", value="[VOLTAGE]", group=SpecGroup.POWER, show_on_launch_page=False, order=1)

    def test_launch_page_shows_only_marked_specs(self, client, specs):
        response = client.get(reverse("core:home"))
        assertContains(response, "BURRS")
        assertContains(response, "WEIGHT")
        assertNotContains(response, "POWER SUPPLY")
        assertContains(response, reverse("core:specs"))

    def test_specs_page_shows_every_spec_grouped_in_heading_order(self, client, specs):
        response = client.get(reverse("core:specs"))
        assert response.status_code == 200
        assertTemplateUsed(response, "core/specs.html")
        groups = [group["name"] for group in response.context["spec_groups"]]
        assert groups == ["Grinding", "Power", "Build"]
        assertContains(response, "POWER SUPPLY")

    def test_placeholders_are_muted(self, client, specs):
        response = client.get(reverse("core:specs"))
        assertContains(response, '<dd class="text-spec text-muted">[KG]</dd>', html=False)
        assertContains(response, '<dd class="text-spec">64 mm flat</dd>', html=False)

    def test_specs_page_404s_without_a_product(self, client):
        response = client.get(reverse("core:specs"))
        assert response.status_code == 404


@pytest.mark.django_db
class TestViewTransitions:
    def test_grinder_is_named_on_both_pages(self, client, make_finish):
        make_finish(is_default=True)
        home = client.get(reverse("core:home"))
        specs = client.get(reverse("core:specs"))
        assertContains(home, "[view-transition-name:k64]")
        assertContains(specs, "[view-transition-name:k64]")
        assertTemplateUsed(specs, "partials/grinder_poster.html")

    def test_specs_page_loads_the_3d_grinder(self, client, make_finish):
        make_finish(is_default=True)
        response = client.get(reverse("core:specs"))
        assertTemplateUsed(response, "partials/three_importmap.html")
        assertContains(response, 'id="grinder-data"')
        assertContains(response, "js/k64/hero-boot.js")
        assertContains(response, "data-no-rise")

    def test_back_link_returns_to_the_specs_section(self, client, make_finish):
        make_finish(is_default=True)
        response = client.get(reverse("core:specs"))
        assertContains(response, f'href="{reverse("core:home")}#specs"')

    def test_transitions_script_loads_in_the_head(self, client):
        response = client.get(reverse("core:home"))
        content = response.content.decode()
        assert content.index("js/transitions.js") < content.index("</head>")