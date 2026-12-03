from django.contrib import admin

from .models import BrewMethod, Finish, Part, Product, Spec


class FinishInline(admin.TabularInline):
    model = Finish
    extra = 0
    prepopulated_fields = {"slug": ["name"]}
    fields = [
        "name", "slug", "body_colour", "logo_colour",
        "metalness", "roughness", "clearcoat", "order", "is_default",
    ]


class PartInline(admin.TabularInline):
    model = Part
    extra = 0
    fieldsets = [
        (None, {"fields": [("key", "number", "order"), "title", "blurb"]}),
        ("Exploded view offset (scene units)", {"fields": [("explode_offset_x", "explode_offset_y", "explode_offset_z")]}),
    ]


class SpecInline(admin.TabularInline):
    model = Spec
    extra = 0
    fields = ["label", "value", "group", "order", "show_on_launch_page"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "tagline", "is_active"]
    list_filter = ["is_active"]
    search_fields = ["name", "tagline"]
    prepopulated_fields = {"slug": ["name"]}
    inlines = [FinishInline, PartInline, SpecInline]


@admin.register(BrewMethod)
class BrewMethodAdmin(admin.ModelAdmin):
    list_display = ["name", "product", "grind_description", "dial_position", "particle_size", "order"]
    list_editable = ["order"]
    list_filter = ["product"]
    list_select_related = ["product"]
    search_fields = ["name", "grind_description"]