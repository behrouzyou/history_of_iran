from django.core.exceptions import ValidationError as ModelValidationError
from rest_framework import serializers
from rest_framework_gis.fields import GeometryField
from rest_framework_gis.serializers import GeoFeatureModelSerializer

from .models import (Category, City, HistoricalPeriod, Place, PlaceArticle,
                     PlaceImage, PlaceSource)


BASE = ('id', 'name', 'english_name', 'slug', 'created_at', 'updated_at')


class BaseSerializer(serializers.ModelSerializer):
    class Meta:
        fields = BASE
        read_only_fields = ('slug', 'created_at', 'updated_at')


class CategorySerializer(BaseSerializer):
    class Meta(BaseSerializer.Meta):
        model = Category
        fields = BASE + ('icon',)


class CitySerializer(BaseSerializer):
    location = GeometryField(required=False, allow_null=True)

    class Meta(BaseSerializer.Meta):
        model = City
        fields = BASE + ('province', 'location')

    def validate_location(self, value):
        return validate_geometry(value, 'MultiPolygon')


def validate_geometry(value, expected):
    if value is None:
        return None
    if value.geom_type != expected or value.empty or not value.valid:
        raise serializers.ValidationError(f'Expected a valid {expected}.')
    if value.srid not in (None, 4326) or value.hasz:
        raise serializers.ValidationError('Use 2D WGS84 coordinates (EPSG:4326).')
    value.srid = 4326
    west, south, east, north = value.extent
    if not (-180 <= west <= east <= 180 and -90 <= south <= north <= 90):
        raise serializers.ValidationError('Invalid longitude or latitude.')
    return value


class HistoricalPeriodSerializer(BaseSerializer):
    class Meta(BaseSerializer.Meta):
        model = HistoricalPeriod
        fields = BASE + ('start_year', 'end_year', 'description', 'parent',
                         'color', 'is_active')

    def validate(self, attrs):
        period = HistoricalPeriod(pk=getattr(self.instance, 'pk', None))
        for key in ('start_year', 'end_year', 'parent'):
            if key in attrs:
                setattr(period, key, attrs[key])
            elif self.instance is not None:
                setattr(period, key, getattr(self.instance, key))
        try:
            period.clean()
        except ModelValidationError as exc:
            raise serializers.ValidationError(exc.message_dict) from exc
        return attrs


class PlaceImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlaceImage
        fields = ('id', 'place', 'image', 'caption', 'alt_text', 'is_cover', 'sort_order')
        validators = []  # Validate conditional uniqueness explicitly for PATCH too.

    def validate(self, attrs):
        if attrs.get('is_cover', getattr(self.instance, 'is_cover', False)):
            place = attrs.get('place') or getattr(self.instance, 'place', None)
            covers = PlaceImage.objects.filter(place=place, is_cover=True)
            if covers.exclude(pk=getattr(self.instance, 'pk', None)).exists():
                raise serializers.ValidationError({'is_cover': 'این مکان تصویر اصلی دارد.'})
        return attrs


class PlaceArticleSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlaceArticle
        fields = ('id', 'place', 'title', 'content', 'meta_title', 'meta_description')


class PlaceSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlaceSource
        fields = ('id', 'place', 'source_name', 'external_id', 'source_url', 'license')


class PlaceSerializer(BaseSerializer):
    location = GeometryField(required=False, allow_null=True)
    boundary = GeometryField(required=False, allow_null=True)

    class Meta(BaseSerializer.Meta):
        model = Place
        fields = BASE + ('category', 'city', 'historical_period', 'description',
                         'location', 'boundary', 'address', 'construction_year',
                         'wikidata_id', 'osm_id', 'osm_type', 'active',
                         'is_verified', 'is_published')
        read_only_fields = BaseSerializer.Meta.read_only_fields + (
            'active', 'is_verified', 'is_published',
        )

    def validate_location(self, value):
        return validate_geometry(value, 'Point')

    def validate_boundary(self, value):
        return validate_geometry(value, 'MultiPolygon')


class PlaceDetailSerializer(PlaceSerializer):
    location = GeometryField(read_only=True)
    boundary = GeometryField(read_only=True)
    category = CategorySerializer(read_only=True)
    city = serializers.SerializerMethodField()
    historical_period = HistoricalPeriodSerializer(read_only=True)
    images = PlaceImageSerializer(many=True, read_only=True)
    articles = PlaceArticleSerializer(many=True, read_only=True)
    sources = PlaceSourceSerializer(source='source', many=True, read_only=True)

    class Meta(PlaceSerializer.Meta):
        fields = PlaceSerializer.Meta.fields + ('images', 'articles', 'sources')
        read_only_fields = fields

    def get_city(self, obj):
        if not obj.city_id:
            return None
        return {'id': obj.city_id, 'name': obj.city.name, 'slug': obj.city.slug, 'province': obj.city.province}


class PlaceMapSerializer(GeoFeatureModelSerializer):
    """Read endpoint: filter active, published places with a location in the view."""
    location = GeometryField(read_only=True)
    summary = serializers.SerializerMethodField()

    class Meta:
        model = Place
        geo_field = 'location'
        fields = ('id', 'name', 'slug', 'location', 'category', 'city',
                  'historical_period', 'summary')
        read_only_fields = fields

    def get_summary(self, obj):
        from django.utils.html import strip_tags
        from django.utils.text import Truncator
        text = ' '.join(strip_tags(obj.description or '').split())
        return Truncator(text).chars(160)
