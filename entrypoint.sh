#!/bin/bash

set -e

echo "Waiting for PostgreSQL..."
while ! pg_isready -h db -p 5432 -U delidetalles > /dev/null 2>&1; do
    sleep 1
done
echo "PostgreSQL ready"

python manage.py migrate --noinput
python manage.py collectstatic --noinput --clear

exec "$@"
