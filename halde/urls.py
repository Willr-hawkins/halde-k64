from django.contrib import admin
from django.urls import path, include

# Developer-only admin. The client-facing dashboard is the dashboard app (Sprint 8).
admin.site.site_header = "Halde admin"
admin.site.site_title = "Halde admin"
admin.site.index_title = "Site data"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("dashboard/", include("dashboard.urls")),
    path("", include("waitlist.urls")),
    path("", include("core.urls")),
]