from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Location, PatrolSite, Patrol, Attendance, PatrolReport, AuditLog


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'phone_number', 'role', 'location', 'is_active', 'created_at']
    list_filter = ['role', 'is_active', 'created_at']
    search_fields = ['username', 'phone_number', 'email']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Irondo Information', {'fields': ('phone_number', 'role', 'location')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Irondo Information', {'fields': ('phone_number', 'role', 'location')}),
    )


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ['name', 'level', 'parent', 'code', 'created_at']
    list_filter = ['level', 'created_at']
    search_fields = ['name', 'code']
    raw_id_fields = ['parent']
    readonly_fields = ['code']  # Code is auto-generated
    
    def get_readonly_fields(self, request, obj=None):
        # Make code read-only when editing, but allow it to be auto-generated on create
        if obj:  # editing an existing object
            return ['code']
        return []  # creating a new object, code will be auto-generated


@admin.register(PatrolSite)
class PatrolSiteAdmin(admin.ModelAdmin):
    list_display = ['name', 'village', 'created_at']
    list_filter = ['village', 'created_at']
    search_fields = ['name', 'village__name']


@admin.register(Patrol)
class PatrolAdmin(admin.ModelAdmin):
    list_display = ['site', 'date', 'start_time', 'shift_leader', 'status', 'created_by', 'created_at']
    list_filter = ['status', 'date', 'village', 'created_at']
    search_fields = ['site__name', 'shift_leader__username']
    raw_id_fields = ['shift_leader', 'created_by', 'village', 'site']
    filter_horizontal = ['members']
    date_hierarchy = 'date'


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['patrol', 'member', 'status', 'marked_by', 'marked_at']
    list_filter = ['status', 'marked_at', 'patrol__date']
    search_fields = ['member__username', 'patrol__site__name']
    raw_id_fields = ['patrol', 'member', 'marked_by']


@admin.register(PatrolReport)
class PatrolReportAdmin(admin.ModelAdmin):
    list_display = ['patrol', 'submitted_by', 'status', 'current_level', 'submitted_at']
    list_filter = ['status', 'current_level', 'submitted_at']
    search_fields = ['patrol__site__name', 'submitted_by__username']
    raw_id_fields = ['patrol', 'submitted_by']
    readonly_fields = ['submitted_at', 'updated_at']


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'action', 'model_name', 'object_id', 'created_at']
    list_filter = ['action', 'model_name', 'created_at']
    search_fields = ['user__username', 'details']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'

