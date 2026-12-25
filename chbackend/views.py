import nh3
from django.db.models import Exists, OuterRef
from django.views.decorators.cache import cache_page
from django.shortcuts import render, get_object_or_404
from django.urls import reverse
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import Place, PlaceImage, HistoricalPeriod
from .serializers import PlaceMapSerializer, PlaceDetailSerializer


def public():
    return Place.objects.filter(active=True, is_published=True).select_related(
        'city', 'category', 'historical_period').prefetch_related('images')


@cache_page(60, key_prefix='atlas-home-v2')
def home(request):
    images = PlaceImage.objects.filter(place_id=OuterRef('pk'))
    featured = (Place.objects.filter(Exists(images), active=True, is_published=True)
                .select_related('city', 'category')
                .only('name', 'english_name', 'city__name', 'city__english_name',
                      'category__name', 'category__english_name')
                .prefetch_related('images').order_by('-updated_at', 'pk')[:3])
    return render(request, 'atlas/home.html', {'featured': featured})


def periods(request):
    rows = HistoricalPeriod.objects.filter(is_active=True).order_by('start_year')
    return render(request, 'atlas/periods.html', {'periods': rows})


class MarkerSerializer(PlaceMapSerializer):
    label = serializers.SerializerMethodField()
    province = serializers.SerializerMethodField()
    kind = serializers.StringRelatedField(source='category')
    era = serializers.StringRelatedField(source='historical_period')
    photo = serializers.SerializerMethodField()
    url = serializers.SerializerMethodField()

    class Meta(PlaceMapSerializer.Meta):
        fields = PlaceMapSerializer.Meta.fields + ('label', 'province', 'kind', 'era', 'photo', 'url')
        read_only_fields = fields

    def get_label(self, obj):
        return str(obj)

    def get_province(self, obj):
        return obj.city.province.strip() if obj.city_id else ''

    def get_photo(self, obj):
        return next((i.image.url for i in obj.images.all() if i.image), None)

    def get_url(self, obj):
        return reverse('atlas:detail', args=[obj.pk])


@api_view(['GET'])
@permission_classes([AllowAny])
def markers(request):
    rows = public().filter(location__isnull=False).defer('boundary', 'city__location')
    return Response(MarkerSerializer(rows, many=True).data)


def details(pk):
    return get_object_or_404(public().prefetch_related('articles', 'source'), pk=pk)


@api_view(['GET'])
@permission_classes([AllowAny])
def api_detail(request, pk):
    return Response(PlaceDetailSerializer(details(pk), context={'request': request}).data)


def detail(request, pk):
    place = details(pk)
    coords = None
    if place.location and not place.location.empty:
        coords = [place.location.y, place.location.x]
    articles = [(a.title, nh3.clean(a.content)) for a in place.articles.all()]
    return render(request, 'atlas/detail.html', {
        'place': place, 'coords': coords, 'articles': articles,
        'description': nh3.clean(place.description or ''),
    })
