# نقش ایران — راه‌اندازی در پروژهٔ موجود

این بسته یک اپ Django است، نه پروژهٔ مستقل. فرض بر این است که GeoDjango، PostGIS، GDAL، Pillow، django-ckeditor، djangorestframework و djangorestframework-gis پروژهٔ خودتان فعال هستند. برای پاک‌سازی HTML قبل از نمایش نصب کنید:

    python -m pip install nh3

۱. از اپ و دیتابیس پشتیبان بگیرید. محتویات atlas را کنار models.py اپ موجود ادغام کنید؛ migrations قبلی را نگه دارید. اگر views.py یا urls.py دارید مسیرهای قبلی را حذف نکنید. لازم نیست نام اپ را عوض کنید. تنها تغییر مدل اضافه شدن City.province است. در serializers.py هم همین فیلد به خروجی شهر و شهر در جزئیات اضافه شده است. برای مدل و سریالایزر دقیقاً مطابق فایل‌های اولیه می‌توانید نسخه‌های داخل بسته را جایگزین کنید. پکیج را هم‌زمان به عنوان اپ دوم نصب نکنید.

۲. در settings.py اپ خودتان و django.contrib.staticfiles باید در INSTALLED_APPS باشند و در تنظیمات قالب Django گزینه APP_DIRS برابر True باشد. نمونه تنظیم فایل‌ها:

    STATIC_URL = '/static/'
    MEDIA_URL = '/media/'
    MEDIA_ROOT = BASE_DIR / 'media'

۳. در urls.py اصلی به جای your_app مسیر واقعی اپ را بنویسید. app_name داخل urls.py اپ باید atlas بماند چون قالب‌ها از همین namespace استفاده می‌کنند.

    from django.conf import settings
    from django.conf.urls.static import static
    from django.urls import include, path

    urlpatterns += [path('', include('your_app.urls'))]
    if settings.DEBUG:
        urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

اگر مسیر ریشه از قبل تعریف شده آن را ادغام یا یک پیشوند جدا انتخاب کنید. در سرور واقعی MEDIA و STATIC را با وب‌سرور یا سرویس فایل ارائه کنید و collectstatic را اجرا کنید.

۴. اجرا (your_app را با app label جایگزین کنید):

    python manage.py makemigrations your_app
    python manage.py migrate
    python manage.py check
    python manage.py runserver

۵. استان شهرهای قبلی را در City.province وارد کنید؛ اگر فرم ادمین fields محدود دارد province را هم اضافه کنید. نام استان‌ها را یکسان ثبت کنید. برای نمایش روی نقشه Place باید active و is_published و دارای location معتبر باشد. ورودی Point به ترتیب طول و عرض جغرافیایی است. عکس‌ها از PlaceImage با ترتیب مدل می‌آیند. دوره از historical_period است نه تبدیل حدسی construction_year متنی.

۶. آدرس‌ها: /، /places/، /places/1/، /periods/، /about/، /api/places/ و /api/places/1/ (عدد نمونه را با کلید واقعی جایگزین کنید). اگر DRF پروژه الزام ورود دارد، دسترسی API عمومی را مطابق سیاست پروژه تنظیم کنید. در صورت فعال بودن pagination سراسری، نمای نقشه عمداً کل مجموعه را یکجا برمی‌گرداند.

۷. برای موقعیت‌یابی HTTPS یا localhost و مجوز کاربر لازم است. فاصله مستقیم است نه مسیر رانندگی. لایه‌های OSM و Esri اینترنت می‌خواهند. پیش از انتشار، شرایط استفاده، انتساب منابع تصویر و مجوز سرویس نقشه را برای حجم و نوع استفادهٔ خود بررسی کنید. فونت وب اختیاری از Google Fonts بارگیری می‌شود. عکس تچر با اعتبار و مجوز در صفحهٔ درباره ما، و مجوز Leaflet در static/atlas/LICENSE قرار دارند.
