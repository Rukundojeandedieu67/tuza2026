from rest_framework import routers
from . import views

router = routers.DefaultRouter()
router.register(r'locations', views.LocationViewSet)
router.register(r'patrols', views.PatrolViewSet)
router.register(r'attendance', views.AttendanceViewSet)
router.register(r'reports', views.PatrolReportViewSet)

urlpatterns = [
] + router.urls

