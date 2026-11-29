#!/bin/sh
set -e

echo "[rombo] DEPLOY_TARGET=${DEPLOY_TARGET:-railway}"
echo "[rombo] settings=${DJANGO_SETTINGS_MODULE:-config.settings.prod}"

# Attente optionnelle de Postgres (Hetzner/compose). Sur Railway la DB est déjà up.
if [ -n "${DATABASE_URL:-}" ] && [ "${WAIT_FOR_DB:-0}" = "1" ]; then
  echo "[rombo] attente base de données…"
  python - <<'PY'
import os, time
from urllib.parse import urlparse
url = os.environ.get("DATABASE_URL", "")
if not url.startswith("postgres"):
    raise SystemExit(0)
try:
    import psycopg
except ImportError:
    raise SystemExit(0)
u = urlparse(url)
for i in range(30):
    try:
        with psycopg.connect(
            dbname=u.path.lstrip("/") or "postgres",
            user=u.username,
            password=u.password,
            host=u.hostname,
            port=u.port or 5432,
            connect_timeout=3,
        ):
            print("[rombo] database ok")
            break
    except Exception as exc:
        print(f"[rombo] db retry {i+1}/30: {exc}")
        time.sleep(2)
else:
    raise SystemExit("database unavailable")
PY
fi

python manage.py migrate --noinput
python manage.py seed_admin
python manage.py expire_bookings || true
python manage.py collectstatic --noinput

exec "$@"
