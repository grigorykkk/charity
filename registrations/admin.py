from django.contrib import admin

from .models import Participant, Registration


class RegistrationInline(admin.TabularInline):
    model = Registration
    extra = 0
    autocomplete_fields = ('event',)
    show_change_link = True


@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display = ('name', 'email')
    search_fields = ('name', 'email')
    ordering = ('name',)
    list_per_page = 20
    inlines = (RegistrationInline,)


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ('id', 'event', 'user', 'registration_date', 'status')
    list_display_links = ('id', 'event')
    search_fields = ('event__title', 'user__name', 'user__email')
    list_filter = ('status', 'registration_date', 'event')
    ordering = ('-registration_date', '-pk')
    list_select_related = ('event', 'user')
    autocomplete_fields = ('event', 'user')
    date_hierarchy = 'registration_date'
    readonly_fields = ('id',)
    list_per_page = 20
