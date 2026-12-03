from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """
    Custom user model for staff accounts.

    It behaves exactly like Django's default user for now. Having our own
    model from the first migration means we can add fields later without
    rebuilding the database.
    """

    pass