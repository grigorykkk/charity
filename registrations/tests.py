from datetime import date

from django.test import TestCase
from django.urls import reverse

from events.models import Event, Organization

from .models import Participant, Registration


class RegistrationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.day = date(2026, 5, 1)
        organization = Organization.objects.create(name='Фонд')
        cls.event = Event.objects.create(
            organization=organization, title='Субботник',
            event_date=cls.day, location='Парк',
        )
        cls.participant = Participant.objects.create(name='Анна', email='anna@example.com')
        cls.registration = Registration.objects.create(
            event=cls.event, user=cls.participant, registration_date=cls.day,
        )

    def test_availability_and_statistics_follow_registration_status(self):
        url = reverse('events:available')
        params = {'date': self.day.isoformat()}
        self.assertNotContains(self.client.get(url, params), self.event.title)

        self.registration.status = Registration.Status.COMPLETED
        self.registration.save(update_fields=['status'])
        self.assertContains(self.client.get(url, params), self.event.title)
        statistics = self.client.get(reverse('registrations:statistics'))
        self.assertEqual(statistics.context['counts'], {'active': 0, 'cancelled': 0, 'completed': 1})

    def test_search_and_sort_persist_across_pages(self):
        for _ in range(10):
            Registration.objects.create(
                event=self.event, user=self.participant, registration_date=self.day,
            )
        response = self.client.get(reverse('registrations:registrations'), {
            'q': self.participant.name, 'date': self.day.isoformat(), 'order': 'newest',
        })
        self.assertEqual(response.context['page'].paginator.count, 11)
        self.assertContains(response, 'order=newest&amp;page=2')
