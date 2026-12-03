import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from product.models import Finish, Product

pytestmark = pytest.mark.django_db


class TestProduct:
    def test_str_is_name(self, product):
        assert str(product) == "Halde K64"

    def test_active_by_default(self, product):
        assert product.is_active

    def test_slug_is_unique(self, product):
        with pytest.raises(IntegrityError), transaction.atomic():
            Product.objects.create(name="Copy", slug="k64", tagline="x", summary="x")


class TestFinish:
    def test_str_is_name(self, make_finish):
        assert str(make_finish()) == "Graphite"

    def test_ordered_by_order_then_name(self, make_finish):
        make_finish(name="Oxide", slug="oxide", order=2)
        make_finish(name="Bone", slug="bone", order=1)
        make_finish(name="Graphite", slug="graphite", order=0)
        assert [f.name for f in Finish.objects.all()] == ["Graphite", "Bone", "Oxide"]

    def test_colours_saved_in_upper_case(self, make_finish):
        finish = make_finish(body_colour="#9e4e2c", logo_colour="#e9d9c8")
        finish.refresh_from_db()
        assert finish.body_colour == "#9E4E2C"
        assert finish.logo_colour == "#E9D9C8"

    def test_lower_case_hex_passes_validation(self, product):
        finish = Finish(
            product=product, name="Oxide", slug="oxide", body_colour="#9e4e2c",
            logo_colour="#e9d9c8", metalness=0.2, roughness=0.5, clearcoat=0.25,
        )
        finish.full_clean()

    @pytest.mark.parametrize("bad_colour", ["red", "#12345", "3A3B3E", "#GGGGGG", "#3A3B3E0"])
    def test_invalid_hex_fails_validation(self, product, bad_colour):
        finish = Finish(
            product=product, name="Bad", slug="bad", body_colour=bad_colour,
            logo_colour="#C9C6C0", metalness=0.5, roughness=0.5, clearcoat=0.5,
        )
        with pytest.raises(ValidationError) as error:
            finish.full_clean()
        assert "body_colour" in error.value.message_dict

    def test_invalid_hex_rejected_by_database(self, make_finish):
        with pytest.raises(IntegrityError), transaction.atomic():
            make_finish(body_colour="red")

    @pytest.mark.parametrize("field", ["metalness", "roughness", "clearcoat"])
    def test_material_value_above_one_fails_validation(self, product, field):
        values = {"metalness": 0.5, "roughness": 0.5, "clearcoat": 0.5, field: 1.5}
        finish = Finish(product=product, name="Bad", slug="bad", body_colour="#3A3B3E", logo_colour="#C9C6C0", **values)
        with pytest.raises(ValidationError) as error:
            finish.full_clean()
        assert field in error.value.message_dict

    @pytest.mark.parametrize("field", ["metalness", "roughness", "clearcoat"])
    def test_material_value_out_of_range_rejected_by_database(self, make_finish, field):
        with pytest.raises(IntegrityError), transaction.atomic():
            make_finish(**{field: -0.1})

    def test_slug_unique_per_product(self, make_finish):
        make_finish()
        with pytest.raises(IntegrityError), transaction.atomic():
            make_finish()

    def test_same_slug_allowed_on_another_product(self, make_finish):
        make_finish()
        other = Product.objects.create(name="K48", slug="k48", tagline="x", summary="x")
        make_finish(product=other)
        assert Finish.objects.filter(slug="graphite").count() == 2

    def test_only_one_default_per_product(self, make_finish):
        make_finish(is_default=True)
        with pytest.raises(IntegrityError), transaction.atomic():
            make_finish(name="Bone", slug="bone", is_default=True)

    def test_second_default_gives_friendly_validation_error(self, make_finish, product):
        make_finish(is_default=True)
        finish = Finish(
            product=product, name="Bone", slug="bone", body_colour="#DCD5C8",
            logo_colour="#5A5650", metalness=0, roughness=0.6, clearcoat=0.08, is_default=True,
        )
        with pytest.raises(ValidationError, match="already has a default finish"):
            finish.full_clean()

    def test_many_non_default_finishes_allowed(self, make_finish):
        make_finish(slug="a")
        make_finish(slug="b")
        make_finish(slug="c")
        assert Finish.objects.count() == 3

    def test_default_allowed_on_each_product(self, make_finish):
        make_finish(is_default=True)
        other = Product.objects.create(name="K48", slug="k48", tagline="x", summary="x")
        make_finish(product=other, is_default=True)
        assert Finish.objects.filter(is_default=True).count() == 2

    def test_finishes_deleted_with_product(self, make_finish, product):
        make_finish()
        product.delete()
        assert Finish.objects.count() == 0