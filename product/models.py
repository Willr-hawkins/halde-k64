from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db.models import Q

HEX_COLOUR_REGEX = r"^#[0-9A-Fa-f]{6}$"

hex_colour_validator = RegexValidator(
    regex=HEX_COLOUR_REGEX,
    message="Enter a colour as # followed by siz hex digits, e.g. #3A3B3E.",
)

zero_to_one = [MinValueValidator(0), MaxValueValidator(1)]


class Product(models.Model):
    """ The grinder being launched. One row for the k64, but nothing assumes only one. """

    name = models.CharField(max_length=80)
    slug = models.SlugField(max_length=80, unique=True)
    tagline = models.CharField(max_length=160)
    summary = models.TextField()
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
    

class Finish(models.Model):
    """ 
    A colourway for the grinder body. The colour and material values feed the 
    Three.js MeshPhysicalMaterial directly, so finsihes can be changed without JS.
    """

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="finish")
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
        # Store colours in one consistent form: #3A3B3E, #3a3b3e
        self.body_colour = self.body_colour.upper()
        self.logo_colour = self.logo_colour.upper()
        super().save(*args, **kwargs)