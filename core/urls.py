from django.contrib.sitemaps.views import sitemap
from django.urls import path

from . import views
from .sitemaps import PageSitemap

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("specs/", views.specs, name="specs"),
    path("privacy/", views.privacy, name="privacy"),
    path("robots.txt", views.robots_txt, name="robots_txt"),
    path("sitemap.xml", sitemap, {"sitemaps": {"pages": PageSitemap}}, name="sitemap"),
    path("dev/three/", views.three_check, name="three_check"),
]