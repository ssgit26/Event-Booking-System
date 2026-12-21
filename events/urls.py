
from django.urls import path
from . import views

urlpatterns = [
    # Homepage
    path('', views.home, name='home'),

    # Event details
    path('event/<int:event_id>/', views.event_detail, name='event_detail'),

    # Events belonging to a category
    path(
        'category/<int:category_id>/',
        views.category_events,
        name='category_events'
    ),

    # User bookings
    path('my-bookings/', views.my_bookings, name='my_bookings'),

    # User registration
    path('register/', views.register, name='register'),
]
