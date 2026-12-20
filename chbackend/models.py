from ckeditor.fields import RichTextField
from django.contrib.gis.db import models
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils.text import slugify


class BaseModel(models.Model):
    name = models.CharField(max_length=500, blank=True, null=True)
    english_name = models.CharField(max_length=500, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, blank=True, null=True)
    slug = models.SlugField(max_length=255, allow_unicode=True, unique=True,
                            blank=True, null=True)

    class Meta:
        abstract = True
        ordering = ['name']

    def save(self, *args, **kwargs):
        fields = kwargs.get('update_fields')
        if not self.slug and (fields is None or 'slug' in fields):
            base = slugify(self.name or self.english_name or '', allow_unicode=True)
            self.slug = None
            if base:
                limit = self._meta.get_field('slug').max_length
                others = type(self).objects.using(kwargs.get('using') or self._state.db)
                others = others.exclude(pk=self.pk)
                candidate = base[:limit]
                number = 1
                while others.filter(slug=candidate).exists():
                    number += 1
                    suffix = f'-{number}'
                    candidate = base[:limit-len(suffix)] + suffix
                self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name or self.english_name or f'{type(self).__name__} #{self.pk}'


class Category(BaseModel):
    icon = models.ImageField(upload_to='icons/', blank=True, null=True)

    class Meta(BaseModel.Meta):
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'


class City(BaseModel):
    province = models.CharField('استان', max_length=100, blank=True, default='', db_index=True)
    location = models.MultiPolygonField(srid=4326, null=True, blank=True)

    class Meta(BaseModel.Meta):
        verbose_name = 'City'
        verbose_name_plural = 'Cities'


class HistoricalPeriod(BaseModel):
    start_year = models.IntegerField(blank=True, null=True)
    end_year = models.IntegerField(blank=True, null=True)
    description = RichTextField(blank=True, null=True)
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, blank=True,
                               null=True, related_name='children')
    color = models.CharField(max_length=100, null=True, blank=True, validators=[
        RegexValidator(r'\A#[0-9a-fA-F]{6}\Z', 'رنگ باید مانند #D4AF37 باشد.')
    ])
    is_active = models.BooleanField(default=True)

    def clean(self):
        super().clean()
        errors = {}
        for field in ('start_year', 'end_year'):
            if getattr(self, field) == 0:
                errors[field] = 'سال صفر مجاز نیست.'
        if (self.start_year is not None and self.end_year is not None
                and self.start_year > self.end_year):
            errors['end_year'] = 'سال پایان نباید قبل از سال شروع باشد.'
        seen = {self.pk}
        node = self.parent_id
        while node is not None:
            if node in seen:
                errors['parent'] = 'این انتخاب باعث ایجاد چرخه در دوره‌ها می‌شود.'
                break
            seen.add(node)
            node = type(self).objects.filter(pk=node).values_list('parent_id', flat=True).first()
        if errors:
            raise ValidationError(errors)


class Place(BaseModel):
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    description = RichTextField(blank=True, null=True)
    city = models.ForeignKey(City, on_delete=models.SET_NULL, related_name='places',
                             blank=True, null=True)
    historical_period = models.ForeignKey(HistoricalPeriod, on_delete=models.SET_NULL,
                                          related_name='places', blank=True, null=True)
    active = models.BooleanField(default=True)
    location = models.PointField(geography=True, srid=4326, spatial_index=True,
                                 null=True, blank=True)
    boundary = models.MultiPolygonField(srid=4326, blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)
    construction_year = models.CharField(max_length=100, blank=True, null=True)
    wikidata_id = models.CharField(max_length=255, blank=True, null=True)
    osm_id = models.CharField(max_length=255, blank=True, null=True)
    osm_type = models.CharField(max_length=255, blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True)

    class Meta(BaseModel.Meta):
        verbose_name = 'Place'
        verbose_name_plural = 'Places'


class PlaceImage(models.Model):
    place = models.ForeignKey(Place, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='place_images/')
    caption = models.CharField(max_length=255, blank=True, null=True)
    alt_text = models.CharField(max_length=255, blank=True, null=True)
    is_cover = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-is_cover', 'sort_order', 'id']
        constraints = [models.UniqueConstraint(  # noqa: RUF012
            fields=['place'], condition=models.Q(is_cover=True),
            name='%(app_label)s_one_cover_per_place',
        )]

    def __str__(self):
        return self.caption or self.image.name or f'Image #{self.pk}'


class PlaceArticle(models.Model):
    place = models.ForeignKey(Place, on_delete=models.CASCADE, related_name='articles')
    title = models.CharField(max_length=255)
    content = RichTextField()
    meta_title = models.CharField(max_length=255, blank=True, null=True)
    meta_description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.title


class PlaceSource(models.Model):
    place = models.ForeignKey(Place, on_delete=models.CASCADE, related_name='source')
    source_name = models.CharField(max_length=255)
    external_id = models.CharField(max_length=255)
    source_url = models.URLField()
    license = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f'{self.source_name}: {self.external_id}'
