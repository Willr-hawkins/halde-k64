import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from product.models import Part, PartKey, Product

pytestmark = pytest.mark.django_db


class TestPart:
    def test_str_shows_padded_number_and_title(self, make_part):
        assert str(make_part()) == "01 One press clears the chamber."

    def test_key_display_label(self, make_part):
        assert make_part(key=PartKey.UPPER_BURR).get_key_display() == "Upper burr"

    def test_seven_known_keys(self):
        assert PartKey.values == ["lid", "bellows", "collar", "upper_burr", "lower_burr", "body", "cup"]

    def test_ordered_by_order_then_number(self, make_part):
        make_part(key=PartKey.CUP, number=5, order=2)
        make_part(key=PartKey.LID, number=1, order=0)
        make_part(key=PartKey.COLLAR, number=2, order=1)
        assert [p.key for p in Part.objects.all()] == ["lid", "collar", "cup"]

    def test_explode_offset_defaults_to_zero(self, make_part):
        assert make_part().explode_offset == [0, 0, 0]

    def test_explode_offset_as_list(self, make_part):
        part = make_part(explode_offset_x=0, explode_offset_y=2.5, explode_offset_z=-1.2)
        assert part.explode_offset == [0, 2.5, -1.2]

    def test_unknown_key_fails_validation(self, product):
        part = Part(product=product, key="handle", number=1, title="x", blurb="x")
        with pytest.raises(ValidationError) as error:
            part.full_clean()
        assert "key" in error.value.message_dict

    def test_unknown_key_rejected_by_database(self, make_part):
        with pytest.raises(IntegrityError), transaction.atomic():
            make_part(key="handle")

    def test_key_unique_per_product(self, make_part):
        make_part()
        with pytest.raises(IntegrityError), transaction.atomic():
            make_part(number=2)

    def test_number_unique_per_product(self, make_part):
        make_part()
        with pytest.raises(IntegrityError), transaction.atomic():
            make_part(key=PartKey.BELLOWS)

    def test_duplicate_key_gives_friendly_validation_error(self, make_part, product):
        make_part()
        part = Part(product=product, key=PartKey.LID, number=2, title="x", blurb="x")
        with pytest.raises(ValidationError, match="already has this part"):
            part.full_clean()

    def test_same_key_and_number_allowed_on_another_product(self, make_part):
        make_part()
        other = Product.objects.create(name="K48", slug="k48", tagline="x", summary="x")
        make_part(product=other)
        assert Part.objects.filter(key=PartKey.LID).count() == 2

    def test_number_zero_fails_validation(self, product):
        part = Part(product=product, key=PartKey.LID, number=0, title="x", blurb="x")
        with pytest.raises(ValidationError) as error:
            part.full_clean()
        assert "number" in error.value.message_dict

    def test_number_zero_rejected_by_database(self, make_part):
        with pytest.raises(IntegrityError), transaction.atomic():
            make_part(number=0)

    def test_parts_deleted_with_product(self, make_part, product):
        make_part()
        product.delete()
        assert Part.objects.count() == 0