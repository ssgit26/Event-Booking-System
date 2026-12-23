from django.urls import path

from . import views


urlpatterns = [
    path('', views.role_selection, name='role_selection'),

    path(
        'user-login/',
        views.role_login,
        {'role': 'user'},
        name='user_login',
    ),
    path(
        'admin-login/',
        views.role_login,
        {'role': 'admin'},
        name='admin_login',
    ),

    path('user-dashboard/', views.home, name='home'),
    path('search-suggestions/', views.event_search_suggestions, name='event_search_suggestions'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),

    path('category/<int:category_id>/', views.category_events, name='category_events'),
    path('event/<int:event_id>/', views.event_detail, name='event_detail'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path(
        'booking-confirmation/<uuid:booking_id>/',
        views.booking_confirmation,
        name='booking_confirmation',
    ),

    path('register/', views.register, name='register'),
    path('logout/', views.user_logout, name='logout'),

    path('manage-events/', views.manage_events, name='manage_events'),
    path('add-event/', views.add_event, name='add_event'),
    path('edit-event/<int:event_id>/', views.edit_event, name='edit_event'),
    path('delete-event/<int:event_id>/', views.delete_event, name='delete_event'),

    path('staff/categories/', views.admin_categories, name='admin_categories'),
    path('staff/categories/add/', views.add_category, name='add_category'),
    path(
        'staff/categories/<int:category_id>/edit/',
        views.edit_category,
        name='edit_category',
    ),
    path(
        'staff/categories/<int:category_id>/delete/',
        views.delete_category,
        name='delete_category',
    ),
    path('staff/tickets/', views.admin_tickets, name='admin_tickets'),
    path('staff/tickets/add/', views.add_ticket, name='add_ticket'),
    path(
        'staff/tickets/<int:ticket_id>/edit/',
        views.edit_ticket,
        name='edit_ticket',
    ),
    path(
        'staff/tickets/<int:ticket_id>/delete/',
        views.delete_ticket,
        name='delete_ticket',
    ),
    path('staff/bookings/', views.admin_bookings, name='admin_bookings'),
]
