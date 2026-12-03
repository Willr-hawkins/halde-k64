from io import StringIO

import pytest
from django.core.management import call_command

from product.models import BrewMethod, Finish, Part, PartKey, Product, Spec

pytestmark = pytest.mark.django_db


def seed():
    output = StringIO()
    call_command("seed_data", stdout=output)
    return output.getvalue()


def counts():
    return {
        "products": Product.objects.count(),
        "finishes": Finish.objects.count(),
        "parts": Part.objects.count(),
        "specs": Spec.objects.count(),
        "brew_methods": BrewMethod.objects.count(),
    }


class TestSeedData:
    def test_creates_the_k64_content(self):
        seed()
        assert counts() == {"products": 1, "finishes": 3, "parts": 7, "specs": 9, "brew_methods": 6}

    def test_running_twice_does_not_duplicate(self):
        seed()
        first = counts()
        output = seed()
        assert counts() == first
        assert "Created" not in output

    def test_rerun_restores_seeded_values(self):
        seed()
        Product.objects.filter(slug="k64").update(tagline="Changed")
        seed()
        assert Product.objects.get(slug="k64").tagline == "Every particle, accounted for."

    def test_rerun_leaves_extra_rows_alone(self):
        seed()
        product = Product.objects.get(slug="k64")
        Spec.objects.create(product=product, label="Warranty", value="[YEARS]", group="build")
        seed()
        assert Spec.objects.filter(label="Warranty").exists()

    def test_graphite_is_the_only_default(self):
        seed()
        assert list(Finish.objects.filter(is_default=True).values_list("slug", flat=True)) == ["graphite"]

    def test_rerun_works_after_default_changed(self):
        seed()
        Finish.objects.update(is_default=False)
        Finish.objects.filter(slug="bone").update(is_default=True)
        seed()
        assert Finish.objects.get(is_default=True).slug == "graphite"

    def test_finish_values_match_approved_model_test(self):
        seed()
        oxide = Finish.objects.get(slug="oxide")
        assert (oxide.body_colour, oxide.logo_colour) == ("#9E4E2C", "#E9D9C8")
        assert (oxide.metalness, oxide.roughness, oxide.clearcoat) == (0.2, 0.5, 0.25)

    def test_every_part_key_is_seeded_once(self):
        seed()
        assert sorted(Part.objects.values_list("key", flat=True)) == sorted(PartKey.values)

    def test_parts_numbered_one_to_seven_top_to_bottom(self):
        seed()
        assert [(p.number, p.key) for p in Part.objects.all()] == [
            (1, "lid"), (2, "bellows"), (3, "collar"), (4, "upper_burr"),
            (5, "lower_burr"), (6, "body"), (7, "cup"),
        ]

    def test_explode_offsets_match_approved_model_test(self):
        seed()
        assert Part.objects.get(key=PartKey.LID).explode_offset == [0, 3.0, 0]
        assert Part.objects.get(key=PartKey.CUP).explode_offset == [0, 0, 1.2]

    def test_unknown_figures_stay_as_placeholders(self):
        seed()
        assert Spec.objects.get(label="Weight").value == "[KG]"
        assert Spec.objects.get(label="Motor").has_placeholder

    def test_brew_methods_run_fine_to_coarse(self):
        seed()
        methods = list(BrewMethod.objects.all())
        assert [m.name for m in methods][0] == "Turkish"
        assert [m.dial_position for m in methods] == sorted(m.dial_position for m in methods)
        assert [m.particle_size for m in methods] == sorted(m.particle_size for m in methods)

    def test_every_seeded_row_passes_validation(self):
        seed()
        for model in (Product, Finish, Part, Spec, BrewMethod):
            for obj in model.objects.all():
                obj.full_clean()

    def test_reports_success(self):
        assert "Seeded Halde K64." in seed()