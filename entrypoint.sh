#!/bin/sh

set -e

echo "Checking GDAL..."

if ! python -c "from django.contrib.gis.gdal import GDAL_VERSION" 2>/dev/null; then

    echo "Installing GIS dependencies..."

    export DEBIAN_FRONTEND=noninteractive

    apt-get update

    apt-get install -y --no-install-recommends \
        binutils \
        gdal-bin \
        libgdal-dev \
        libgeos-dev \
        libproj-dev

    ldconfig

    echo "GDAL installation completed."

fi

echo "Checking GDAL version..."

gdalinfo --version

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
    --error-logfile - \
    --log-level info
