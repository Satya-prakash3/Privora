
from .base import *

DEBUG = env.bool("DJANGO_DEBUG", default=True)

if not DEBUG:
    raise RuntimeError(
        "Development settings require DJANGO_DEBUG=true."
    )

ALLOWED_HOSTS = env.list(
    "ALLOWED_HOSTS",
    default=["localhost", "127.0.0.1"],
)
