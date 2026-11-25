from django import forms
from django.utils import timezone

from events.models import Event

from .models import REGISTRATION_CONFLICT, Participant, Registration


SORT_OPTIONS = {
    'oldest': ('Сначала ранние', 'registration_date'),
    'newest': ('Сначала поздние', '-registration_date'),
    'event': ('По мероприятию', 'event__title'),
}


def date_input():
    return forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date', 'class': 'form-control'})


class RegistrationFilterForm(forms.Form):
    q = forms.CharField(
        label='Мероприятие или участник', required=False, max_length=250,
        widget=forms.TextInput(attrs={'type': 'search', 'class': 'form-control'}),
    )
    event = forms.ModelChoiceField(
        label='Мероприятие', queryset=Event.objects.all(), required=False,
        widget=forms.Select(attrs={'class': 'form-select'}), empty_label='Все мероприятия',
    )
    user = forms.ModelChoiceField(
        label='Участник', queryset=Participant.objects.all(), required=False,
        widget=forms.Select(attrs={'class': 'form-select'}), empty_label='Все участники',
    )
    status = forms.ChoiceField(
        label='Статус', choices=[('all', 'Все'), *Registration.Status.choices],
        initial=Registration.Status.ACTIVE, required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    order = forms.ChoiceField(
        label='Сортировка', choices=[(key, value[0]) for key, value in SORT_OPTIONS.items()],
        initial='oldest', required=False, widget=forms.Select(attrs={'class': 'form-select'}),
    )
    date = forms.DateField(
        label='Дата регистрации', required=False, input_formats=['%Y-%m-%d'],
        widget=date_input(), error_messages={'invalid': 'Дата должна быть в формате ГГГГ-ММ-ДД.'},
    )


class RegistrationForm(forms.ModelForm):
    class Meta:
        model = Registration
        fields = ('event', 'user', 'registration_date')
        labels = {'event': 'Мероприятие', 'user': 'Участник', 'registration_date': 'Дата регистрации'}
        widgets = {
            'event': forms.Select(attrs={'class': 'form-select'}),
            'user': forms.Select(attrs={'class': 'form-select'}),
            'registration_date': date_input(),
        }
        help_texts = {'registration_date': 'Выберите сегодняшнюю или будущую дату.'}

    def clean_registration_date(self):
        registration_date = self.cleaned_data['registration_date']
        if registration_date < timezone.localdate():
            raise forms.ValidationError('Дата регистрации не может быть в прошлом.')
        return registration_date

    def clean(self):
        cleaned_data = super().clean()
        if {'event', 'registration_date'} <= cleaned_data.keys() and self.conflicting_registrations().exists():
            raise forms.ValidationError(REGISTRATION_CONFLICT)
        return cleaned_data

    def conflicting_registrations(self):
        return Registration.objects.active().for_date(
            self.cleaned_data['registration_date'],
        ).filter(event=self.cleaned_data['event']).exclude(pk=self.instance.pk)
