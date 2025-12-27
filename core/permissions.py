from rest_framework import permissions


class IsVillageLeader(permissions.BasePermission):
    """Permission check for Village Leader role"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'village_leader'


class IsShiftLeader(permissions.BasePermission):
    """Permission check for Shift Leader role"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'shift_leader'


class IsHigherLevelLeader(permissions.BasePermission):
    """Permission check for Cell, Sector, or District Leader roles"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role in [
            'cell_leader', 'sector_leader', 'district_leader'
        ]

