from .base import *

# ==============================================================================
# PRODUCTION CORE SETTINGS
# ==============================================================================

# Ensure DEBUG is strictly disabled in production environments
DEBUG = False

if env.bool("DJANGO_DEBUG", default=False):
    raise RuntimeError("Production cannot run with DEBUG enabled.")

# Specific allowed hosts for security restrictions
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS")

# Trusted origins for CSRF protection in cross-site requests
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])


# ==============================================================================
# SECURITY & SSL/TLS HARDENING
# ==============================================================================

# Force HTTPS redirection for all requests
SECURE_SSL_REDIRECT = True

# Secure cookies transmitted only via HTTPS
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# Prevent JavaScript access to session cookies (Mitigates XSS)
SESSION_COOKIE_HTTPONLY = True

# Cookie samesite policies to mitigate CSRF
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"

# HTTP Strict Transport Security (HSTS) configuration
SECURE_HSTS_SECONDS = 31536000  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True

# Content type and header protections
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
X_FRAME_OPTIONS = "DENY"

# Note: For production, HTTPS must be configured correctly at the reverse proxy
# or application server level (e.g., Nginx, Traefik, or Cloud Load Balancer).
