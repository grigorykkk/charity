from pathlib import Path

from django import forms

from .models import Event, Organization


class EventImageField(forms.ImageField):
    max_image_size = 5 * 1024 * 1024
    extensions = {'JPEG': {'.jpg', '.jpeg'}, 'PNG': {'.png'}, 'WEBP': {'.webp'}}

    def to_python(self, data):
        if data and data.size > self.max_image_size:
            raise forms.ValidationError('Размер фотографии не должен превышать 5 МБ.')
        image = super().to_python(data)
        if image and Path(image.name).suffix.lower() not in self.extensions.get(image.image.format, ()):
            raise forms.ValidationError('Загрузите фотографию в формате JPEG, PNG или WebP.')
        return image


class EventForm(forms.ModelForm):
    organization_id = forms.ModelChoiceField(
        label='Организация', queryset=Organization.objects.all(),
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    image = EventImageField(
        label='Фотография',
        required=False,
        help_text='JPEG, PNG или WebP, до 5 МБ.',
        widget=forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': '.jpg,.jpeg,.png,.webp'}),
    )

    class Meta:
        model = Event
        fields = ('title', 'organization_id', 'event_date', 'location', 'description', 'image')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'event_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
        }

    def save(self, commit=True):
        self.instance.organization = self.cleaned_data['organization_id']
        return super().save(commit=commit)
