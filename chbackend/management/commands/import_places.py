import json
import re
from collections import Counter
from html import escape
from pathlib import Path

from django.contrib.gis.geos import Point
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.text import slugify

from ...models import Category, City, Place, PlaceSource


LABELS = {
    'yes': 'اثر تاریخی', 'ruins': 'ویرانه', 'castle': 'قلعه',
    'memorial': 'یادمان', 'archaeological_site': 'محوطه باستانی',
    'tomb': 'آرامگاه', 'monument': 'بنای یادبود', 'building': 'بنای تاریخی',
    'ab_anbar': 'آب‌انبار', 'آب_انبار': 'آب‌انبار', 'caravanserai': 'کاروانسرا',
    'fort': 'دژ', 'wayside_shrine': 'زیارتگاه بین‌راهی', 'house': 'خانه تاریخی',
    'bridge': 'پل', 'city_gate': 'دروازه شهر', 'tower': 'برج',
    'museum': 'موزه', 'attraction': 'جاذبه گردشگری', 'other': 'سایر',
}


def text(tags, *keys):
    for key in keys:
        value = tags.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def points(features, counts):
    seen = set()
    for feature in features:
        tags = feature.get('properties') or {}
        ref = tags.get('@id') or feature.get('id')
        geom = feature.get('geometry') or {}
        if not re.fullmatch(r'(node|way|relation)/[1-9][0-9]{0,18}', str(ref)):
            counts['invalid_id'] += 1
            continue
        if geom.get('type') != 'Point':
            counts['non_point'] += 1
            continue
        xy = geom.get('coordinates')
        if (not isinstance(xy, list) or len(xy) != 2 or
                not all(type(v) in (int, float) for v in xy) or
                not (-180 <= xy[0] <= 180 and -90 <= xy[1] <= 90)):
            counts['invalid_coordinates'] += 1
            continue
        if ref in seen:
            counts['duplicate'] += 1
            continue
        seen.add(ref)
        yield ref, tags, xy


class Command(BaseCommand):
    help = 'Import OSM GeoJSON points as unpublished places; never overwrite existing records.'

    def add_arguments(self, parser):
        parser.add_argument('path', type=Path)
        parser.add_argument('--dry-run', action='store_true', help='Validate and count without writing')
        parser.add_argument('--limit', type=int, help='Process the first N valid points')

    def handle(self, *args, **options):
        try:
            data = json.loads(options['path'].read_text(encoding='utf-8-sig'))
        except (OSError, ValueError) as exc:
            raise CommandError(str(exc)) from exc
        if (not isinstance(data, dict) or data.get('type') != 'FeatureCollection'
                or not isinstance(data.get('features'), list)):
            raise CommandError('Expected a GeoJSON FeatureCollection')
        limit = options['limit']
        if limit is not None and limit < 1:
            raise CommandError('--limit must be positive')
        counts = Counter()
        rows = list(points(data['features'], counts))[:limit]
        dry = options['dry_run']
        categories = {}
        with transaction.atomic():
            for ref, tags, xy in rows:
                kind, number = ref.split('/')
                if Place.objects.filter(osm_type=kind, osm_id=number).exists():
                    counts['existing'] += 1
                    continue
                key = text(tags, 'historic', 'tourism', 'man_made') or 'other'
                label = LABELS.get(key, key.replace('_', ' '))
                if label not in categories:
                    cat = Category.objects.filter(name=label).order_by('pk').first()
                    if cat is None:
                        counts['new_categories'] += 1
                        cat = Category(name=label, english_name=key.replace('_', ' '))
                        if not dry:
                            cat.save()
                    categories[label] = cat
                point = Point(*xy, srid=4326)
                city_name = text(tags, 'addr:city')
                cities = list(City.objects.filter(location__covers=point).order_by('pk')[:2])
                if not cities and city_name:
                    cities = list(City.objects.filter(location__isnull=True, name=city_name).order_by('pk')[:2])
                city = cities[0] if len(cities) == 1 else None
                if not city:
                    counts['without_city'] += 1
                name = text(tags, 'name:fa', 'name')
                english = text(tags, 'name:en')
                stem = slugify(name or english or '', allow_unicode=True)[:210]
                slug = f'{stem}-osm-{kind}-{number}'.lstrip('-')
                if not name and not english:
                    counts['unnamed'] += 1
                address = text(tags, 'addr:full') or '، '.join(filter(None, [
                    city_name, text(tags, 'addr:street'), text(tags, 'addr:housenumber')]))
                description = text(tags, 'description:fa', 'description')
                place = Place(
                    name=name, english_name=english, slug=slug, category=categories[label],
                    location=point, city=city, address=address[:255] or None,
                    description=escape(description) if description else None,
                    construction_year=text(tags, 'start_date'), wikidata_id=text(tags, 'wikidata'),
                    osm_type=kind, osm_id=number, is_published=False, is_verified=False,
                )
                for field in ('name', 'english_name', 'construction_year', 'wikidata_id'):
                    if len(getattr(place, field) or '') > Place._meta.get_field(field).max_length:
                        raise CommandError(f'{ref}: {field} is too long')
                if Place.objects.filter(slug=slug).exists():
                    raise CommandError(f'{ref}: slug already in use: {slug}')
                if not dry:
                    place.save()
                    PlaceSource.objects.create(
                        place=place, source_name='OpenStreetMap', external_id=ref,
                        source_url=f'https://www.openstreetmap.org/{ref}',
                        license='© OpenStreetMap contributors, ODbL 1.0',
                    )
                counts['would_create' if dry else 'created'] += 1
        self.stdout.write(self.style.SUCCESS(' | '.join(f'{k}: {v}' for k, v in counts.items()) or 'No rows'))
