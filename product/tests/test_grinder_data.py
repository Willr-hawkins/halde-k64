import json

import pytest

from product.models import PartKey

pytestmark = pytest.mark.django_db


class TestGrinderData:
    def test_finish_values_for_the_material(self, product, make_finish):
        make_finish(is_default=True)
        assert product.grinder_data()["finishes"] == [{
            "name": "Graphite", "slug": "graphite", "body_colour": "#3A3B3E", "logo_colour": "#C9C6C0",
            "metalness": 0.5, "roughness": 0.42, "clearcoat": 0.35, "is_default": True,
        }]

    def test_parts_with_explode_offsets(self, product, make_part):
        make_part(key=PartKey.CUP, number=7, title="Straight into the basket.", explode_offset_z=1.2)
        assert product.grinder_data()["parts"] == [
            {"key": "cup", "number": 7, "title": "Straight into the basket.", "explode_offset": [0, 0, 1.2]},
        ]

    def test_only_this_products_rows(self, product, make_finish):
        from product.models import Product

        make_finish()
        other = Product.objects.create(name="K48", slug="k48", tagline="x", summary="x")
        assert other.grinder_data() == {"finishes": [], "parts": []}

    def test_is_json_serialisable_with_numbers_not_strings(self, product, make_finish, make_part):
        make_finish()
        make_part()
        data = json.loads(json.dumps(product.grinder_data()))
        assert isinstance(data["finishes"][0]["metalness"], float)
        assert isinstance(data["parts"][0]["explode_offset"][1], (int, float))