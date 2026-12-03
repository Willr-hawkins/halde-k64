"""
Fill the database with the Halde K64's demo content.

    python manage.py seed_data

Safe to run again: every row is matched on a stable key (slug, part key, spec
label, brew method name) and updated to the values below rather than duplicated.
Rows you add yourself are left alone.
"""

from django.core.management.base import BaseCommand
from django.db import transaction

from product.models import BrewMethod, Finish, Part, PartKey, Product, Spec, SpecGroup

PRODUCT = {
    "slug": "k64",
    "name": "Halde K64",
    "tagline": "Every particle, accounted for.",
    "summary": "A single-dose flat-burr grinder for people who weigh their beans and taste the difference.",
    "is_active": True,
}

# Values from the approved Three.js model test
FINISHES = [
    {"slug": "graphite", "name": "Graphite", "body_colour": "#3A3B3E", "logo_colour": "#C9C6C0",
     "metalness": 0.5, "roughness": 0.42, "clearcoat": 0.35, "order": 0, "is_default": True},
    {"slug": "bone", "name": "Bone", "body_colour": "#DCD5C8", "logo_colour": "#5A5650",
     "metalness": 0.0, "roughness": 0.6, "clearcoat": 0.08, "order": 1, "is_default": False},
    {"slug": "oxide", "name": "Oxide", "body_colour": "#9E4E2C", "logo_colour": "#E9D9C8",
     "metalness": 0.2, "roughness": 0.5, "clearcoat": 0.25, "order": 2, "is_default": False},
]

# Top to bottom, as the grinder comes apart. Offsets from the approved Three.js test.
PARTS = [
    {"key": PartKey.LID, "number": 1, "offset": (0, 3.0, 0),
     "title": "One press clears the chamber.",
     "blurb": "Push the bellows after each dose and the last grounds are blown through, so what you weigh in is what comes out."},
    {"key": PartKey.BELLOWS, "number": 2, "offset": (0, 2.5, 0),
     "title": "Springs back, every time.",
     "blurb": "The ribbed rubber sleeve returns to shape after each press, ready for the next dose."},
    {"key": PartKey.COLLAR, "number": 3, "offset": (0, 1.9, 0),
     "title": "Stepless, from Turkish to French press.",
     "blurb": "No clicks, no in-between settings you can't reach. Turn the collar and dial in by taste."},
    {"key": PartKey.UPPER_BURR, "number": 4, "offset": (0, 1.3, 0),
     "title": "Big, flat and parallel.",
     "blurb": "Flat burrs give an even particle size, so the cup tastes clear and you can pick out what's in it."},
    {"key": PartKey.LOWER_BURR, "number": 5, "offset": (0, 0.7, 0),
     "title": "Turned by the motor, held true.",
     "blurb": "The lower burr spins while the upper one stays still. Keeping the two exactly parallel is what makes the grind even."},
    {"key": PartKey.BODY, "number": 6, "offset": (0, 0, 0),
     "title": "Heavy where it counts.",
     "blurb": "A solid body holds the burrs in line and keeps the grinder still on the counter. Motor details: [MOTOR SPEC]."},
    {"key": PartKey.CUP, "number": 7, "offset": (0, 0, 1.2),
     "title": "Straight into the basket.",
     "blurb": "Sized to sit over a portafilter, so grounds go from burrs to basket without a mess on the counter."},
]

# Unknown figures stay as [PLACEHOLDERS] until there are real ones
SPECS = [
    {"label": "Burrs", "value": "64 mm flat, hardened steel", "group": SpecGroup.GRINDING, "show_on_launch_page": True},
    {"label": "Adjustment", "value": "Stepless collar", "group": SpecGroup.GRINDING, "show_on_launch_page": True},
    {"label": "Retention", "value": "[MEASURED FIGURE]", "group": SpecGroup.GRINDING, "show_on_launch_page": True},
    {"label": "Dosing", "value": "Single dose, bellows purge", "group": SpecGroup.DOSING, "show_on_launch_page": True},
    {"label": "Motor", "value": "[WATTS] · [RPM]", "group": SpecGroup.POWER, "show_on_launch_page": True},
    {"label": "Power supply", "value": "[VOLTAGE], UK plug", "group": SpecGroup.POWER, "show_on_launch_page": False},
    {"label": "Finishes", "value": "Graphite, Bone, Oxide", "group": SpecGroup.BUILD, "show_on_launch_page": True},
    {"label": "Dimensions", "value": "[H × W × D mm]", "group": SpecGroup.BUILD, "show_on_launch_page": True},
    {"label": "Weight", "value": "[KG]", "group": SpecGroup.BUILD, "show_on_launch_page": True},
]

# Fine to coarse. Particle sizes are typical figures in microns.
BREW_METHODS = [
    {"name": "Turkish", "grind_description": "Powder-fine", "dial_position": 0.0, "particle_size": 100},
    {"name": "Espresso", "grind_description": "Fine", "dial_position": 0.2, "particle_size": 250},
    {"name": "Moka pot", "grind_description": "Fine to medium", "dial_position": 0.4, "particle_size": 400},
    {"name": "AeroPress", "grind_description": "Medium-fine", "dial_position": 0.6, "particle_size": 550},
    {"name": "Pour-over", "grind_description": "Medium", "dial_position": 0.8, "particle_size": 750},
    {"name": "French press", "grind_description": "Coarse", "dial_position": 1.0, "particle_size": 1000},
]


class Command(BaseCommand):
    help = "Create or update the Halde K64 demo content."

    @transaction.atomic
    def handle(self, *args, **options):
        product = self.seed_product()
        self.seed_finishes(product)
        self.seed_parts(product)
        self.seed_specs(product)
        self.seed_brew_methods(product)
        self.stdout.write(self.style.SUCCESS(f"Seeded {product.name}."))

    def report(self, label, created):
        verb = "Created" if created else "Updated"
        self.stdout.write(f"  {verb} {label}")

    def seed_product(self):
        values = dict(PRODUCT)
        slug = values.pop("slug")
        product, created = Product.objects.update_or_create(slug=slug, defaults=values)
        self.report(f"product: {product}", created)
        return product

    def seed_finishes(self, product):
        # Clear any other default first, so setting Graphite as default can't
        # clash with the one-default-per-product constraint.
        default_slug = next(f["slug"] for f in FINISHES if f["is_default"])
        product.finishes.exclude(slug=default_slug).update(is_default=False)

        for data in FINISHES:
            values = dict(data)
            slug = values.pop("slug")
            finish, created = Finish.objects.update_or_create(product=product, slug=slug, defaults=values)
            self.report(f"finish: {finish}", created)

    def seed_parts(self, product):
        for order, data in enumerate(PARTS):
            values = dict(data)
            key = values.pop("key")
            x, y, z = values.pop("offset")
            values.update(order=order, explode_offset_x=x, explode_offset_y=y, explode_offset_z=z)
            part, created = Part.objects.update_or_create(product=product, key=key, defaults=values)
            self.report(f"part: {part}", created)

    def seed_specs(self, product):
        for order, data in enumerate(SPECS):
            values = dict(data, order=order)
            label = values.pop("label")
            spec, created = Spec.objects.update_or_create(product=product, label=label, defaults=values)
            self.report(f"spec: {spec}", created)

    def seed_brew_methods(self, product):
        for order, data in enumerate(BREW_METHODS):
            values = dict(data, order=order)
            name = values.pop("name")
            method, created = BrewMethod.objects.update_or_create(product=product, name=name, defaults=values)
            self.report(f"brew method: {method}", created)