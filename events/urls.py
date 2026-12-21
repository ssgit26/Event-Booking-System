
from django.urls import path
from . import views

urlpatterns = [
    # Opening page
    path('', views.role_selection, name='role_selection'),

    # Shared login page - User and Admin
    path(
        'user-login/',
        views.role_login,
        {'role': 'user'},
        name='user_login'
    ),

    path(
        'admin-login/',
        views.role_login,
        {'role': 'admin'},
        name='admin_login'
    ),

    # Dashboards
    path('user-dashboard/', views.home, name='home'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),

    # Event functionality
    path('category/<int:category_id>/', views.category_events, name='category_events'),
    path('event/<int:event_id>/', views.event_detail, name='event_detail'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),

    # Registration and logout
    path('register/', views.register, name='register'),
    path('logout/', views.user_logout, name='user_logout'),
]
