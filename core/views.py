from django.conf import settings
from django.http import Http404, HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_GET

from product.models import Product, SpecGroup

from .seo import home_structured_data

EMPTY_GRINDER_DATA = {"finishes": [], "parts": []}


def get_active_product():
    return Product.objects.filter(is_active=True).first()


def get_grinder_data(product):
    return product.grinder_data() if product else EMPTY_GRINDER_DATA


def get_default_finish(grinder_data):
    return next((f for f in grinder_data["finishes"] if f["is_default"]), None)


def get_default_method(methods):
    """Start the dial on espresso if there is one (it's an espresso grinder), otherwise the first method."""
    return next((m for m in methods if m.name.lower() == "espresso"), methods[0] if methods else None)


def group_specs(specs):
    """Specs grouped under their headings, in the order the headings are defined. Empty groups are left out."""
    groups = []
    for value, label in SpecGroup.choices:
        rows = [spec for spec in specs if spec.group == value]
        if rows:
            groups.append({"name": label, "specs": rows})
    return groups


def home(request):
    """The launch page."""
    from waitlist.views import make_form

    product = get_active_product()
    grinder_data = get_grinder_data(product)
    brew_methods = list(product.brew_methods.all()) if product else []

    return render(request, "core/home.html", {
        "product": product,
        "grinder_data": grinder_data,
        "default_finish": get_default_finish(grinder_data),
        "parts": product.parts.all() if product else [],
        "brew_methods": brew_methods,
        "default_method": get_default_method(brew_methods),
        "launch_specs": product.specs.filter(show_on_launch_page=True) if product else [],
        "waitlist_form": make_form(product),
        "structured_data": home_structured_data(request, product),
    })


def specs(request):
    """The full spec sheet, grouped by heading."""
    product = get_active_product()
    if product is None:
        raise Http404

    grinder_data = get_grinder_data(product)

    return render(request, "core/specs.html", {
        "product": product,
        "grinder_data": grinder_data,
        "default_finish": get_default_finish(grinder_data),
        "spec_groups": group_specs(list(product.specs.all())),
    })


def privacy(request):
    """What the waitlist stores and why."""
    return render(request, "core/privacy.html")


@require_GET
def robots_txt(request):
    """Lets search engines in, keeps them out of the staff areas, and points them at the sitemap."""
    lines = [
        "User-agent: *",
        "Disallow: /dashboard/",
        "Disallow: /admin/",
        "",
        f"Sitemap: {request.build_absolute_uri(reverse('core:sitemap'))}",
    ]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")


def three_check(request):
    """Dev-only Three.js lab: the full K64, fed from the database."""
    if not settings.DEBUG:
        raise Http404

    return render(request, "core/three_check.html", {"grinder_data": get_grinder_data(get_active_product())})