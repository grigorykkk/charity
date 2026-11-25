from django.db import models


class Participant(models.Model):
    name = models.CharField('имя', max_length=200)
    email = models.EmailField('электронная почта')

    class Meta:
        verbose_name = 'участник'
        verbose_name_plural = 'участники'
        ordering = ('name', 'pk')

    def __str__(self):
        return self.name


class RegistrationQuerySet(models.QuerySet):
    def active(self):
        return self.filter(status=Registration.Status.ACTIVE)

    def cancelled(self):
        return self.filter(status=Registration.Status.CANCELLED)

    def completed(self):
        return self.filter(status=Registration.Status.COMPLETED)

    def for_date(self, date):
        return self.filter(registration_date=date)


class Registration(models.Model):
    class Status(models.TextChoices):
        ACTIVE = 'active', 'Активная'
        CANCELLED = 'cancelled', 'Отменённая'
        COMPLETED = 'completed', 'Завершённая'

    event = models.ForeignKey(
        'events.Event', on_delete=models.CASCADE, related_name='registrations',
        verbose_name='мероприятие',
    )
    user = models.ForeignKey(
        Participant, on_delete=models.CASCADE, related_name='registrations',
        verbose_name='участник',
    )
    registration_date = models.DateField('дата регистрации')
    status = models.CharField(
        'статус', max_length=10, choices=Status.choices, default=Status.ACTIVE,
    )

    objects = RegistrationQuerySet.as_manager()

    class Meta:
        verbose_name = 'регистрация'
        verbose_name_plural = 'регистрации'
        ordering = ('registration_date', 'pk')

    def __str__(self):
        return f'{self.user} — {self.event}'
