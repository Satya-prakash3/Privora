
from .base import *

DEBUG = False

if env.bool("DJANGO_DEBUG", default=False):
    raise RuntimeError("Production cannot run with DEBUG enabled.")

ALLOWED_HOSTS = env.list("ALLOWED_HOSTS")

CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])

SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"

SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"

X_FRAME_OPTIONS = "DENY"


# For production, HTTPS must be configured correctly at the reverse proxy or application server. We'll configure trusted proxy handling, database TLS, secret management and deployment networking when we build the on-premises deployment.

# Step 7 — Update Django entry points

# We need all Django entry points to use the same settings package.

### `manage.py`

# Replace its contents with:

# <CodeBlock language="python" editable>
#!/usr/bin/env python
import os
import sys


def main():
    os.environ.setdefault(
        "DJANGO_SETTINGS_MODULE",
        "consentmanagement.config.settings.development",
    )

    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
