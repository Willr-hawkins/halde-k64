"""
Local development settings.
"""

from .base import *

DEBUG = True

# Any host, so a phone on the same Wi-Fi can open the site at the Mac's IP
# (e.g. http://192.168.1.23:8000 with `runserver 0.0.0.0:8000`). Dev only.
ALLOWED_HOSTS = ["*"]

# Print emails to the terminal instead of sending them
MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.console.EmailBackend",
    },
}
DEFAULT_FROM_EMAIL = "Halde <hello@halde.local>"