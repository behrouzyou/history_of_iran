from django.contrib import admin
from django.contrib.gis.admin import GISModelAdmin
from django.utils.html import format_html
from leaflet.admin import LeafletGeoAdmin

from .models import (
    Category,
    City,
    HistoricalPeriod,
    Place,
    PlaceArticle,
    PlaceImage,
    PlaceSource,
)


class CustomGeoAdmin(LeafletGeoAdmin):
    LEAFLET_WIDGET_ATTRS ={  # noqa: RUF012
        'attrs':{
            'default_zoom':4,
            'default_lat':34.2022718,  
            'default_lon':51.623985,
            'zoom_control':True,
            
        }
    }
    class Meta:
        abstract = True
class BaseAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'english_name', 'slug')
    list_display_links = ('id', 'name')
    search_fields = ('name', 'english_name', 'slug')
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 30
    
    class Meta:
        abstract = True




@admin.register(Category)
class CategoryAdmin(BaseAdmin):
    pass


@admin.register(City)
class CityAdmin(BaseAdmin, CustomGeoAdmin):
    pass


@admin.register(HistoricalPeriod)
class HistoricalPeriodAdmin(BaseAdmin):
    list_display = ('id', 'name', 'parent', 'start_year', 'end_year', 'color', 'is_active')
    list_filter = ('is_active', 'parent')
    list_select_related = ('parent',)
    autocomplete_fields = ('parent',)
    ordering = ('start_year', 'name')


@admin.display(description='Preview')
def preview(obj):
    if obj and obj.image:
        return format_html('<img src="{}" width="96" loading="lazy" alt="{}">',
                           obj.image.url, obj.alt_text or '')
    return '—'


class PlaceImageInline(admin.TabularInline):
    model = PlaceImage
    extra = 0
    readonly_fields = (preview,)
    fields = (preview, 'image', 'caption', 'alt_text', 'is_cover', 'sort_order')


class PlaceArticleInline(admin.StackedInline):
    model = PlaceArticle
    extra = 0
    show_change_link = True


class PlaceSourceInline(admin.TabularInline):
    model = PlaceSource
    extra = 0


@admin.register(Place)
class PlaceAdmin(BaseAdmin, CustomGeoAdmin):
    list_display = ('id', 'name', 'category', 'city', 'historical_period',
                    'active', 'is_verified', 'is_published')
   
    list_filter = ('active', 'is_verified', 'is_published', 'category', 'historical_period')
    search_fields = BaseAdmin.search_fields + ('city__name', 'address', '=osm_id', '=wikidata_id')
    list_select_related = ('category', 'city', 'historical_period')
    autocomplete_fields = ('category', 'city', 'historical_period')
    inlines = (PlaceImageInline, PlaceArticleInline, PlaceSourceInline)
    fieldsets = (
        ('مشخصات', {'fields': ('name', 'english_name', 'slug', 'category',
                               'historical_period', 'construction_year', 'description')}),
        ('موقعیت', {'fields': ('city', 'address', 'location', 'boundary')}),
        ('شناسه‌های خارجی', {'fields': ('osm_type', 'osm_id', 'wikidata_id')}),
        ('وضعیت', {'fields': ('active', 'is_verified', 'is_published',
                             'created_at', 'updated_at')}),
    )
    actions = [  # noqa: RUF012
        'make_published',
        'make_unpublished',
        'make_verified',
        'make_active',
        'make_inactive',
        'publish_on_map'
    ]
    @admin.action(description='🌍 فعال‌سازی و انتشار روی نقشه')
    def publish_on_map(self, request, queryset):
        updated = queryset.filter(
            location__isnull=False
        ).exclude(
            active=True,
            is_published=True
        ).update(
            active=True,
            is_published=True
        )

        self.message_user(
            request,
            f'{updated} بنا برای نمایش روی نقشه فعال و منتشر شد.'
        )


    @admin.action(description='🟢 انتشار بناهای انتخاب‌شده')
    def make_published(self, request, queryset):
        updated = queryset.filter(
            is_published=False
        ).update(is_published=True)

        self.message_user(request, f'{updated} بنا منتشر شد.')


    @admin.action(description='🔴 لغو انتشار بناهای انتخاب‌شده')
    def make_unpublished(self, request, queryset):
        updated = queryset.filter(
            is_published=True
        ).update(is_published=False)

        self.message_user(request, f'انتشار {updated} بنا لغو شد.')


    @admin.action(description='✅ تأیید بناهای انتخاب‌شده')
    def make_verified(self, request, queryset):
        updated = queryset.filter(
            is_verified=False
        ).update(is_verified=True)

        self.message_user(request, f'{updated} بنا تأیید شد.')


    @admin.action(description='فعال‌سازی بناهای انتخاب‌شده')
    def make_active(self, request, queryset):
        updated = queryset.filter(
            active=False
        ).update(active=True)

        self.message_user(request, f'{updated} بنا فعال شد.')


    @admin.action(description='غیرفعال‌سازی بناهای انتخاب‌شده')
    def make_inactive(self, request, queryset):
        updated = queryset.filter(
            active=True
        ).update(active=False)

        self.message_user(request, f'{updated} بنا غیرفعال شد.')


@admin.register(PlaceImage)
class PlaceImageAdmin(admin.ModelAdmin):
    list_display = ('id', preview, 'place', 'is_cover', 'sort_order')
    readonly_fields = (preview,)
    list_filter = ('is_cover',)
    autocomplete_fields = ('place',)
    list_select_related = ('place',)
    search_fields = ('place__name', 'caption', 'alt_text')


@admin.register(PlaceArticle)
class PlaceArticleAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'place')
    autocomplete_fields = ('place',)
    list_select_related = ('place',)
    search_fields = ('title', 'place__name', 'meta_title')


@admin.register(PlaceSource)
class PlaceSourceAdmin(admin.ModelAdmin):
    list_display = ('id', 'source_name', 'place', 'external_id', 'license')
    autocomplete_fields = ('place',)
    list_select_related = ('place',)
    search_fields = ('place__name', 'source_name', 'external_id')
