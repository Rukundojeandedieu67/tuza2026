from rest_framework import permissions
from rest_framework.permissions import SAFE_METHODS

from .authorization import (
    can_view_attendance,
    can_view_patrol,
    can_view_report,
    can_manage_locations,
    is_authenticated_active,
    is_higher_level_leader,
    is_shift_leader,
    is_village_leader,
)


class ReadAuthorizationPermission(permissions.BasePermission):
    """Apply centralized authorization to API list and retrieve actions."""

    def can_view_list(self, user):
        return False

    def can_view_object(self, user, obj):
        return False

    def has_permission(self, request, view):
        if getattr(view, 'action', None) not in ('list', 'retrieve'):
            return permissions.IsAuthenticated().has_permission(request, view)
        return is_authenticated_active(request.user) and self.can_view_list(request.user)

    def has_object_permission(self, request, view, obj):
        if (
            request.method not in SAFE_METHODS
            or getattr(view, 'action', None) != 'retrieve'
        ):
            return True
        return is_authenticated_active(request.user) and self.can_view_object(
            request.user,
            obj,
        )


class CanReadLocations(ReadAuthorizationPermission):
    def can_view_list(self, user):
        return can_manage_locations(user, 'view')

    def can_view_object(self, user, obj):
        return can_manage_locations(user, 'view', obj)


class CanReadPatrols(ReadAuthorizationPermission):
    def can_view_list(self, user):
        return can_view_patrol(user)

    def can_view_object(self, user, obj):
        return can_view_patrol(user, obj)


class CanReadAttendance(ReadAuthorizationPermission):
    def can_view_list(self, user):
        return can_view_attendance(user)

    def can_view_object(self, user, obj):
        return can_view_attendance(user, obj)


class CanReadPatrolReports(ReadAuthorizationPermission):
    def can_view_list(self, user):
        return can_view_report(user)

    def can_view_object(self, user, obj):
        return can_view_report(user, obj)


class IsVillageLeader(permissions.BasePermission):
    """Permission check for Village Leader role"""

    def has_permission(self, request, view):
        return is_village_leader(request.user)


class IsShiftLeader(permissions.BasePermission):
    """Permission check for Shift Leader role"""

    def has_permission(self, request, view):
        return is_shift_leader(request.user)


class IsHigherLevelLeader(permissions.BasePermission):
    """Permission check for Cell, Sector, or District Leader roles"""

    def has_permission(self, request, view):
        return is_higher_level_leader(request.user)

