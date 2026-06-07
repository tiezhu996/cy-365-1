#!/bin/bash
set -e

echo "Waiting for database to be ready..."
if [ -n "$DB_HOST" ]; then
    while ! python -c "
import sys
import psycopg2
try:
    conn = psycopg2.connect(
        host='$DB_HOST',
        port='${DB_PORT:-5432}',
        dbname='${DB_NAME:-app}',
        user='${DB_USER:-app}',
        password='${DB_PASSWORD:-app_pwd}'
    )
    conn.close()
    sys.exit(0)
except:
    sys.exit(1)
" 2>/dev/null; do
        echo "Database not ready, retrying in 2s..."
        sleep 2
    done
fi

echo "Running database migrations..."
python manage.py migrate --noinput

echo "Database migrations completed successfully"

echo "Starting server on port ${PORT:-29505}..."
exec gunicorn config.wsgi:application --bind "0.0.0.0:${PORT:-29505}" --workers 2
