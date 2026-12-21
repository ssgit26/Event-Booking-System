from django.contrib.auth import authenticate,login, logout
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.db import transaction
from .models import Event, TicketType, Booking, BookingTicket, EventCategory

@login_required
def home(request):
    categories = EventCategory.objects.all()
    events = Event.objects.all().order_by('date')

    search = request.GET.get('search')
    category_id = request.GET.get('category')

    if search:
        events = events.filter(title__icontains=search)

    if category_id:
        events = events.filter(category_id=category_id)

    return render(request, 'events/home_page.html', {
        'categories': categories,
        'events': events
    })

def role_selection(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('admin_dashboard')
        return redirect('home')

    return render(request, 'events/role_selection.html')
@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        return redirect('home')

    return render(request, 'events/admin_dashboard.html')


def user_logout(request):
    logout(request)
    return redirect('role_selection')

@login_required
def category_events(request, category_id):
    category = get_object_or_404(EventCategory, id=category_id)

    events = Event.objects.filter(
        category=category
    ).order_by('date')

    return render(request, 'events/category_events.html', {
        'category': category,
        'events': events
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
                'error': 'Enter a valid ticket quantity.'
            })

        with transaction.atomic():
            ticket = get_object_or_404(
                TicketType.objects.select_for_update(),
                id=ticket_id,
                event=event
            )

            if quantity < 1 or quantity > ticket.available_quantity:
                return render(request, 'events/event_detail.html', {
                    'event': event,
                    'tickets': tickets,
                    'error': 'Insufficient tickets available.'
                })

            booking = Booking.objects.create(user=request.user)

            BookingTicket.objects.create(
                booking=booking,
                ticket_type=ticket,
                quantity=quantity,
                price_at_booking=ticket.price
            )

            ticket.available_quantity -= quantity
            ticket.save()

        return render(request, 'events/booking_confirmation.html', {
            'booking': booking,
            'ticket': ticket,
            'quantity': quantity,
            'total': ticket.price * quantity
        })

    return render(request, 'events/event_detail.html', {
        'event': event,
        'tickets': tickets
    })


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(
        user=request.user
    ).prefetch_related(
        'tickets__ticket_type',
        'tickets__ticket_type__event'
    ).order_by('-booked_at')

    return render(request, 'events/my_bookings.html', {
        'bookings': bookings
    })


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()

    return render(request, 'registration/register.html', {
        'form': form
    })
def role_login(request, role):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            if role == 'admin' and user.is_staff:
                login(request, user)
                return redirect('admin_dashboard')

            elif role == 'user' and not user.is_staff:
                login(request, user)
                return redirect('home')

        return render(request, 'registration/login.html', {
            'role': role,
            'error': 'Invalid username or password, or incorrect role.'
        })

    return render(request, 'registration/login.html', {
        'role': role
    })