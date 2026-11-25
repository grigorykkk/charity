from datetime import date, timedelta

from django.db import IntegrityError, transaction
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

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
        for index in range(10):
            event = Event.objects.create(
                organization=self.event.organization, title=f'Акция {index}',
                event_date=self.day, location='Парк',
            )
            Registration.objects.create(
                event=event, user=self.participant, registration_date=self.day,
            )
        response = self.client.get(reverse('registrations:registrations'), {
            'q': self.participant.name, 'date': self.day.isoformat(), 'order': 'newest',
        })
        self.assertEqual(response.context['page'].paginator.count, 11)
        self.assertContains(response, 'order=newest&amp;page=2')

    def test_filter_form_validates_date_and_keeps_other_filters(self):
        url = reverse('registrations:registrations')
        match = {'event': self.event.pk, 'user': self.participant.pk, 'date': self.day.isoformat()}
        self.assertEqual(self.client.get(url, match).context['page'].paginator.count, 1)
        other = Participant.objects.create(name='Иван', email='ivan@example.com')
        self.assertEqual(self.client.get(url, {**match, 'user': other.pk}).context['page'].paginator.count, 0)
        response = self.client.get(url, {**match, 'date': 'bad', 'user': other.pk})
        self.assertContains(response, 'Дата должна быть в формате ГГГГ-ММ-ДД.')
        self.assertEqual(response.context['page'].paginator.count, 0)

    def test_create_edit_conflict_and_cancel(self):
        today = timezone.localdate()
        tomorrow = today + timedelta(days=1)
        create = reverse('registrations:create')
        payload = {'event': self.event.pk, 'user': self.participant.pk, 'registration_date': today.isoformat()}
        self.assertContains(self.client.get(create), 'Создать регистрацию')
        self.assertTrue(self.client.post(create, {}).context['form'].errors)
        past = self.client.post(create, {**payload, 'registration_date': (today - timedelta(days=1)).isoformat()})
        self.assertContains(past, 'Дата регистрации не может быть в прошлом.')
        self.assertFalse(Registration.objects.for_date(today).exists())

        self.assertEqual(self.client.post(create, {**payload, 'status': 'completed'}).status_code, 302)
        new = Registration.objects.for_date(today).get()
        self.assertEqual(new.status, Registration.Status.ACTIVE)
        self.assertTrue(self.client.post(create, payload).context['form'].non_field_errors())
        with self.assertRaises(IntegrityError), transaction.atomic():
            Registration.objects.create(event=self.event, user=self.participant, registration_date=today)

        edit = reverse('registrations:edit', args=[new.pk])
        self.assertEqual(self.client.get(edit).context['form'].initial['registration_date'], today)
        self.assertEqual(self.client.post(edit, payload).status_code, 302)
        next_day = {**payload, 'registration_date': tomorrow.isoformat()}
        self.assertEqual(self.client.post(create, next_day).status_code, 302)
        self.assertTrue(self.client.post(edit, next_day).context['form'].non_field_errors())
        new.refresh_from_db()
        self.assertEqual(new.registration_date, today)
        self.assertEqual(self.client.get(reverse('registrations:edit', args=[99999])).status_code, 404)

        cancel = reverse('registrations:cancel', args=[new.pk])
        self.assertEqual(self.client.get(cancel).status_code, 405)
        self.assertEqual(Client(enforce_csrf_checks=True).post(cancel).status_code, 403)
        self.assertEqual(self.client.post(cancel).status_code, 302)
        new.refresh_from_db()
        self.assertEqual(new.status, Registration.Status.CANCELLED)
        self.assertEqual(self.client.post(cancel).status_code, 404)
        self.assertEqual(self.client.post(create, payload).status_code, 302)
