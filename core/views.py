from django.conf import settings
from django.http import Http404
from django.shortcuts import render

from product.models import Product

EMPTY_GRINDER_DATA = {"finishes": [], "parts": []}


def get_grinder_data(product):
    return product.grinder_data() if product else EMPTY_GRINDER_DATA


def home(request):
    """The launch page."""
    product = Product.objects.filter(is_active=True).first()
    grinder_data = get_grinder_data(product)
    default_finish = next((f for f in grinder_data["finishes"] if f["is_default"]), None)

    return render(request, "core/home.html", {
        "product": product,
        "grinder_data": grinder_data,
        "default_finish": default_finish,
        "parts": product.parts.all() if product else [],
    })


def three_check(request):
    """Dev-only Three.js lab: the full K64, fed from the database."""
    if not settings.DEBUG:
        raise Http404

    product = Product.objects.filter(is_active=True).first()
    return render(request, "core/three_check.html", {"grinder_data": get_grinder_data(product)})