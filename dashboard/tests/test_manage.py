import pytest
from django.urls import reverse
from pytest_django.asserts import assertContains, assertNotContains, assertRedirects, assertTemplateUsed

from product.models import BrewMethod, Finish, Part, PartKey, Spec, SpecGroup

pytestmark = pytest.mark.django_db

HTMX = {"HTTP_HX_REQUEST": "true"}


@pytest.fixture
def staff_client(client, staff_user):
    client.force_login(staff_user)
    return client


def finish_data(**overrides):
    data = {
        "name": "Sage",
        "body_colour": "#8a9a7b",
        "logo_colour": "#F2EFE8",
        "metalness": "0.3",
        "roughness": "0.5",
        "clearcoat": "0.2",
    }
    data.update(overrides)
    return data


class TestLists:
    @pytest.mark.parametrize("section", ["finishes", "parts", "specs", "brew-methods"])
    def test_each_section_lists_its_items(self, staff_client, section, make_finish, make_part, make_spec, make_brew_method):
        make_finish(name="Bone", slug="bone")
        make_part(title="One press clears the chamber.")
        make_spec(label="Burrs", value="64 mm flat")
        make_brew_method(name="Espresso")
        response = staff_client.get(reverse("dashboard:manage_list", args=[section]))
        assert response.status_code == 200
        assert len(response.context["items"]) == 1

    @pytest.mark.parametrize("section, expected", [
        ("finishes", "Bone"),
        ("parts", "One press clears the chamber."),
        ("specs", "64 mm flat"),
        ("brew-methods", "250 µm"),
    ])
    def test_each_row_shows_its_summary_not_the_edit_form(self, staff_client, section, expected, make_finish, make_part, make_spec, make_brew_method):
        make_finish(name="Bone", slug="bone")
        make_part(title="One press clears the chamber.")
        make_spec(label="Burrs", value="64 mm flat")
        make_brew_method(name="Espresso")
        response = staff_client.get(reverse("dashboard:manage_list", args=[section]))
        assertContains(response, expected)
        assertNotContains(response, "Save changes")

    def test_unknown_section_is_a_404(self, staff_client):
        assert staff_client.get("/dashboard/teapots/").status_code == 404

    def test_overview_links_to_every_section(self, staff_client):
        response = staff_client.get(reverse("dashboard:home"))
        for section in ["finishes", "parts", "specs", "brew-methods"]:
            assertContains(response, reverse("dashboard:manage_list", args=[section]))

    def test_empty_state(self, staff_client, product):
        assertContains(staff_client.get(reverse("dashboard:manage_list", args=["specs"])), "No specs yet.")

    def test_needs_an_active_product(self, staff_client):
        assert staff_client.get(reverse("dashboard:manage_list", args=["specs"])).status_code == 404


