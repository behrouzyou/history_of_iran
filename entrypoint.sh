#!/bin/sh

set -e

export DEBIAN_FRONTEND=noninteractive

echo "Checking system dependencies..."

if ! python -c "from django.contrib.gis.gdal import GDAL_VERSION" 2>/dev/null; then

    echo "Installing system dependencies..."

    apt-get update

    xargs -r apt-get install -y --no-install-recommends < apt-requirements.txt

    ldconfig

    echo "System dependencies installed."

else

    echo "GDAL already installed."

fi

echo "Checking Django..."
python manage.py check

echo "Running migrations..."
python manage.py migrate --noinput

echo "Collecting static files..."
python manage.py collectstatic --noinput

echo "Starting Gunicorn..."

exec gunicorn A.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 2 \
    --timeout 120 \
    --access-logfile - \
    --error-logfile -
