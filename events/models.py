from django.db import models
from django.contrib.auth.models import User


class EventCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()

    def __str__(self):
        return self.name


class Event(models.Model):
    organiser = models.ForeignKey(User, on_delete=models.CASCADE)
    category = models.ForeignKey(EventCategory, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField()
    venue = models.CharField(max_length=200)
    date = models.DateTimeField()
    image = models.ImageField(upload_to='event_images/', blank=True, null=True)

    def __str__(self):
        return self.title


class TicketType(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    total_quantity = models.PositiveIntegerField()
    available_quantity = models.PositiveIntegerField()

    def __str__(self):
        return self.name

import uuid


class Booking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    booking_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )
    booked_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return str(self.booking_id)


class BookingTicket(models.Model):
    booking = models.ForeignKey(
        Booking, on_delete=models.CASCADE,
        related_name="tickets"
    )
    ticket_type = models.ForeignKey(
        TicketType, on_delete=models.CASCADE
    )
    quantity = models.PositiveIntegerField()
    price_at_booking = models.DecimalField(
        max_digits=10, decimal_places=2
    )

    def __str__(self):
        return self.ticket_type.name

