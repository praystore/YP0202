from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q, Count
from django.utils import timezone
from django.contrib.auth import login
from .models import Event, Participant, Registration, Speaker
from .forms import UserRegisterForm, EventForm, SearchForm


def is_admin(user):
    return user.is_staff or user.is_superuser


def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Автоматический вход после регистрации
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.username}! Регистрация успешно завершена.')
            return redirect('home')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = UserRegisterForm()

    return render(request, 'events/register.html', {'form': form})


def home(request):
    upcoming_events = Event.objects.filter(date__gte=timezone.now(), status='planned')[:6]
    return render(request, 'events/home.html', {'upcoming_events': upcoming_events})


def event_list(request):
    events = Event.objects.all()

    # Поиск и фильтрация (как в файле 10)
    search_query = request.GET.get('search', '')
    if search_query:
        events = events.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(location__icontains=search_query)
        )

    # Фильтр по дате
    date_from = request.GET.get('date_from', '')
    if date_from:
        events = events.filter(date__date__gte=date_from)

    date_to = request.GET.get('date_to', '')
    if date_to:
        events = events.filter(date__date__lte=date_to)

    # Фильтр по статусу
    status = request.GET.get('status', '')
    if status:
        events = events.filter(status=status)

    # Фильтр по цене (как в файле 10 - __lte)
    price_max = request.GET.get('price_max', '')
    if price_max:
        events = events.filter(price__lte=price_max)

    return render(request, 'events/event_list.html', {
        'events': events,
        'search_query': search_query,
        'date_from': date_from,
        'date_to': date_to,
        'status': status,
        'price_max': price_max,
    })


def event_detail(request, pk):
    event = get_object_or_404(Event, pk=pk)
    is_registered = False
    registration = None

    if request.user.is_authenticated:
        try:
            participant = request.user.participant
            registration = Registration.objects.filter(participant=participant, event=event).first()
            is_registered = registration is not None and registration.status != 'cancelled'
        except Participant.DoesNotExist:
            pass

    return render(request, 'events/event_detail.html', {
        'event': event,
        'is_registered': is_registered,
        'registration': registration,
    })


@login_required
def register_for_event(request, pk):
    event = get_object_or_404(Event, pk=pk)

    # Проверка на существование участника
    try:
        participant = request.user.participant
    except Participant.DoesNotExist:
        # Создаем профиль участника, если его нет
        participant = Participant.objects.create(
            user=request.user,
            phone='Не указан'
        )

    # Проверка на уже существующую регистрацию
    if Registration.objects.filter(participant=participant, event=event).exists():
        messages.warning(request, 'Вы уже зарегистрированы на это мероприятие')
        return redirect('event_detail', pk=pk)

    # Проверка на наличие мест
    if not event.is_available():
        messages.error(request, 'Нет свободных мест на это мероприятие')
        return redirect('event_detail', pk=pk)

    # Проверка статуса мероприятия
    if event.status != 'planned':
        messages.error(request, 'Регистрация на это мероприятие закрыта')
        return redirect('event_detail', pk=pk)

    # Создание регистрации
    Registration.objects.create(participant=participant, event=event)
    event.current_participants += 1
    event.save()

    messages.success(request, f'Вы успешно зарегистрировались на мероприятие "{event.title}"')
    return redirect('my_registrations')


@login_required
def cancel_registration(request, pk):
    event = get_object_or_404(Event, pk=pk)
    try:
        registration = Registration.objects.get(participant=request.user.participant, event=event)
    except Registration.DoesNotExist:
        messages.error(request, 'Регистрация не найдена')
        return redirect('event_detail', pk=pk)

    registration.status = 'cancelled'
    registration.save()

    event.current_participants -= 1
    event.save()

    messages.success(request, f'Регистрация на мероприятие "{event.title}" отменена')
    return redirect('my_registrations')


@login_required
def my_registrations(request):
    try:
        participant = request.user.participant
        registrations = Registration.objects.filter(participant=participant).exclude(status='cancelled')
    except Participant.DoesNotExist:
        registrations = []

    return render(request, 'events/my_registrations.html', {'registrations': registrations})


# Админ-панель
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    events_count = Event.objects.count()
    participants_count = Participant.objects.count()
    registrations_count = Registration.objects.count()
    upcoming_events = Event.objects.filter(date__gte=timezone.now()).count()

    context = {
        'events_count': events_count,
        'participants_count': participants_count,
        'registrations_count': registrations_count,
        'upcoming_events': upcoming_events,
    }
    return render(request, 'events/admin/dashboard.html', context)


@login_required
@user_passes_test(is_admin)
def admin_event_list(request):
    events = Event.objects.all().order_by('-date')
    search_query = request.GET.get('search', '')

    if search_query:
        events = events.filter(
            Q(title__icontains=search_query) |
            Q(location__icontains=search_query)
        )

    return render(request, 'events/admin/event_list.html', {
        'events': events,
        'search_query': search_query,
    })


@login_required
@user_passes_test(is_admin)
def admin_event_create(request):
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save()
            messages.success(request, f'Мероприятие "{event.title}" создано')
            return redirect('admin_event_list')
    else:
        form = EventForm()
    return render(request, 'events/admin/event_form.html', {'form': form, 'title': 'Создание мероприятия'})


@login_required
@user_passes_test(is_admin)
def admin_event_edit(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, f'Мероприятие "{event.title}" обновлено')
            return redirect('admin_event_list')
    else:
        form = EventForm(instance=event)
    return render(request, 'events/admin/event_form.html', {'form': form, 'title': 'Редактирование мероприятия'})


@login_required
@user_passes_test(is_admin)
def admin_event_delete(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if request.method == 'POST':
        title = event.title
        event.delete()
        messages.success(request, f'Мероприятие "{title}" удалено')
        return redirect('admin_event_list')
    return render(request, 'events/admin/event_confirm_delete.html', {'event': event})


@login_required
@user_passes_test(is_admin)
def admin_participants_list(request, event_pk=None):
    if event_pk:
        event = get_object_or_404(Event, pk=event_pk)
        registrations = Registration.objects.filter(event=event).select_related('participant__user')
        context = {
            'registrations': registrations,
            'event': event,
            'specific_event': True,
        }
    else:
        registrations = Registration.objects.all().select_related('participant__user', 'event')
        context = {
            'registrations': registrations,
            'specific_event': False,
        }

    search_query = request.GET.get('search', '')
    if search_query:
        registrations = registrations.filter(
            Q(participant__user__first_name__icontains=search_query) |
            Q(participant__user__last_name__icontains=search_query) |
            Q(participant__user__email__icontains=search_query)
        )
        context['registrations'] = registrations
        context['search_query'] = search_query

    return render(request, 'events/admin/participants_list.html', context)