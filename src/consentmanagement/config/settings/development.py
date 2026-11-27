from .base import *

# ==============================================================================
# DEVELOPMENT CORE SETTINGS
# ==============================================================================

# Enable Django debug mode for detailed error reporting and local diagnostics
DEBUG = env.bool("DJANGO_DEBUG", default=True)

if not DEBUG:
    raise RuntimeError("Development settings require DJANGO_DEBUG=true.")

# Hosts/domain names that are allowed to serve this Django site
ALLOWED_HOSTS = env.list(
    "ALLOWED_HOSTS",
    default=["localhost", "127.0.0.1"],
)
