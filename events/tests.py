from io import BytesIO
from tempfile import TemporaryDirectory
from urllib.parse import quote

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import Event, Organization


class EventTests(TestCase):
    def test_event_creation_validates_input_and_keeps_both_detail_routes(self):
        organization = Organization.objects.create(name='Фонд')
        data = {
            'title': 'Акция', 'location': 'Парк',
            'event_date': '2026-05-01', 'organization_id': organization.pk,
        }
        url = reverse('events:create')
        response = self.client.post(url, {**data, 'event_date': '2026-05-99'})
        self.assertTrue(response.context['form'].errors)
        self.assertFalse(Event.objects.exists())

        self.assertRedirects(self.client.post(url, data), reverse('events:list'))
        event = Event.objects.get()
        self.assertTrue(event.slug.startswith('aktsiya-'))
        self.assertNotIn('%', event.get_absolute_url())
        self.assertContains(self.client.get(event.get_absolute_url()), event.title)
        self.assertContains(self.client.get(reverse('events:detail', args=[event.pk])), event.title)
        self.assertEqual(self.client.get(reverse('events:detail', args=[event.pk + 1])).status_code, 404)
        Event.objects.filter(pk=event.pk).update(legacy_slug='акция')
        self.assertRedirects(
            self.client.get(f'/events/detail/{quote("акция")}/'),
            event.get_absolute_url(),
            status_code=301,
        )

    def test_event_image_upload_validation_and_admin_replacement(self):
        organization = Organization.objects.create(name='Фонд')
        data = {
            'title': 'Акция', 'location': 'Парк', 'description': '',
            'event_date': '2026-05-01', 'organization_id': organization.pk,
        }
        create = reverse('events:create')

        def upload(name, color):
            contents = BytesIO()
            Image.new('RGB', (4, 4), color).save(contents, format='PNG')
            return SimpleUploadedFile(name, contents.getvalue(), content_type='image/png')

        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            bad = SimpleUploadedFile('bad.png', b'plain text', content_type='image/png')
            self.assertTrue(self.client.post(create, {**data, 'image': bad}).context['form'].errors['image'])
            self.assertFalse(Event.objects.exists())
            self.assertRedirects(
                self.client.post(create, {**data, 'image': upload('first.png', 'red')}),
                reverse('events:list'),
            )
            event = Event.objects.get()
            self.assertTrue(event.image.storage.exists(event.image.name))
            self.assertContains(self.client.get(event.get_absolute_url()), event.image.url)
            admin = get_user_model().objects.create_superuser(username='admin', password='test-password')
            self.client.force_login(admin)
            change = reverse('admin:events_event_change', args=[event.pk])
            admin_data = {**data, 'organization': organization.pk, 'slug': event.slug}
            self.assertEqual(self.client.post(change, {**admin_data, 'image': upload('next.png', 'blue')}).status_code, 302)
            event.refresh_from_db()
            self.assertEqual(event.image.name, 'events/next.png')
            self.assertTrue(event.image.storage.exists(event.image.name))
            self.assertContains(self.client.get(event.get_absolute_url()), event.image.url)
