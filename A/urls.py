from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.admin.views.decorators import staff_member_required
from django.db import connection
from django.http import HttpResponse, HttpResponseServerError
from django.urls import include, path,re_path
from drf_spectacular.views import (
   SpectacularAPIView,SpectacularRedocView,
   SpectacularSwaggerView,
)

from django.views.static import serve

from rest_framework import permissions

"""ایجاد عمدی خطای تقسیم بر صفر برای بررسی ثبت خطا در Sentry."""
@staff_member_required
def trigger_error(request):
    
   division_by_zero = 1 / 0

def readiness_view(request):
    try:
        """بررسی در دسترس‌بودن سرویس و اعلام آمادگی آن برای دریافت درخواست‌ها."""
        # تست اتصال زنده دیتابیس
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1;")
        return HttpResponse("ready", content_type="text/plain")
    except Exception as e:  # noqa: BLE001
        return HttpResponseServerError(f"Not Ready: {e!s}", content_type="text/plain")

urlpatterns = [
    # admin panel url
    path("admin/", admin.site.urls),
    
    # accounts urls
    # path("accounts/",include("accounts.urls")),
    path('front/',include('chfrontend.urls',namespace =   "chfrontend")),
    path('',include('chbackend.urls',namespace = "atlas")),
    

    #readiness
    path("is-ready",readiness_view),
    
    #sentry debug test
    path('sentry-debug/', trigger_error),
    
]


if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL,
                          document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL,
                          document_root=settings.MEDIA_ROOT)


    if getattr(settings, "PROFILER_TOOL", None) == "toolbar":
        urlpatterns += [
            path("__debug__/", include("debug_toolbar.urls")),
        ]
    elif getattr(settings, "PROFILER_TOOL", None) == "silk":
        urlpatterns += [
            path("silk/", include("silk.urls", namespace="silk")),
        ]



if settings.SHOW_SWAGGER:
        urlpatterns += [
            path('schema/', SpectacularAPIView.as_view(), name='schema'),
            path('swagger/', SpectacularSwaggerView.as_view(url_name='schema'),name='swagger-ui'),
            path('api/schema/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
        ]


if not settings.DEBUG and not settings.USE_ARVAN_STORAGE:
    urlpatterns += [
        re_path(
            r"^media/place_images/(?P<path>.*)$",
            serve,
            {
                "document_root": settings.MEDIA_ROOT / "place_images",
            },
        ),
    ]
