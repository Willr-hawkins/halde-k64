import logging

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

from .models import WaitlistSignup

logger = logging.getLogger(__name__)


def send_confirmation(signup_id):
    """
    Email a new signup to say they're on the list. Never raises: a failure is
    logged and recorded on the signup (for the dashboard), and signup stays.
    """
    signup = WaitlistSignup.objects.select_related("preferred_finish").filter(pk=signup_id).first()
    if signup is None:
        return
    
    context = {"signup": signup, "finish": signup.preferred_finish}
    message = EmailMultiAlternatives(
        subject="You're on the Halde K64 list",
        body=render_to_string("waitlist/email/confirmation.txt", context),
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[signup.email],
    )
    message.attach_alternative(render_to_string("waitlist/email/confirmation.html", context), "text/html")

    try:
        message.send()
    except Exception as error:
        logger.exception("Waitlist confirmation email failed for signup %s", signup.pk)
        WaitlistSignup.objects.filter(pk=signup.pk).update(confirmation_error=str(error)[:500])
        return
    
    WaitlistSignup.objects.filter(pk=signup.pk).update(confirmation_sent=True, confirmation_error="")