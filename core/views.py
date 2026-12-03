from django.shortcuts import render


def home(request):
    """ Placeholder launch page. Replaced in Base templates & partials. """ 
    return render(request, "core/home.html")
