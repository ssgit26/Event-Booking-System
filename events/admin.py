
from django.contrib import admin
from .models import EventCategory, Event, TicketType,Booking,BookingTicket

admin.site.register(EventCategory)
admin.site.register(Event)
admin.site.register(TicketType)
admin.site.register(Booking)
admin.site.register(BookingTicket)
