# management/commands/load_provinces.py
from django.core.management.base import BaseCommand
from django.contrib.gis.geos import MultiPolygon, Polygon
from chbackend.models import City
from chbackend.data.provinces import PROVINCES


class Command(BaseCommand):
    help = 'بارگذاری استان‌های ایران در مدل City'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='حذف استان‌های قبلی قبل از بارگذاری',
        )
        parser.add_argument(
            '--with-boundary',
            action='store_true',
            help='ایجاد مرز تقریبی (MultiPolygon) برای هر استان',
        )

    def handle(self, *args, **options):
        if options['clear']:
            deleted, _ = City.objects.all().delete()
            self.stdout.write(self.style.WARNING(f'{deleted} رکورد حذف شد.'))

        created_count = 0
        updated_count = 0

        for item in PROVINCES:
            lat, lon = item['center']

            # ساخت مرز تقریبی (یک مربع ۰.۵ درجه‌ای حول مرکز) در صورت درخواست
            boundary = None
            if options['with_boundary']:
                d = 0.5
                poly = Polygon([
                    (lon - d, lat - d),
                    (lon + d, lat - d),
                    (lon + d, lat + d),
                    (lon - d, lat + d),
                    (lon - d, lat - d),
                ])
                boundary = MultiPolygon(poly, srid=4326)

            obj, created = City.objects.update_or_create(
                name=item['name'],
                defaults={
                    'english_name': item['english_name'],
                    'province': item['province'],
                    'location': boundary,
                },
            )

            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'✓ {obj.name} ایجاد شد'))
            else:
                updated_count += 1
                self.stdout.write(f'↻ {obj.name} به‌روزرسانی شد')

        self.stdout.write(self.style.SUCCESS(
            f'\nپایان: {created_count} ایجاد، {updated_count} به‌روزرسانی'
        ))