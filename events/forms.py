
from django import forms
from decimal import Decimal
from django.db.models import Sum
from django.utils import timezone
from .models import BookingTicket, Event, EventCategory, TicketType


class EventForm(forms.ModelForm):

    class Meta:
        model = Event

        fields = [
            'category',
            'title',
            'description',
            'venue',
            'date',
            'image',
        ]

        widgets = {
            'date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M'
            )
        }

        input_formats = [
            '%Y-%m-%dT%H:%M'
        ]

    def clean_title(self):
        title = self.cleaned_data.get('title', '').strip()
        if not title:
            raise forms.ValidationError('Event title is required.')
        return title

    def clean_description(self):
        description = self.cleaned_data.get('description', '').strip()
        if not description:
            raise forms.ValidationError('Event description is required.')
        return description

    def clean_venue(self):
        venue = self.cleaned_data.get('venue', '').strip()
        if not venue:
            raise forms.ValidationError('Event venue is required.')
        return venue

    def clean_date(self):
        date = self.cleaned_data.get('date')
        if date is not None and timezone.is_naive(date):
            date = timezone.make_aware(date, timezone.get_current_timezone())
        if (
            date is not None
            and not self.instance.pk
            and date < timezone.now()
        ):
            raise forms.ValidationError('Event date cannot be in the past.')
        return date


class EventCategoryForm(forms.ModelForm):
    class Meta:
        model = EventCategory
        fields = ['name', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }


class TicketTypeForm(forms.ModelForm):
    class Meta:
        model = TicketType
        fields = [
            'event',
            'name',
            'price',
            'total_quantity',
            'available_quantity',
        ]

    def clean(self):
        cleaned_data = super().clean()
        price = cleaned_data.get('price')
        total_quantity = cleaned_data.get('total_quantity')
        available_quantity = cleaned_data.get('available_quantity')

        if price is not None and price < Decimal('0'):
            raise forms.ValidationError('Price cannot be negative.')

        if total_quantity is not None and total_quantity <= 0:
            raise forms.ValidationError('Total quantity must be positive.')

        if available_quantity is not None and available_quantity < 0:
            raise forms.ValidationError('Available quantity cannot be negative.')

        if (
            total_quantity is not None
            and available_quantity is not None
            and available_quantity > total_quantity
        ):
            raise forms.ValidationError(
                'Available quantity cannot exceed total quantity.'
            )

        if self.instance.pk and total_quantity is not None:
            sold_quantity = (
                BookingTicket.objects
                .filter(ticket_type=self.instance)
                .aggregate(total=Sum('quantity'))['total']
                or 0
            )
            if total_quantity < sold_quantity:
                raise forms.ValidationError(
                    'Total quantity cannot be lower than quantities already booked '
                    f'({sold_quantity}).'
                )

        return cleaned_data
