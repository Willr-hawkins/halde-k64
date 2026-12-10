from getpass import getpass

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Create a staff account that can sign in to the dashboard (not a superuser)."

    def add_arguments(self, parser):
        parser.add_argument("username")
        parser.add_argument("--email", default="")
        parser.add_argument(
            "--password",
            help="For scripts only. Leave it out to be asked for the password, so it isn't saved in your shell history."
        )

    def handle(self, *args, username, email, password, **options):
        User = get_user_model()
        if User.objects.filter(username__iexact=username).exists():
            raise CommandError(f'There is already an account called "{username}".')
        
        if password is None:
            password = getpass("Password: ")
            if password != getpass("Password (again): "):
                raise CommandError("The passwords didn't match.")
            
        user = User(username=username, email=email, is_staff=True)
        try:
            validate_password(password, user)
        except ValidationError as error:
            raise CommandError(" ".join(error.messages))
        
        user.set_password(password)
        user.save()
        self.stdout.write(self.style.SUCCESS(f'Staff account "{username}" created. Sign in at /dashboard/login/.'))