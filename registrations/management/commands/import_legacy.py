import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, transaction

from events.models import Event, Organization
from registrations.models import Participant, Registration


class Command(BaseCommand):
    help = 'Переносит записи из SQLite-базы предыдущей версии проекта.'

    def add_arguments(self, parser):
        parser.add_argument(
            'source', nargs='?', type=Path,
            default=settings.BASE_DIR / 'data' / 'charity.sqlite',
        )

    def handle(self, *args, **options):
        source = options['source'].resolve()
        try:
            with closing(sqlite3.connect(source.as_uri() + '?mode=ro', uri=True)) as connection:
                connection.row_factory = sqlite3.Row
                with transaction.atomic():
                    count = self.import_records(connection)
        except (sqlite3.Error, IntegrityError, ValueError) as error:
            raise CommandError(f'Не удалось перенести данные из {source}: {error}') from error
        self.stdout.write(self.style.SUCCESS(f'Добавлено записей: {count}.'))

    def import_records(self, connection):
        count = 0
        for row in connection.execute('SELECT * FROM organizations'):
            _, created = Organization.objects.get_or_create(pk=row['id'], defaults={
                'name': row['name'],
                'description': row['description'] or '',
                'contact_email': row['contact_email'] or '',
            })
            count += created
        for row in connection.execute('SELECT * FROM users'):
            _, created = Participant.objects.get_or_create(pk=row['id'], defaults={
                'name': row['name'],
                'email': row['email'],
            })
            count += created
        for row in connection.execute('SELECT * FROM events'):
            _, created = Event.objects.get_or_create(pk=row['id'], defaults={
                'organization_id': row['organization_id'],
                'title': row['title'],
                'description': row['description'] or '',
                'event_date': date.fromisoformat(row['event_date']),
                'location': row['location'] or '',
            })
            count += created
        for row in connection.execute('SELECT * FROM registrations'):
            status = Registration.Status.CANCELLED if row['is_cancelled'] else Registration.Status.ACTIVE
            _, created = Registration.objects.get_or_create(pk=row['id'], defaults={
                'event_id': row['event_id'],
                'user_id': row['user_id'],
                'registration_date': date.fromisoformat(row['registration_date']),
                'status': status,
            })
            count += created
        return count
