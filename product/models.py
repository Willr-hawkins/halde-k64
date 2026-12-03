import re

from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.db.models import Q

HEX_COLOUR_REGEX = r"^#[0-9A-Fa-f]{6}$"

hex_colour_validator = RegexValidator(
    regex=HEX_COLOUR_REGEX,
    message="Enter a colour as # followed by six hex digits, e.g. #3A3B3E.",
)

zero_to_one = [MinValueValidator(0), MaxValueValidator(1)]

# Matches a bracketed placeholder such as [WATTS] or [H × W × D mm]
PLACEHOLDER_PATTERN = re.compile(r"\[[^\]]+\]")


class Product(models.Model):
    """The grinder being launched. One row for the K64, but nothing assumes only one."""

    name = models.CharField(max_length=80)
    slug = models.SlugField(max_length=80, unique=True)
    tagline = models.CharField(max_length=160)
    summary = models.TextField()
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def grinder_data(self):
        """Everything the Three.js model needs, ready for json_script."""
        return {
            "finishes": list(
                self.finishes.values(
                    "name", "slug", "body_colour", "logo_colour",
                    "metalness", "roughness", "clearcoat", "is_default",
                )
            ),
            "parts": [
                {
                    "key": part.key,
                    "number": part.number,
                    "title": part.title,
                    "explode_offset": part.explode_offset,
                }
                for part in self.parts.all()
            ],
        }


class Finish(models.Model):
    """
    A colourway for the grinder body. The colour and material values feed the
    Three.js MeshPhysicalMaterial directly, so finishes can be changed without JS.
    """

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="finishes")
    name = models.CharField(max_length=40)
    slug = models.SlugField(max_length=40)
    body_colour = models.CharField(max_length=7, validators=[hex_colour_validator])
    logo_colour = models.CharField(max_length=7, validators=[hex_colour_validator])
    metalness = models.FloatField(validators=zero_to_one)
    roughness = models.FloatField(validators=zero_to_one)
    clearcoat = models.FloatField(validators=zero_to_one)
    order = models.PositiveSmallIntegerField(default=0)
    is_default = models.BooleanField(default=False)

    class Meta:
        ordering = ["product", "order", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["product", "slug"],
                name="finish_unique_slug_per_product",
            ),
            models.UniqueConstraint(
                fields=["product"],
                condition=Q(is_default=True),
                name="finish_one_default_per_product",
                violation_error_message="This product already has a default finish.",
            ),
            models.CheckConstraint(
                condition=Q(body_colour__regex=HEX_COLOUR_REGEX) & Q(logo_colour__regex=HEX_COLOUR_REGEX),
                name="finish_colours_are_hex",
            ),
            models.CheckConstraint(
                condition=(
                    Q(metalness__gte=0, metalness__lte=1)
                    & Q(roughness__gte=0, roughness__lte=1)
                    & Q(clearcoat__gte=0, clearcoat__lte=1)
                ),
                name="finish_material_values_0_to_1",
            ),
        ]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        # Store colours in one consistent form: #3A3B3E, never #3a3b3e
        self.body_colour = self.body_colour.upper()
        self.logo_colour = self.logo_colour.upper()
        super().save(*args, **kwargs)


class PartKey(models.TextChoices):
    """The ids of the parts in the Three.js model. Change only alongside the JS."""

    LID = "lid", "Bellows lid"
    BELLOWS = "bellows", "Bellows"
    COLLAR = "collar", "Adjustment collar"
    UPPER_BURR = "upper_burr", "Upper burr"
    LOWER_BURR = "lower_burr", "Lower burr"
    BODY = "body", "Motor & body"
    CUP = "cup", "Dosing cup"


class Part(models.Model):
    """
    A physical part of the grinder. The key matches the part's id in the Three.js
    model, and the explode offset is how far it moves when the grinder comes apart.
    """

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="parts")
    key = models.CharField(max_length=20, choices=PartKey)
    number = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    title = models.CharField(max_length=80)
    blurb = models.TextField()
    explode_offset_x = models.FloatField(default=0)
    explode_offset_y = models.FloatField(default=0)
    explode_offset_z = models.FloatField(default=0)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["product", "order", "number"]
        constraints = [
            models.UniqueConstraint(
                fields=["product", "key"],
                name="part_unique_key_per_product",
                violation_error_message="This product already has this part.",
            ),
            models.UniqueConstraint(
                fields=["product", "number"],
                name="part_unique_number_per_product",
                violation_error_message="Another part of this product already uses this number.",
            ),
            models.CheckConstraint(
                condition=Q(key__in=PartKey.values),
                name="part_key_is_known",
            ),
            models.CheckConstraint(
                condition=Q(number__gte=1),
                name="part_number_at_least_1",
            ),
        ]

    def __str__(self):
        return f"{self.number:02d} {self.title}"

    @property
    def explode_offset(self):
        """The offset as [x, y, z], ready to hand to a Three.js Vector3."""
        return [self.explode_offset_x, self.explode_offset_y, self.explode_offset_z]


class SpecGroup(models.TextChoices):
    """Headings the spec sheet is grouped under on the Specs page."""

    GRINDING = "grinding", "Grinding"
    DOSING = "dosing", "Dosing"
    POWER = "power", "Power"
    BUILD = "build", "Build"


class Spec(models.Model):
    """One row of the spec sheet. Unknown figures stay as bracketed placeholders, e.g. [WATTS]."""

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="specs")
    label = models.CharField(max_length=60)
    value = models.CharField(max_length=120)
    group = models.CharField(max_length=20, choices=SpecGroup)
    order = models.PositiveSmallIntegerField(default=0)
    show_on_launch_page = models.BooleanField(default=False)

    class Meta:
        ordering = ["product", "order", "label"]
        constraints = [
            models.UniqueConstraint(
                fields=["product", "label"],
                name="spec_unique_label_per_product",
                violation_error_message="This product already has a spec with this label.",
            ),
            models.CheckConstraint(
                condition=Q(group__in=SpecGroup.values),
                name="spec_group_is_known",
            ),
        ]

    def __str__(self):
        return f"{self.label}: {self.value}"

    @property
    def has_placeholder(self):
        """True if the value still contains a bracketed placeholder, e.g. [WATTS]."""
        return PLACEHOLDER_PATTERN.search(self.value) is not None


class BrewMethod(models.Model):
    """
    A brew method on the grind dial. Dial position is where the collar sits, from
    0 (finest) to 1 (coarsest). Particle size is in microns and drives the particle canvas.
    """

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="brew_methods")
    name = models.CharField(max_length=40)
    grind_description = models.CharField(max_length=40)
    dial_position = models.FloatField(validators=zero_to_one)
    particle_size = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        help_text="Typical particle size in microns, e.g. 250 for espresso.",
    )
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["product", "order", "dial_position"]
        constraints = [
            models.UniqueConstraint(
                fields=["product", "name"],
                name="brewmethod_unique_name_per_product",
                violation_error_message="This product already has a brew method with this name.",
            ),
            models.CheckConstraint(
                condition=Q(dial_position__gte=0, dial_position__lte=1),
                name="brewmethod_dial_position_0_to_1",
            ),
            models.CheckConstraint(
                condition=Q(particle_size__gte=1),
                name="brewmethod_particle_size_positive",
            ),
        ]

    def __str__(self):
        return self.name