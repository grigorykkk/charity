from django.contrib import admin
from django.db import models

from .forms import EventImageField
from .models import Event, Organization


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ('name', 'contact_email')
    search_fields = ('name', 'contact_email')
    ordering = ('name',)
    list_per_page = 20


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    formfield_overrides = {models.ImageField: {'form_class': EventImageField}}
    list_display = ('title', 'organization', 'event_date', 'location')
    list_display_links = ('title',)
    search_fields = ('title', 'location', 'organization__name')
    list_filter = ('event_date', 'organization')
    list_select_related = ('organization',)
    ordering = ('-event_date', 'title')
    date_hierarchy = 'event_date'
    list_per_page = 20
