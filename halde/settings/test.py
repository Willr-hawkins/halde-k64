"""
Settings for the test suite. Same as deve, with faster password hashing.
"""

from .dev import *

# Real password hashing is slow on purpose. Tests create users constantly.
# so use a fast hasher here. Never use this outside tests.
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]