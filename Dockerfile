FROM python:3.13-slim-trixie
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY apt-requirements.txt ./
RUN apt-get update && tr -d '\r' < apt-requirements.txt | xargs apt-get install -y --no-install-recommends gcc libpq-dev && rm -rf /var/lib/apt/lists/*
COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt && python -c 'from django.contrib.gis.gdal import GDAL_VERSION; from django.contrib.gis.geos import Point; print(GDAL_VERSION, Point(0,0))'
COPY . .
RUN tr -d '\r' < entrypoint.sh > /usr/local/bin/start-app && sh -n /usr/local/bin/start-app
EXPOSE 8000
CMD ["sh", "/usr/local/bin/start-app"]
