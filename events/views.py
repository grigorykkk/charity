from datetime import date

from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from registrations.models import Registration

from .forms import EventForm
from .models import Event


def event_list(request):
    location = request.GET.get('location', '').strip()
    query = request.GET.get('q', '').strip()
    events = Event.objects.select_related('organization')
    if location:
        events = events.filter(location__icontains=location)
    if query:
        events = events.filter(Q(title__icontains=query) | Q(organization__name__icontains=query))
    return render(request, 'events/event_list.html', {
        'events': events, 'location_query': location, 'query': query,
    })


def event_create(request):
    form = EventForm(request.POST, request.FILES) if request.method == 'POST' else EventForm()
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('events:list')
    return render(request, 'events/event_create.html', {'form': form})


def event_detail(request, event_id=None, slug=None):
    lookup = {'pk': event_id} if slug is None else {'slug': slug}
    event = get_object_or_404(Event.objects.select_related('organization'), **lookup)
    return render(request, 'events/event_detail.html', {'event': event})


def legacy_event_detail(request, slug):
    event = get_object_or_404(Event, legacy_slug=slug)
    return redirect(event, permanent=True)


def available_events(request):
    event_date = request.GET.get('date', '').strip()
    events = Event.objects.none()
    error = ''
    if event_date:
        try:
            selected_date = date.fromisoformat(event_date)
        except ValueError:
            error = 'Дата должна быть в формате ГГГГ-ММ-ДД.'
        else:
            busy_events = Registration.objects.active().for_date(selected_date).values('event_id')
            events = Event.objects.select_related('organization').filter(
                event_date=selected_date,
            ).exclude(pk__in=busy_events)
    return render(request, 'events/available.html', {
        'events': events, 'event_date': event_date, 'error': error,
    })
