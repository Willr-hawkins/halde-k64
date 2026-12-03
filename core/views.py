from django.conf import settings
from django.http import Http404
from django.shortcuts import render

from product.models import Product

EMPTY_GRINDER_DATA = {"finishes": [], "parts": []}


def home(request):
    """Placeholder launch page. Replaced in Base templates & partials."""
    return render(request, "core/home.html")


def three_check(request):
    """Dev-only Three.js lab: the full K64, fed from the database."""
    if not settings.DEBUG:
        raise Http404

    product = Product.objects.filter(is_active=True).first()
    grinder_data = product.grinder_data() if product else EMPTY_GRINDER_DATA

    return render(request, "core/three_check.html", {"grinder_data": grinder_data})