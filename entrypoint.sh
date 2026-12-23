#!/bin/sh
apt-get update && apt-get install -y --no-install-recommends binutils libproj-dev gdal-bin libgdal-dev
python manage.py migrate --noinput
python manage.py collectstatic --noinput
exec gunicorn A.wsgi:application --bind 0.0.0.0:8000
