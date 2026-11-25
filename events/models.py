from uuid import uuid4

from django.db import models
from django.urls import reverse

from .slugs import latin_slug


class Organization(models.Model):
    name = models.CharField('название', max_length=200)
    description = models.TextField('описание', blank=True)
    contact_email = models.EmailField('контактная почта', blank=True)

    class Meta:
        verbose_name = 'организация'
        verbose_name_plural = 'организации'
        ordering = ('name', 'pk')

    def __str__(self):
        return self.name


class Event(models.Model):
    organization = models.ForeignKey(
        Organization, on_delete=models.PROTECT, related_name='events',
        verbose_name='организация',
    )
    title = models.CharField('название', max_length=250)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    legacy_slug = models.CharField(max_length=220, unique=True, null=True, editable=False)
    description = models.TextField('описание', blank=True)
    event_date = models.DateField('дата мероприятия')
    location = models.CharField('место проведения', max_length=200)
    image = models.ImageField('фотография', upload_to='events/', blank=True)

    class Meta:
        verbose_name = 'мероприятие'
        verbose_name_plural = 'мероприятия'
        ordering = ('event_date', 'pk')

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            title_slug = latin_slug(self.title)[:180].rstrip('-') or 'event'
            self.slug = f'{title_slug}-{uuid4().hex}'
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('events:slug_detail', kwargs={'slug': self.slug})
