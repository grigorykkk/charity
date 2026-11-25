from urllib.parse import quote

from django.test import TestCase
from django.urls import reverse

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
