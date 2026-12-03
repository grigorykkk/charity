from django.core.paginator import Paginator
from django.db import IntegrityError
from django.db.models import Count, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from events.models import Event

from .forms import RegistrationFilterForm, RegistrationForm, SORT_OPTIONS
from .models import REGISTRATION_CONFLICT, Participant, Registration


def registration_list(request):
    filters = request.GET.copy()
    filters.setdefault('status', Registration.Status.ACTIVE)
    filters.setdefault('order', 'oldest')
    form = RegistrationFilterForm(filters)
    valid_filters = form.is_valid()
    data = form.cleaned_data

    registrations = Registration.objects.select_related('event', 'user')
    if not valid_filters:
        registrations = registrations.none()
    status = data.get('status') or Registration.Status.ACTIVE
    if status != 'all':
        registrations = registrations.filter(status=status)
    if query := data.get('q'):
        registrations = registrations.filter(
            Q(event__title__icontains=query) | Q(user__name__icontains=query)
        )
    if event := data.get('event'):
        registrations = registrations.filter(event=event)
    if user := data.get('user'):
        registrations = registrations.filter(user=user)
    if selected_date := data.get('date'):
        registrations = registrations.for_date(selected_date)
    order = data.get('order') or 'oldest'
    registrations = registrations.order_by(SORT_OPTIONS[order][1], 'pk')
    page = Paginator(registrations, 10).get_page(request.GET.get('page'))
    params = request.GET.copy()
    params.pop('page', None)
    return render(request, 'registrations/registration_list.html', {
        'registrations': page, 'page': page, 'params': params.urlencode(),
        'form': form,
    })


def registration_detail(request, reg_id):
    registration = get_object_or_404(
        Registration.objects.select_related('event', 'user'), pk=reg_id,
    )
    return render(request, 'registrations/registration_detail.html', {'registration': registration})


@require_http_methods(['GET', 'HEAD', 'POST'])
def registration_form(request, reg_id=None):
    registration = get_object_or_404(Registration, pk=reg_id) if reg_id is not None else None
    form = RegistrationForm(request.POST if request.method == 'POST' else None, instance=registration)
    if request.method == 'POST' and form.is_valid():
        try:
            if registration is None:
                saved = form.save()
            else:
                saved = form.save(commit=False)
                saved.save(update_fields=RegistrationForm.Meta.fields)
        except IntegrityError:
            if not form.conflicting_registrations().exists():
                raise
            form.add_error(None, REGISTRATION_CONFLICT)
        else:
            return redirect('registrations:detail', reg_id=saved.pk)
    return render(request, 'registrations/registration_form.html', {
        'form': form, 'registration': registration,
    })


@require_POST
def registration_cancel(request, reg_id):
    registration = get_object_or_404(Registration.objects.active(), pk=reg_id)
    if not registration.cancel():
        raise Http404('Активная регистрация не найдена.')
    return redirect('registrations:detail', reg_id=registration.pk)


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
