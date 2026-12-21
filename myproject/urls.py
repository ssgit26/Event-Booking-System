
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Django's built-in administration
    path('admin/', admin.site.urls),

    # Main website and event application
    path('', include('events.urls')),
]
