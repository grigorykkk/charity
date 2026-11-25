from datetime import date

from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render

from events.models import Event

from .models import Participant, Registration


def registration_list(request):
    status = request.GET.get('status', Registration.Status.ACTIVE)
    query = request.GET.get('q', '').strip()
    date_value = request.GET.get('date', '').strip()
    date_error = ''
    order = request.GET.get('order', 'oldest')
    sort_fields = {
        'oldest': 'registration_date',
        'newest': '-registration_date',
        'event': 'event__title',
    }
    if order not in sort_fields:
        order = 'oldest'
    if status not in ('all', *Registration.Status.values):
        status = Registration.Status.ACTIVE

    registrations = Registration.objects.select_related('event', 'user')
    if status != 'all':
        registrations = registrations.filter(status=status)
    if query:
        registrations = registrations.filter(
            Q(event__title__icontains=query) | Q(user__name__icontains=query)
        )
    if date_value:
        try:
            selected_date = date.fromisoformat(date_value)
        except ValueError:
            date_error = 'Дата должна быть в формате ГГГГ-ММ-ДД.'
        else:
            registrations = registrations.for_date(selected_date)
    registrations = registrations.order_by(sort_fields[order], 'pk')
    page = Paginator(registrations, 10).get_page(request.GET.get('page'))
    params = request.GET.copy()
    params.pop('page', None)
    return render(request, 'registrations/registration_list.html', {
        'registrations': page, 'page': page, 'params': params.urlencode(),
        'statuses': Registration.Status.choices, 'status': status,
        'query': query, 'order': order, 'date_value': date_value, 'date_error': date_error,
    })


def registration_detail(request, reg_id):
    registration = get_object_or_404(
        Registration.objects.select_related('event', 'user'), pk=reg_id,
    )
    return render(request, 'registrations/registration_detail.html', {'registration': registration})


def statistics(request):
    status = Registration.Status
    counts = Registration.objects.aggregate(
        active=Count('pk', filter=Q(status=status.ACTIVE)),
        cancelled=Count('pk', filter=Q(status=status.CANCELLED)),
        completed=Count('pk', filter=Q(status=status.COMPLETED)),
    )
    active_count = Count('registrations', filter=Q(registrations__status=status.ACTIVE))
    by_event = Event.objects.annotate(reg_count=active_count).order_by('-reg_count', 'title')
    by_user = Participant.objects.annotate(reg_count=active_count).filter(
        reg_count__gt=0,
    ).order_by('-reg_count', 'name')
    return render(request, 'registrations/statistics.html', {
        'counts': counts,
        'events_count': Event.objects.count(),
        'statistics': by_event,
        'by_user': by_user,
        'popular': by_event.filter(reg_count__gt=0),
    })
