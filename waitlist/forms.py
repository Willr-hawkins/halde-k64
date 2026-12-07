from django import forms

from product.models import Finish


class WaitlistForm(forms.Form):
    """The pre-order waitlist signup. Duplicate emails are handled by the view, not here."""

    email = forms.EmailField(
        max_length=254,
        error_messages={
            "required": "Enter your email address.",
            "invalid": "Enter an email address like you@example.com.",
        },
    )
    preferred_finish = forms.ModelChoiceField(
        queryset=Finish.objects.none(),
        required=False,
        blank=True,  # needed for radio buttons to include the empty "Not sure yet" choice
        empty_label="Not sure yet",
        widget=forms.RadioSelect,
    )
    consent = forms.BooleanField(
        error_messages={"required": "Tick the box so we're allowed to email you."},
    )
    # Honeypot: hidden from people, but bots fill in every field they find
    website = forms.CharField(required=False)

    def __init__(self, *args, finishes=None, **kwargs):
        super().__init__(*args, **kwargs)
        if finishes is not None:
            self.fields["preferred_finish"].queryset = finishes

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()

    def is_bot(self):
        return bool(self.data.get("website"))