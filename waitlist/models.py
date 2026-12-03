from django.db import models
from django.db.models import Q
from django.db.models.functions import Lower


class WaitlistSignup(models.Model):
    """Someone who has asked to hear when the K64 can be pre-ordered."""

    email = models.EmailField(max_length=254)
    preferred_finish = models.ForeignKey(
        "product.Finish",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="waitlist_signups",
    )
    consent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    confirmation_sent = models.BooleanField(default=False)
    confirmation_error = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                Lower("email"),
                name="waitlistsignup_unique_email_case_insensitive",
                violation_error_message="This email address is already on the waitlist.",
            ),
            models.CheckConstraint(
                condition=Q(consent=True),
                name="waitlistsignup_consent_given",
                violation_error_message="A signup can only be saved with consent.",
            ),
        ]

    def __str__(self):
        return self.email

    def save(self, *args, **kwargs):
        # One canonical form per address: " Will@Example.COM " becomes "will@example.com"
        self.email = self.email.strip().lower()
        super().save(*args, **kwargs)