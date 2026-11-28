import os

from .base import *  # noqa: F401,F403

# Respecte .env — utile pour un test Railway (DEBUG=True)
DEBUG = os.getenv("DJANGO_DEBUG", "False").lower() in ("1", "true", "yes")

DEPLOY_TARGET = os.getenv("DEPLOY_TARGET", "railway").lower()

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
USE_X_FORWARDED_HOST = True

SECURE_SSL_REDIRECT = os.getenv("SECURE_SSL_REDIRECT", "True").lower() in ("1", "true", "yes")
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_HSTS_SECONDS = 0 if DEBUG else 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = not DEBUG
SECURE_HSTS_PRELOAD = not DEBUG
SECURE_CONTENT_TYPE_NOSNIFF = True

_extra_hosts = []
if DEPLOY_TARGET == "railway":
    _extra_hosts.extend(
        [
            ".railway.app",
            "healthcheck.railway.app",
        ]
    )
    railway_domain = os.getenv("RAILWAY_PUBLIC_DOMAIN", "").strip()
    if railway_domain:
        _extra_hosts.append(railway_domain)

for h in _extra_hosts:
    if h and h not in ALLOWED_HOSTS:  # noqa: F405
        ALLOWED_HOSTS.append(h)  # noqa: F405

_csrf = [
    o.strip()
    for o in os.getenv("CSRF_TRUSTED_ORIGINS", "").split(",")
    if o.strip()
]
if DEPLOY_TARGET == "railway" and not _csrf:
    _csrf = ["https://*.railway.app"]
CSRF_TRUSTED_ORIGINS = _csrf

_use_redis = os.getenv("USE_REDIS_CACHE", "1").lower() in ("1", "true", "yes")
if _use_redis and REDIS_URL:  # noqa: F405
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.redis.RedisCache",
            "LOCATION": REDIS_URL,  # noqa: F405
        }
    }
else:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": "rombo-prod",
        }
    }
