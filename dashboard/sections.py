"""
The product content the dashboard can edit. Each section shares the same list,
add, edit, delete and reorder views; this says what differs between them.
"""

from dataclasses import dataclass

from django import forms
from django.db import models

from product.models import BrewMethod, Finish, Part, Spec

from .manage_forms import BrewMethodForm, FinishForm, PartForm, SpecForm

@dataclass(frozen=True)
class Section:
    slug: str
    title: str
    singular: str
    model: type[models.Model]
    form: type[forms.ModelForm]
    description: str
    can_add: bool = True
    can_delete: bool = True

    @property
    def row_template(self):
        return f"dashboard/manage/rows/{self.slug.replace('-', '_')}.html"

    def objects(self, product):
        return self.model.objects.filter(product=product)


SECTIONS = {
    section.slug: section
    for section in [
        Section(
            slug="finishes",
            title="Finishes",
            singular="finish",
            model=Finish,
            form=FinishForm,
            description="Colours and materials for the 3D grinder, the swatches and the waitlist form.",
        ),
        Section(
            slug="parts",
            title="Parts",
            singular="part",
            model=Part,
            form=PartForm,
            description="The cards and pins in the exploded view, and how far each part moves.",
            # Each part is a piece of the 3D model, so parts can be edited but not added or removed here
            can_add=False,
            can_delete=False,
        ),
        Section(
            slug="specs",
            title="Specs",
            singular="spec",
            model=Spec,
            form=SpecForm,
            description="The spec sheet, and which rows also appear on the launch page.",
        ),
        Section(
            slug="brew-methods",
            title="Brew methods",
            singular="brew method",
            model=BrewMethod,
            form=BrewMethodForm,
            description="The buttons on the grind dial, where each sits and how big the grounds are.",
        ),
    ]
}