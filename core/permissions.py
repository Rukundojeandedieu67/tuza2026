from rest_framework import permissions

from .authorization import is_higher_level_leader, is_shift_leader, is_village_leader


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

