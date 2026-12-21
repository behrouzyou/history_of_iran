from pathlib import Path
from django.conf import settings
from chbackend.models import PlaceImage
import random

from django.core.management.base import BaseCommand
from django.db import transaction

from chbackend.models import (
    Place,
    Category,
    City,
    HistoricalPeriod,
)


DESCRIPTIONS = [
    "این بنای تاریخی یکی از آثار ارزشمند معماری و میراث فرهنگی ایران است. اطلاعات این بخش به صورت آزمایشی ثبت شده است.",
    "این مکان تاریخی نمایانگر بخشی از تاریخ و تمدن ایران بوده و از نظر معماری و فرهنگی اهمیت دارد. این اطلاعات موقت هستند.",
    "این اثر تاریخی از جاذبه‌های فرهنگی ایران محسوب می‌شود و می‌تواند مورد توجه علاقه‌مندان به تاریخ و گردشگری قرار گیرد.",
    "این مجموعه تاریخی دارای ارزش فرهنگی و معماری است. توضیحات فعلی صرفاً برای تکمیل آزمایشی اطلاعات وب‌سایت درج شده‌اند.",
]

YEARS = [
    "دوره باستان",
    "دوره اسلامی",
    "قرن پنجم هجری",
    "قرن هفتم هجری",
    "قرن دهم هجری",
    "قرن دوازدهم هجری",
    "نامشخص",
]
def add_sample_image(place):
    image_path = Path(settings.MEDIA_ROOT) / "place_images" / "sample.jpg"

    if not image_path.exists():
        return False

    # اگر تصویر کاور دارد، تصویر جدید اضافه نکن
    if place.images.filter(is_cover=True).exists():
        return False

    PlaceImage.objects.create(
        place=place,
        image="place_images/sample.jpg",
        caption=f"تصویر نمونه {place.name}",
        alt_text=f"تصویر بنای تاریخی {place.name}",
        is_cover=True,
        sort_order=0,
    )

    return True

class Command(BaseCommand):
    help = "Fill empty Place fields with temporary mock data"

    def add_arguments(self, parser):
        parser.add_argument(
            "--overwrite",
            action="store_true",
            help="Overwrite existing text fields",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Preview changes without saving",
        )
        parser.add_argument(
            "--seed",
            type=int,
            default=42,
        )

    def handle(self, *args, **options):
        random.seed(options["seed"])

        overwrite = options["overwrite"]
        dry_run = options["dry_run"]

        categories = list(Category.objects.all())
        cities = list(City.objects.all())
        periods = list(HistoricalPeriod.objects.filter(is_active=True))

        places = Place.objects.all().order_by("id")

        updated = 0
        batch = []

        for place in places.iterator(chunk_size=500):

            changed = False
            add_sample_image(place)
            # Description
            if overwrite or not place.description:
                place.description = (
                    "<p>[MOCK DATA] "
                    + random.choice(DESCRIPTIONS)
                    + "</p>"
                )
                changed = True

            # Address
            if overwrite or not place.address:
                city_name = (
                    place.city.name
                    if place.city_id
                    else "نامشخص"
                )

                place.address = (
                    f"[MOCK] محدوده مرکزی شهر {city_name}"
                )
                changed = True

            # Construction year
            if overwrite or not place.construction_year:
                place.construction_year = random.choice(YEARS)
                changed = True

            # Category
            if place.category_id is None and categories:
                place.category = random.choice(categories)
                changed = True

            # City
            if place.city_id is None and cities:
                place.city = random.choice(cities)
                changed = True

            # Historical period
            if place.historical_period_id is None and periods:
                place.historical_period = random.choice(periods)
                changed = True

            if changed:
                batch.append(place)

            if len(batch) >= 500:
                if not dry_run:
                    with transaction.atomic():
                        Place.objects.bulk_update(
                            batch,
                            [
                                "description",
                                "address",
                                "construction_year",
                                "category",
                                "city",
                                "historical_period",
                            ],
                            batch_size=500,
                        )

                updated += len(batch)
                batch.clear()

        if batch:
            if not dry_run:
                Place.objects.bulk_update(
                    batch,
                    [
                        "description",
                        "address",
                        "construction_year",
                        "category",
                        "city",
                        "historical_period",
                    ],
                    batch_size=500,
                )

            updated += len(batch)

        if dry_run:
            self.stdout.write(
                self.style.WARNING(
                    f"DRY RUN: {updated} records would be updated."
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Successfully updated {updated} places."
                )
            )
