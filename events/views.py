from decimal import Decimal

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import EventCategoryForm, EventForm, TicketTypeForm
from .models import (
    Booking,
    BookingTicket,
    Event,
    EventCategory,
    TicketType,
)


@login_required
def home(request):
    categories = EventCategory.objects.all().order_by('name')
    events = Event.objects.all().order_by('date')
    search = (request.GET.get('search') or '').strip()
    category_id = (request.GET.get('category') or '').strip()

    try:
        selected_category = int(category_id) if category_id else None
    except (TypeError, ValueError):
        selected_category = None

    if (
        selected_category is not None
        and not categories.filter(id=selected_category).exists()
    ):
        selected_category = None

    if search:
        events = events.filter(
            Q(title__icontains=search)
            | Q(description__icontains=search)
            | Q(venue__icontains=search)
            | Q(category__name__icontains=search)
        )
    if selected_category is not None:
        events = events.filter(category_id=selected_category)

    return render(request, 'events/home_page.html', {
        'categories': categories,
        'events': events,
        'selected_category': selected_category,
        'search': search,
    })


@login_required
def event_search_suggestions(request):
    search = (request.GET.get('search') or '').strip()
    category_id = (request.GET.get('category') or '').strip()
    events = Event.objects.select_related('category').all()

    if search:
        events = events.filter(
            Q(title__icontains=search)
            | Q(description__icontains=search)
            | Q(venue__icontains=search)
            | Q(category__name__icontains=search)
        )

    if category_id:
        try:
            events = events.filter(category_id=int(category_id))
        except (TypeError, ValueError):
            pass

    if not search:
        return JsonResponse({'events': []})

    return JsonResponse({
        'events': [
            {
                'id': event.id,
                'title': event.title,
                'category': event.category.name,
                'url': reverse('event_detail', args=[event.id]),
            }
            for event in events[:8]
        ]
    })


def role_selection(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('admin_dashboard')
        return redirect('home')
    return render(request, 'events/role_selection.html')


@login_required
def user_logout(request):
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'You have been logged out successfully.')
    return redirect('role_selection')


@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        return redirect('home')
    return render(request, 'events/admin_dashboard.html', {
        'event_count': Event.objects.count(),
        'category_count': EventCategory.objects.count(),
        'booking_count': Booking.objects.count(),
        'ticket_count': TicketType.objects.count(),
    })


@login_required
def category_events(request, category_id):
    category = get_object_or_404(EventCategory, id=category_id)
    events = Event.objects.filter(category=category).order_by('date')
    return render(request, 'events/category_events.html', {
        'category': category,
        'events': events,
    })


