import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from product.models import BrewMethod, Product, Spec, SpecGroup

pytestmark = pytest.mark.django_db


class TestSpec:
    def test_str_shows_label_and_value(self, make_spec):
        assert str(make_spec()) == "Burrs: 64 mm flat, hardened steel"

    def test_hidden_from_launch_page_by_default(self, make_spec):
        assert not make_spec().show_on_launch_page

    def test_ordered_by_order_then_label(self, make_spec):
        make_spec(label="Weight", value="[KG]", group=SpecGroup.BUILD, order=2)
        make_spec(label="Burrs", order=0)
        make_spec(label="Adjustment", value="Stepless collar", order=1)
        assert [s.label for s in Spec.objects.all()] == ["Burrs", "Adjustment", "Weight"]

    @pytest.mark.parametrize("value", ["[KG]", "[WATTS] · [RPM]", "[H × W × D mm]"])
    def test_bracketed_value_has_placeholder(self, make_spec, value):
        assert make_spec(value=value).has_placeholder

    @pytest.mark.parametrize("value", ["64 mm flat", "Stepless collar", "[]"])
    def test_real_value_has_no_placeholder(self, make_spec, value):
        assert not make_spec(value=value).has_placeholder

    def test_label_unique_per_product(self, make_spec):
        make_spec()
        with pytest.raises(IntegrityError), transaction.atomic():
            make_spec(value="Something else")

    def test_unknown_group_fails_validation(self, product):
        spec = Spec(product=product, label="Colour", value="Red", group="looks")
        with pytest.raises(ValidationError) as error:
            spec.full_clean()
        assert "group" in error.value.message_dict

    def test_unknown_group_rejected_by_database(self, make_spec):
        with pytest.raises(IntegrityError), transaction.atomic():
            make_spec(group="looks")

    def test_specs_deleted_with_product(self, make_spec, product):
        make_spec()
        product.delete()
        assert Spec.objects.count() == 0


class TestBrewMethod:
    def test_str_is_name(self, make_brew_method):
        assert str(make_brew_method()) == "Espresso"

    def test_ordered_by_order_then_dial_position(self, make_brew_method):
        make_brew_method(name="French press", dial_position=1)
        make_brew_method(name="Turkish", dial_position=0)
        make_brew_method(name="Pour-over", dial_position=0.8)
        assert [m.name for m in BrewMethod.objects.all()] == ["Turkish", "Pour-over", "French press"]

    @pytest.mark.parametrize("position", [0, 0.5, 1])
    def test_dial_position_within_range_is_valid(self, product, position):
        method = BrewMethod(product=product, name="Test", grind_description="Medium", dial_position=position, particle_size=500)
        method.full_clean()

    @pytest.mark.parametrize("position", [-0.01, 1.01, 2])
    def test_dial_position_out_of_range_fails_validation(self, product, position):
        method = BrewMethod(product=product, name="Test", grind_description="Medium", dial_position=position, particle_size=500)
        with pytest.raises(ValidationError) as error:
            method.full_clean()
        assert "dial_position" in error.value.message_dict

    @pytest.mark.parametrize("position", [-0.01, 1.01])
    def test_dial_position_out_of_range_rejected_by_database(self, make_brew_method, position):
        with pytest.raises(IntegrityError), transaction.atomic():
            make_brew_method(dial_position=position)

    def test_particle_size_zero_rejected_by_database(self, make_brew_method):
        with pytest.raises(IntegrityError), transaction.atomic():
            make_brew_method(particle_size=0)

    def test_name_unique_per_product(self, make_brew_method):
        make_brew_method()
        with pytest.raises(IntegrityError), transaction.atomic():
            make_brew_method(dial_position=0.3)

    def test_same_name_allowed_on_another_product(self, make_brew_method):
        make_brew_method()
        other = Product.objects.create(name="K48", slug="k48", tagline="x", summary="x")
        make_brew_method(product=other)
        assert BrewMethod.objects.filter(name="Espresso").count() == 2

    def test_brew_methods_deleted_with_product(self, make_brew_method, product):
        make_brew_method()
        product.delete()
        assert BrewMethod.objects.count() == 0