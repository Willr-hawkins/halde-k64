from django.contrib import admin

from .models import WaitlistSignup


@admin.register(WaitlistSignup)
class WaitlistSignupAdmin(admin.ModelAdmin):
    list_display = ["email", "preferred_finish", "confirmation_sent", "created_at"]
    list_filter = ["confirmation_sent", "preferred_finish", "created_at"]
    list_select_related = ["preferred_finish"]
    search_fields = ["email"]
    date_hierarchy = "created_at"
    readonly_fields = ["created_at", "confirmation_sent", "confirmation_error"]