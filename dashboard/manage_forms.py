"""Forms for editing the product content from the dashboard."""

from django import forms
from django.utils.text import slugify

from product.models import BrewMethod, Finish, Part, Spec


class RangeInput(forms.NumberInput):
    """A slider. Shown with its current value beside the label."""

    input_type = "range"


class ColourInput(forms.TextInput):
    """A hex colour typed as text, with a colour picker beside it (added by the template)."""

    def __init__(self, attrs=None):
        super().__init__({"maxlength": 7, "spellcheck": "false", "autocomplete": "off", **(attrs or {})})


FIELD_CLASSES = (
    "w-full min-h-11 rounded-card border border-field bg-panel px-4 py-2.5 text-body text-ink "
    "focus:border-brass aria-invalid:border-error"
)


class DashboardForm(forms.ModelForm):
    """
    Shared styling and accessible errors: every field with an error gets
    aria-invalid and is linked to its message (and help text) by aria-describedby.
    """

    def __init__(self, *args, product, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.product = product  # so the per-product unique rules are checked
        for name, field in self.fields.items():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault("class", "size-5 shrink-0 accent-brass")
            elif not isinstance(widget, forms.RadioSelect):
                widget.attrs.setdefault("class", FIELD_CLASSES)
            if field.help_text:
                widget.attrs["aria-describedby"] = f"{name}-help"

    def _get_validation_exclusions(self):
        # product isn't a form field (it's set for you), but the "unique per product"
        # rules still need checking, or a duplicate would crash instead of showing an error
        exclusions = super()._get_validation_exclusions()
        exclusions.discard("product")
        return exclusions

    def _post_clean(self):
        super()._post_clean()
        for name in self.errors:
            if name in self.fields:
                attrs = self.fields[name].widget.attrs
                attrs["aria-invalid"] = "true"
                attrs["aria-describedby"] = " ".join(filter(None, [f"{name}-error", attrs.get("aria-describedby")]))


class FinishForm(DashboardForm):
    make_default = forms.BooleanField(
        required=False,
        label="Make this the default finish",
        help_text="The finish the grinder appears in when the page loads. There's always exactly one.",
    )

    class Meta:
        model = Finish
        fields = ["name", "body_colour", "logo_colour", "metalness", "roughness", "clearcoat"]
        labels = {"body_colour": "Body colour", "logo_colour": "Logo colour"}
        help_texts = {
            "body_colour": "As # and six hex digits, e.g. #3A3B3E.",
            "logo_colour": "The HALDE logo printed on the body.",
            "metalness": "0 is painted, 1 is bare metal.",
            "roughness": "0 is mirror-shiny, 1 is fully matt.",
            "clearcoat": "A glossy lacquer layer on top, from 0 (none) to 1.",
        }
        widgets = {
            "body_colour": ColourInput(attrs={"data-colour-field": "body"}),
            "logo_colour": ColourInput(attrs={"data-colour-field": "logo"}),
            "metalness": RangeInput(attrs={"min": 0, "max": 1, "step": 0.01}),
            "roughness": RangeInput(attrs={"min": 0, "max": 1, "step": 0.01}),
            "clearcoat": RangeInput(attrs={"min": 0, "max": 1, "step": 0.01}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("metalness", "roughness", "clearcoat"):
            self.fields[name].widget.attrs["class"] = "h-11 w-full accent-brass"
        if self.instance.is_default:
            # The current default stays the default until another finish takes over
            self.fields.pop("make_default")

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        slug = slugify(name)
        if not slug:
            raise forms.ValidationError("Use at least one letter or number in the name.")
        clash = Finish.objects.filter(product=self.instance.product, slug=slug).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("There's already a finish with this name.")
        return name

    def save(self, commit=True):
        finish = super().save(commit=False)
        if not finish.slug:
            # Set once when the finish is created, then kept: it's used in links and saved choices
            finish.slug = slugify(finish.name)
        if self.cleaned_data.get("make_default"):
            Finish.objects.filter(product=finish.product, is_default=True).exclude(pk=finish.pk).update(is_default=False)
            finish.is_default = True
        if commit:
            finish.save()
        return finish


class PartForm(DashboardForm):
    class Meta:
        model = Part
        fields = ["number", "title", "blurb", "explode_offset_x", "explode_offset_y", "explode_offset_z"]
        labels = {
            "number": "Callout number",
            "explode_offset_x": "Left / right",
            "explode_offset_y": "Up / down",
            "explode_offset_z": "Towards / away",
        }
        help_texts = {
            "number": "Shown on the card and the pin, e.g. 01.",
            "blurb": "One or two sentences for the exploded view card.",
        }
        widgets = {
            "blurb": forms.Textarea(attrs={"rows": 3}),
            "explode_offset_x": forms.NumberInput(attrs={"step": 0.1}),
            "explode_offset_y": forms.NumberInput(attrs={"step": 0.1}),
            "explode_offset_z": forms.NumberInput(attrs={"step": 0.1}),
        }


class SpecForm(DashboardForm):
    class Meta:
        model = Spec
        fields = ["label", "value", "group", "show_on_launch_page"]
        labels = {"group": "Heading", "show_on_launch_page": "Show on the launch page too"}
        help_texts = {
            "value": "Put anything not yet measured in [BRACKETS], e.g. [WATTS]. It shows greyed out.",
        }


class BrewMethodForm(DashboardForm):
    class Meta:
        model = BrewMethod
        fields = ["name", "grind_description", "dial_position", "particle_size"]
        labels = {"particle_size": "Particle size (microns)"}
        help_texts = {
            "grind_description": "A word or two, e.g. Fine or Medium-coarse.",
            "dial_position": "Where the marker sits on the dial: 0 is finest, 1 is coarsest.",
            "particle_size": "Typical size, e.g. 250 for espresso. Sets the size of the grounds.",
        }
        widgets = {"dial_position": forms.NumberInput(attrs={"step": 0.05, "min": 0, "max": 1})}