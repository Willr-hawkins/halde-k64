from django.conf import settings
from django.http import Http404
from django.shortcuts import render

from product.models import Product


def home(request):
    """Placeholder launch page. Replaced in Base templates & partials."""
    return render(request, "core/home.html")


def three_check(request):
    """Dev-only Three.js lab, with the product's finishes from the database."""
    if not settings.DEBUG:
        raise Http404

    product = Product.objects.filter(is_active=True).first()
    finishes = []
    if product:
        finishes = list(
            product.finishes.values(
                "name", "slug", "body_colour", "logo_colour",
                "metalness", "roughness", "clearcoat", "is_default",
            )
        )

    return render(request, "core/three_check.html", {"finishes": finishes})