class TestFinishes:
    def test_add_a_finish(self, staff_client, make_finish):
        make_finish(name="Graphite", slug="graphite", is_default=True)
        response = staff_client.post(reverse("dashboard:manage_add", args=["finishes"]), finish_data(), follow=True)
        assertRedirects(response, reverse("dashboard:manage_list", args=["finishes"]))
        assertContains(response, "Added Sage.")
        sage = Finish.objects.get(name="Sage")
        assert sage.slug == "sage"
        assert sage.body_colour == "#8A9A7B"  # stored upper case
        assert sage.order == 1  # added at the end
        assert not sage.is_default

    def test_bad_colour_is_shown_accessibly(self, staff_client, product):
        response = staff_client.post(reverse("dashboard:manage_add", args=["finishes"]), finish_data(body_colour="green"))
        assert response.status_code == 200
        assertContains(response, 'role="alert"')
        assertContains(response, 'aria-invalid="true"')
        assertContains(response, 'aria-describedby="body_colour-error body_colour-help"')
        assertContains(response, 'id="body_colour-error"')
        assert not Finish.objects.filter(name="Sage").exists()

    def test_material_values_must_be_0_to_1(self, staff_client, product):
        response = staff_client.post(reverse("dashboard:manage_add", args=["finishes"]), finish_data(roughness="1.5"))
        assertContains(response, 'id="roughness-error"')

    def test_duplicate_name_is_refused(self, staff_client, make_finish):
        make_finish(name="Bone", slug="bone")
        response = staff_client.post(reverse("dashboard:manage_add", args=["finishes"]), finish_data(name="bone"))
        assertContains(response, "There&#x27;s already a finish with this name.")

    def test_making_another_finish_the_default(self, staff_client, make_finish):
        graphite = make_finish(name="Graphite", slug="graphite", is_default=True)
        bone = make_finish(name="Bone", slug="bone")
        staff_client.post(
            reverse("dashboard:manage_edit", args=["finishes", bone.pk]),
            finish_data(name="Bone", make_default="on"),
        )
        graphite.refresh_from_db()
        bone.refresh_from_db()
        assert bone.is_default and not graphite.is_default

    def test_default_finish_has_no_make_default_box(self, staff_client, make_finish):
        graphite = make_finish(name="Graphite", slug="graphite", is_default=True)
        response = staff_client.get(reverse("dashboard:manage_edit", args=["finishes", graphite.pk]))
        assertNotContains(response, 'name="make_default"')
        assertContains(response, "This is the default finish.")

    def test_editing_keeps_the_slug(self, staff_client, make_finish):
        bone = make_finish(name="Bone", slug="bone")
        staff_client.post(reverse("dashboard:manage_edit", args=["finishes", bone.pk]), finish_data(name="Ivory"))
        bone.refresh_from_db()
        assert bone.name == "Ivory" and bone.slug == "bone"

    def test_form_has_a_live_preview(self, staff_client, product):
        response = staff_client.get(reverse("dashboard:manage_add", args=["finishes"]))
        assertContains(response, "data-finish-preview")
        assertContains(response, 'data-colour-picker="body_colour"')
        assertContains(response, 'type="range"')
        assertContains(response, "js/dashboard.js")

    def test_changes_show_on_the_site_straight_away(self, staff_client, client, make_finish):
        bone = make_finish(name="Bone", slug="bone", is_default=True)
        staff_client.post(
            reverse("dashboard:manage_edit", args=["finishes", bone.pk]), finish_data(name="Bone", body_colour="#EEE8DD")
        )
        grinder_data = client.get(reverse("core:home")).context["grinder_data"]
        assert grinder_data["finishes"][0]["body_colour"] == "#EEE8DD"

    def test_delete_asks_first_and_keeps_signups(self, staff_client, make_finish, make_signup):
        make_finish(name="Graphite", slug="graphite", is_default=True)
        bone = make_finish(name="Bone", slug="bone")
        signup = make_signup(preferred_finish=bone)
        url = reverse("dashboard:manage_delete", args=["finishes", bone.pk])
        assertContains(staff_client.get(url), "1 waitlist signup chose this finish.")
        staff_client.post(url)
        assert not Finish.objects.filter(pk=bone.pk).exists()
        signup.refresh_from_db()
        assert signup.preferred_finish is None

    def test_default_finish_cannot_be_deleted(self, staff_client, make_finish):
        graphite = make_finish(name="Graphite", slug="graphite", is_default=True)
        url = reverse("dashboard:manage_delete", args=["finishes", graphite.pk])
        assertContains(staff_client.get(url), "can't be deleted yet")
        staff_client.post(url)
        assert Finish.objects.filter(pk=graphite.pk).exists()


class TestReorder:
    @pytest.fixture
    def three(self, make_spec):
        return [make_spec(label=label, order=n) for n, label in enumerate(["A", "B", "C"])]

    def labels(self):
        return list(Spec.objects.values_list("label", flat=True))

    def test_move_up_and_down(self, staff_client, three):
        a, b, c = three
        staff_client.post(reverse("dashboard:manage_move", args=["specs", c.pk, "up"]))
        assert self.labels() == ["A", "C", "B"]
        staff_client.post(reverse("dashboard:manage_move", args=["specs", a.pk, "down"]))
        assert self.labels() == ["C", "A", "B"]

    def test_moving_past_the_ends_does_nothing(self, staff_client, three):
        a, b, c = three
        staff_client.post(reverse("dashboard:manage_move", args=["specs", a.pk, "up"]))
        staff_client.post(reverse("dashboard:manage_move", args=["specs", c.pk, "down"]))
        assert self.labels() == ["A", "B", "C"]

    def test_renumbers_ties(self, staff_client, make_spec):
        a = make_spec(label="A", order=0)
        make_spec(label="B", order=0)
        staff_client.post(reverse("dashboard:manage_move", args=["specs", a.pk, "down"]))
        assert list(Spec.objects.values_list("label", "order")) == [("B", 0), ("A", 1)]

    def test_htmx_gets_the_list_back_with_focus_and_announcement(self, staff_client, three):
        response = staff_client.post(reverse("dashboard:manage_move", args=["specs", three[2].pk, "up"]), **HTMX)
        assertTemplateUsed(response, "dashboard/manage/partials/items.html")
        assertContains(response, "Moved C: ")
        assertContains(response, 'data-focus data-direction="up"')

    def test_unknown_direction_is_a_404(self, staff_client, three):
        assert staff_client.post(reverse("dashboard:manage_move", args=["specs", three[0].pk, "sideways"])).status_code == 404

    def test_get_is_not_allowed(self, staff_client, three):
        assert staff_client.get(reverse("dashboard:manage_move", args=["specs", three[0].pk, "up"])).status_code == 405


