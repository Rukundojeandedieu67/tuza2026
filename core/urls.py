from django.urls import path
from rest_framework import routers
from . import views

router = routers.DefaultRouter()
router.register(r'locations', views.LocationViewSet)
router.register(r'patrols', views.PatrolViewSet)
router.register(r'attendance', views.AttendanceViewSet)
router.register(r'reports', views.PatrolReportViewSet)

urlpatterns = [
    path('health/', views.health_check, name='health_check'),
] + router.urls

