from django import forms
from django.contrib.auth.forms import AuthenticationForm


class StaffLoginForm(AuthenticationForm):
    """ The normal login form, but only staff accounts may sign in. """

    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "That username and password don't match a staff account.",
        "not_staff": "That username and password don't match a staff account.",
    }

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_staff:
            # Same message as wrong password, so it doesn't reveal which accounts exist
            raise forms.ValidationError(self.error_messages["not_staff"], code="not_staff")
        

class WaitlistFilterForm(forms.Form):
    """ Search, filter and sort the waitlist table. Every field is optional. """

    SORTS = {
        "newest": "-created_at",
        "oldest": "created_at",
        "email": "email",
    }

    q = forms.CharField(required=False, max_length=100)
    finish = forms.CharField(required=False, max_length=40)
    sort = forms.ChoiceField(
        required=False,
        choices=[("newest", "Newest first"), ("oldest", "Oldest first"), ("email", "Email A to Z")],
    )

    def apply(self, signups):
        """ Return the signups narrowed and ordered by whatever was valid in the form. """
        if not self.is_valid():
            return signups.order_by("-created_at")

        data = self.cleaned_data
        if data["q"]:
            signups = signups.filter(email__icontains=data["q"].strip())
        if data["finish"] == "none":
            signups = signups.filter(preferred_finish__isnull=True)
        elif data["finish"]:
            signups = signups.filter(preferred_finish__slug=data["finish"])
        return signups.order_by(self.SORTS.get(data["sort"] or "newest"), "pk")