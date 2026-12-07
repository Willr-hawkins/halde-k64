from django.urls import path

from . import views

app_name = "waitlist"

urlpatterns = [
    path("pre-order/", views.pre_order, name="pre_order"),
    path("waitlist/join/", views.join, name="join"),
]