class TestParts:
    def test_edit_title_blurb_and_offsets(self, staff_client, make_part, client):
        lid = make_part(key=PartKey.LID, number=1)
        staff_client.post(
            reverse("dashboard:manage_edit", args=["parts", lid.pk]),
            {
                "number": "1",
                "title": "Lift, press, done.",
                "blurb": "The lid doubles as a bellows.",
                "explode_offset_x": "0",
                "explode_offset_y": "3.5",
                "explode_offset_z": "0",
            },
        )
        lid.refresh_from_db()
        assert lid.title == "Lift, press, done." and lid.explode_offset == [0, 3.5, 0]
        assertContains(client.get(reverse("core:home")), "Lift, press, done.")

    def test_number_must_be_unique(self, staff_client, make_part):
        make_part(key=PartKey.LID, number=1)
        cup = make_part(key=PartKey.CUP, number=7)
        response = staff_client.post(
            reverse("dashboard:manage_edit", args=["parts", cup.pk]),
            {"number": "1", "title": "Cup", "blurb": "x", "explode_offset_x": 0, "explode_offset_y": 0, "explode_offset_z": 0},
        )
        assertContains(response, "Another part of this product already uses this number.")

    def test_parts_cannot_be_added_or_deleted(self, staff_client, make_part):
        lid = make_part(key=PartKey.LID, number=1)
        assert staff_client.get(reverse("dashboard:manage_add", args=["parts"])).status_code == 404
        assert staff_client.post(reverse("dashboard:manage_delete", args=["parts", lid.pk])).status_code == 404
        assertNotContains(staff_client.get(reverse("dashboard:manage_list", args=["parts"])), "Add part")
        assert Part.objects.filter(pk=lid.pk).exists()


class TestSpecs:
    def test_add_edit_and_delete(self, staff_client, product):
        add = reverse("dashboard:manage_add", args=["specs"])
        staff_client.post(add, {"label": "Motor", "value": "[WATTS]", "group": SpecGroup.POWER, "show_on_launch_page": "on"})
        spec = Spec.objects.get(label="Motor")
        assert spec.show_on_launch_page and spec.has_placeholder

        staff_client.post(
            reverse("dashboard:manage_edit", args=["specs", spec.pk]),
            {"label": "Motor", "value": "150 W", "group": SpecGroup.POWER},
        )
        spec.refresh_from_db()
        assert spec.value == "150 W" and not spec.show_on_launch_page

        staff_client.post(reverse("dashboard:manage_delete", args=["specs", spec.pk]))
        assert not Spec.objects.exists()

    def test_duplicate_label_is_refused(self, staff_client, make_spec):
        make_spec(label="Burrs")
        response = staff_client.post(
            reverse("dashboard:manage_add", args=["specs"]), {"label": "Burrs", "value": "x", "group": SpecGroup.GRINDING}
        )
        assertContains(response, "This product already has a spec with this label.")


class TestBrewMethods:
    def test_add_and_validate(self, staff_client, product):
        add = reverse("dashboard:manage_add", args=["brew-methods"])
        response = staff_client.post(
            add, {"name": "Moka pot", "grind_description": "Fine-medium", "dial_position": "1.4", "particle_size": "400"}
        )
        assertContains(response, 'id="dial_position-error"')
        staff_client.post(
            add, {"name": "Moka pot", "grind_description": "Fine-medium", "dial_position": "0.35", "particle_size": "400"}
        )
        assert BrewMethod.objects.get(name="Moka pot").particle_size == 400

    def test_another_products_items_are_not_reachable(self, staff_client, make_brew_method):
        from product.models import Product

        other = Product.objects.create(name="Other", slug="other", tagline="x", summary="x", is_active=False)
        hidden = BrewMethod.objects.create(product=other, name="Hidden", grind_description="x", dial_position=0.5, particle_size=10)
        make_brew_method()
        assert staff_client.get(reverse("dashboard:manage_edit", args=["brew-methods", hidden.pk])).status_code == 404