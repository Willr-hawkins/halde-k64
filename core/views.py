from django.conf import settings
from django.http import Http404
from django.shortcuts import render


def home(request):
    """ Placeholder launch page. Replaced in Base templates & partials. """ 
    return render(request, "core/home.html")


def three_check(request):
    """ Dev-only page confirming Three.js loads through the import map. """
    if not settings.DEBUG:
        raise Http404
    return render(request, "core/three_check.html")