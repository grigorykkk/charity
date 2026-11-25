from django import forms

from .models import Event, Organization


class EventForm(forms.ModelForm):
    organization_id = forms.ModelChoiceField(
        label='Организация', queryset=Organization.objects.all(),
        widget=forms.Select(attrs={'class': 'form-select'}),
    )

    class Meta:
        model = Event
        fields = ('title', 'organization_id', 'event_date', 'location', 'description')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'event_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
        }

    def save(self, commit=True):
        self.instance.organization = self.cleaned_data['organization_id']
        return super().save(commit=commit)
