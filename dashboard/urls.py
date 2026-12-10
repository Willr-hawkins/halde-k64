from django.contrib.auth import views as auth_views
from django.urls import path, register_converter

from . import manage_views, views
from .forms import StaffLoginForm
from .sections import SECTIONS


class SectionConverter:
    """Only matches the real section names, so /dashboard/anything-else/ is still a 404."""

    regex = "|".join(SECTIONS)

    def to_python(self, value):
        return value

    def to_url(self, value):
        return value


register_converter(SectionConverter, "section")

app_name = "dashboard"

urlpatterns = [
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="dashboard/login.html",
            authentication_form=StaffLoginForm,
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("", views.home, name="home"),
    path("waitlist/", views.waitlist, name="waitlist"),
    path("waitlist/export.csv", views.waitlist_export, name="waitlist_export"),
    path("waitlist/<int:pk>/remove/", views.waitlist_remove, name="waitlist_remove"),
    path("waitlist/<int:pk>/resend/", views.waitlist_resend, name="waitlist_resend"),
    # Product content: finishes, parts, specs and brew methods
    path("<section:section>/", manage_views.manage_list, name="manage_list"),
    path("<section:section>/new/", manage_views.manage_form, name="manage_add"),
    path("<section:section>/<int:pk>/edit/", manage_views.manage_form, name="manage_edit"),
    path("<section:section>/<int:pk>/delete/", manage_views.manage_delete, name="manage_delete"),
    path("<section:section>/<int:pk>/move/<str:direction>/", manage_views.manage_move, name="manage_move"),
]