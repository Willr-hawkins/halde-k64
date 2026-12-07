from django.db import IntegrityError, transaction

from .emails import send_confirmation
from .models import WaitlistSignup


def sign_up(email, preferred_finish=None):
    """ 
    Add someone to the waitlist. Returns (signup, created).

    An email that's already on the list (in any letter case) isn't an error:
    created is False and nothing changes. The confirmation email is only sent
    once the signup is safely saved, so a mail failure can never lose a signup.
    """
    existing = WaitlistSignup.objects.filter(email__iexact=email).first()
    if existing:
        return existing, False
    
    try:
        with transaction.atomic():
            signup = WaitlistSignup.objects.create(email=email, preferred_finish=preferred_finish, consent=True)
        
    except IntegrityError:
        # Someone signed up with the same email a moment ago (a double click, or two tabs)
        return WaitlistSignup.objects.get(email__iexact=email), False
    
    transaction.on_commit(lambda: send_confirmation(signup.pk))
    return signup, True