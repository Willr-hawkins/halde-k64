from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("specs/", views.specs, name="specs"),
    path("dev/three/", views.three_check, name="three_check"),
]