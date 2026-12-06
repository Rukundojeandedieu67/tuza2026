"""
URL configuration for irondo_rwanda project.
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from core.views import health_check

urlpatterns = [
    path('', RedirectView.as_view(url='dashboard/', permanent=False)),
    path('admin/', admin.site.urls),
    path('health/', health_check, name='health_check'),
    path('ussd/', include('ussd.urls')),
    path('dashboard/', include('dashboard.urls')),
    path('api/', include('core.urls')),
]

