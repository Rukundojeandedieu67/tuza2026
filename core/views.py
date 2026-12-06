from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db import connection
from django.core.cache import cache
from .models import Location, Patrol, Attendance, PatrolReport
from .authorization import (
    attendances_in_scope,
    locations_in_scope,
    patrols_in_scope,
    reports_in_scope,
)
from .serializers import (
    LocationSerializer, PatrolSerializer, AttendanceSerializer, PatrolReportSerializer
)
from .permissions import (
    CanReadAttendance,
    CanReadLocations,
    CanReadPatrolReports,
    CanReadPatrols,
)


class LocationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing locations (districts, sectors, cells, villages)
    """
    queryset = Location.objects.all()
    serializer_class = LocationSerializer
    permission_classes = [CanReadLocations]

    def get_queryset(self):
        if self.action in ('list', 'retrieve'):
            return locations_in_scope(self.request.user)
        return Location.objects.all()


class PatrolViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing patrols
    """
    queryset = Patrol.objects.all()
    serializer_class = PatrolSerializer
    permission_classes = [CanReadPatrols]
    
    def get_queryset(self):
        user = self.request.user
        if self.action in ('list', 'retrieve'):
            return patrols_in_scope(user)
        if user.is_superuser or user.is_staff:
            return Patrol.objects.all()
        elif user.role == 'village_leader':
            return Patrol.objects.filter(village=user.location)
        elif user.role == 'shift_leader':
            return Patrol.objects.filter(shift_leader=user)
        else:
            return Patrol.objects.filter(members=user)


class AttendanceViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing attendance records
    """
    queryset = Attendance.objects.all()
    serializer_class = AttendanceSerializer
    permission_classes = [CanReadAttendance]
    
    def get_queryset(self):
        user = self.request.user
        if self.action in ('list', 'retrieve'):
            return attendances_in_scope(user)
        if user.is_superuser or user.is_staff:
            return Attendance.objects.all()
        elif user.role == 'shift_leader':
            return Attendance.objects.filter(patrol__shift_leader=user)
        elif user.role == 'village_leader':
            return Attendance.objects.filter(patrol__village=user.location)
        else:
            return Attendance.objects.filter(member=user)


class PatrolReportViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing patrol reports
    """
    queryset = PatrolReport.objects.all()
    serializer_class = PatrolReportSerializer
    permission_classes = [CanReadPatrolReports]
    
    def get_queryset(self):
        user = self.request.user
        if self.action in ('list', 'retrieve'):
            return reports_in_scope(user)
        if user.is_superuser or user.is_staff:
            return PatrolReport.objects.all()
        elif user.role == 'shift_leader':
            return PatrolReport.objects.filter(submitted_by=user)
        elif user.role == 'village_leader':
            return PatrolReport.objects.filter(patrol__village=user.location)
        else:
            return PatrolReport.objects.none()


@require_http_methods(["GET"])
def health_check(request):
    """
    Health check endpoint for monitoring and load balancers.
    Returns 200 if the application is healthy.
    """
    health_status = {
        'status': 'healthy',
        'database': 'ok',
        'cache': 'ok',
    }
    
    status_code = 200
    
    # Check database connection
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except Exception as e:
        health_status['database'] = 'error'
        health_status['database_error'] = str(e)
        health_status['status'] = 'unhealthy'
        status_code = 503
    
    # Check cache (if configured)
    try:
        cache.set('health_check', 'ok', 10)
        if cache.get('health_check') != 'ok':
            health_status['cache'] = 'error'
            health_status['status'] = 'degraded'
    except Exception as e:
        health_status['cache'] = 'error'
        health_status['cache_error'] = str(e)
        if health_status['status'] == 'healthy':
            health_status['status'] = 'degraded'
    
    return JsonResponse(health_status, status=status_code)
