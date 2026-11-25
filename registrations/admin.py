from django.contrib import admin
from django.core.exceptions import ValidationError
from django.forms import BaseInlineFormSet

from .models import REGISTRATION_CONFLICT, Participant, Registration


class RegistrationInlineFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        active_slots = set()
        for form in self.forms:
            data = form.cleaned_data
            if data.get('DELETE') or data.get('status') != Registration.Status.ACTIVE or form.errors:
                continue
            slot = (data['event'].pk, data['registration_date'])
            if slot in active_slots:
                raise ValidationError(REGISTRATION_CONFLICT)
            active_slots.add(slot)


class RegistrationInline(admin.TabularInline):
    model = Registration
    formset = RegistrationInlineFormSet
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