@login_required
def event_detail(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    tickets = TicketType.objects.filter(event=event)
    if request.method == 'POST':
        ticket_id = request.POST.get('ticket_type_id')
        quantity = request.POST.get('quantity')
        try:
            quantity = int(quantity)
        except (TypeError, ValueError):
            return render(request, 'events/event_detail.html', {
                'event': event,
                'tickets': tickets,
                'error': 'Enter a valid ticket quantity.',
            })

        with transaction.atomic():
            ticket = get_object_or_404(
                TicketType.objects.select_for_update(),
                id=ticket_id,
                event=event,
            )
            if quantity < 1 or quantity > ticket.available_quantity:
                return render(request, 'events/event_detail.html', {
                    'event': event,
                    'tickets': tickets,
                    'error': 'Insufficient tickets available.',
                })
            booking = Booking.objects.create(user=request.user)
            BookingTicket.objects.create(
                booking=booking,
                ticket_type=ticket,
                quantity=quantity,
                price_at_booking=ticket.price,
            )
            ticket.available_quantity -= quantity
            ticket.save()

        messages.success(request, 'Booking completed successfully.')
        return redirect(reverse('booking_confirmation', args=[booking.booking_id]))
    return render(request, 'events/event_detail.html', {
        'event': event,
        'tickets': tickets,
    })


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(
        user=request.user
    ).prefetch_related(
        'tickets__ticket_type',
        'tickets__ticket_type__event',
    ).order_by('-booked_at')
    return render(request, 'events/my_bookings.html', {'bookings': bookings})


@login_required
def booking_confirmation(request, booking_id):
    booking = get_object_or_404(
        Booking.objects.select_related('user').prefetch_related(
            'tickets__ticket_type__event',
        ),
        booking_id=booking_id,
    )
    if booking.user != request.user and not request.user.is_staff:
        return redirect('home')

    tickets = list(booking.tickets.all())
    for item in tickets:
        item.line_total = item.price_at_booking * item.quantity
    total = sum(
        (item.price_at_booking * item.quantity for item in tickets),
        Decimal('0'),
    )
    return render(request, 'events/booking_confirmation.html', {
        'booking': booking,
        'booking_tickets': tickets,
        'total': total,
    })


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration completed successfully.')
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


def role_login(request, role):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            if role == 'admin' and user.is_staff:
                login(request, user)
                messages.success(request, 'Logged in successfully.')
                return redirect('admin_dashboard')
            if role == 'user' and not user.is_staff:
                login(request, user)
                messages.success(request, 'Logged in successfully.')
                return redirect('home')
        return render(request, 'registration/login.html', {
            'role': role,
            'error': 'Invalid username or password, or incorrect role.',
        })
    return render(request, 'registration/login.html', {'role': role})


@login_required
def manage_events(request):
    if not request.user.is_staff:
        return redirect('home')
    events = Event.objects.select_related('category', 'organiser').all().order_by('date')
    return render(request, 'events/manage_events.html', {'events': events})


@login_required
def add_event(request):
    if not request.user.is_staff:
        return redirect('home')
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save(commit=False)
            event.organiser = request.user
            event.save()
            return redirect('manage_events')
    else:
        form = EventForm()
    return render(request, 'events/event_form.html', {'form': form, 'mode': 'Add'})


@login_required
def edit_event(request, event_id):
    if not request.user.is_staff:
        return redirect('home')
    event = get_object_or_404(Event, id=event_id)
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            updated_event = form.save(commit=False)
            updated_event.organiser = event.organiser
            updated_event.save()
            return redirect('manage_events')
    else:
        form = EventForm(instance=event)
    return render(request, 'events/event_form.html', {
        'form': form,
        'mode': 'Edit',
        'event': event,
    })


@login_required
def delete_event(request, event_id):
    if not request.user.is_staff:
        return redirect('home')
    event = get_object_or_404(Event, id=event_id)
    if request.method == 'POST':
        event.delete()
        return redirect('manage_events')
    return render(request, 'events/event_confirm_delete.html', {'event': event})


@login_required
def admin_categories(request):
    if not request.user.is_staff:
        return redirect('home')
    categories = EventCategory.objects.all().order_by('name')
    return render(request, 'events/admin_categories.html', {'categories': categories})


@login_required
def add_category(request):
    if not request.user.is_staff:
        return redirect('home')
    if request.method == 'POST':
        form = EventCategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category added successfully.')
            return redirect('admin_categories')
    else:
        form = EventCategoryForm()
    return render(request, 'events/category_form.html', {
        'form': form,
        'mode': 'Add',
    })


@login_required
def edit_category(request, category_id):
    if not request.user.is_staff:
        return redirect('home')
    category = get_object_or_404(EventCategory, id=category_id)
    if request.method == 'POST':
        form = EventCategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category updated successfully.')
            return redirect('admin_categories')
    else:
        form = EventCategoryForm(instance=category)
    return render(request, 'events/category_form.html', {
        'form': form,
        'mode': 'Edit',
        'category': category,
    })


@login_required
def delete_category(request, category_id):
    if not request.user.is_staff:
        return redirect('home')
    category = get_object_or_404(EventCategory, id=category_id)
    protected = Event.objects.filter(category=category).exists()
    if protected and request.method == 'POST':
        messages.error(request, 'This category cannot be deleted because it has associated events.')
        return redirect('admin_categories')
    if request.method == 'POST':
        category.delete()
        messages.success(request, 'Category deleted successfully.')
        return redirect('admin_categories')
    return render(request, 'events/category_confirm_delete.html', {
        'category': category,
        'protected': protected,
    })


@login_required
def admin_tickets(request):
    if not request.user.is_staff:
        return redirect('home')
    tickets = TicketType.objects.select_related('event').all().order_by(
        'event__date',
        'name',
    )
    return render(request, 'events/admin_tickets.html', {'tickets': tickets})


@login_required
def add_ticket(request):
    if not request.user.is_staff:
        return redirect('home')
    if request.method == 'POST':
        form = TicketTypeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Ticket type added successfully.')
            return redirect('admin_tickets')
    else:
        form = TicketTypeForm()
    return render(request, 'events/ticket_form.html', {
        'form': form,
        'mode': 'Add',
    })


@login_required
def edit_ticket(request, ticket_id):
    if not request.user.is_staff:
        return redirect('home')
    ticket = get_object_or_404(TicketType, id=ticket_id)
    if request.method == 'POST':
        form = TicketTypeForm(request.POST, instance=ticket)
        if form.is_valid():
            form.save()
            messages.success(request, 'Ticket type updated successfully.')
            return redirect('admin_tickets')
    else:
        form = TicketTypeForm(instance=ticket)
    return render(request, 'events/ticket_form.html', {
        'form': form,
        'mode': 'Edit',
        'ticket': ticket,
    })


@login_required
def delete_ticket(request, ticket_id):
    if not request.user.is_staff:
        return redirect('home')
    ticket = get_object_or_404(TicketType, id=ticket_id)
    protected = BookingTicket.objects.filter(ticket_type=ticket).exists()
    if protected and request.method == 'POST':
        messages.error(request, 'This ticket type cannot be deleted because it has booking history.')
        return redirect('admin_tickets')
    if request.method == 'POST':
        ticket.delete()
        messages.success(request, 'Ticket type deleted successfully.')
        return redirect('admin_tickets')
    return render(request, 'events/ticket_confirm_delete.html', {
        'ticket': ticket,
        'protected': protected,
    })


@login_required
def admin_bookings(request):
    if not request.user.is_staff:
        return redirect('home')
    bookings = Booking.objects.select_related('user').prefetch_related(
        'tickets__ticket_type__event',
    ).order_by('-booked_at')
    for booking in bookings:
        booking.display_total = Decimal('0')
        for item in booking.tickets.all():
            item.line_total = item.price_at_booking * item.quantity
            booking.display_total += item.line_total
    return render(request, 'events/admin_bookings.html', {'bookings': bookings})
