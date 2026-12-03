import pytest


@pytest.fixture
def staff_user(django_user_model):
    """A staff account for testing the dashboard and other staff-only pages."""
    return django_user_model.objects.create_user(
        username="staff",
        password="test-pass-123",
        is_staff=True,
    )

@pytest.fixture
def product(db):
    """The K64, saved, with no finishes."""
    from product.models import Product

    return Product.objects.create(
        name="Halde K64",
        slug="k64",
        tagline="Every particle, accounted for.",
        summary="A single-dose flat-burr grinder.",
    )


@pytest.fixture
def make_finish(product):
    """Factory: make_finish(name="Bone", is_default=True) creates a valid finish."""
    from product.models import Finish

    def _make_finish(**overrides):
        values = {
            "product": product,
            "name": "Graphite",
            "slug": "graphite",
            "body_colour": "#3A3B3E",
            "logo_colour": "#C9C6C0",
            "metalness": 0.5,
            "roughness": 0.42,
            "clearcoat": 0.35,
        }
        values.update(overrides)
        return Finish.objects.create(**values)

    return _make_finish


@pytest.fixture
def make_part(product):
    """Factory: make_part(key="cup", number=5) creates a valid part."""
    from product.models import Part, PartKey

    def _make_part(**overrides):
        values = {
            "product": product,
            "key": PartKey.LID,
            "number": 1,
            "title": "One press clears the chamber.",
            "blurb": "Push the bellows after each dose.",
        }
        values.update(overrides)
        return Part.objects.create(**values)

    return _make_part


@pytest.fixture
def make_spec(product):
    """Factory: make_spec(label="Weight", value="[KG]") creates a valid spec."""
    from product.models import Spec, SpecGroup

    def _make_spec(**overrides):
        values = {
            "product": product,
            "label": "Burrs",
            "value": "64 mm flat, hardened steel",
            "group": SpecGroup.GRINDING,
        }
        values.update(overrides)
        return Spec.objects.create(**values)

    return _make_spec


@pytest.fixture
def make_brew_method(product):
    """Factory: make_brew_method(name="Pour-over", dial_position=0.8) creates a valid brew method."""
    from product.models import BrewMethod

    def _make_brew_method(**overrides):
        values = {
            "product": product,
            "name": "Espresso",
            "grind_description": "Fine",
            "dial_position": 0.2,
            "particle_size": 250,
        }
        values.update(overrides)
        return BrewMethod.objects.create(**values)

    return _make_brew_method


@pytest.fixture
def make_signup(db):
    """ Factory: make_signup(email="someone@example.com) creates a valid waitlist signup. """
    from waitlist.models import WaitlistSignup

    def _make_signup(**overrides):
        values = {"email": "will@example.com", "consent": True}
        values.update(overrides)
        return WaitlistSignup.objects.create(**values)
    
    return _make_signup