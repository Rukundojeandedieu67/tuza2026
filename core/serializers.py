from rest_framework import serializers
from .models import Location, Patrol, Attendance, PatrolReport, User


class LocationSerializer(serializers.ModelSerializer):
    full_path = serializers.CharField(source='get_full_path', read_only=True)
    code = serializers.CharField(read_only=True)  # Auto-generated, read-only
    
    class Meta:
        model = Location
        fields = ['id', 'name', 'level', 'parent', 'code', 'full_path', 'created_at']


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'phone_number', 'role', 'location']


class PatrolSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    shift_leader_name = serializers.CharField(source='shift_leader.username', read_only=True)
    site_name = serializers.CharField(source='site.name', read_only=True)
    village_name = serializers.CharField(source='village.name', read_only=True)
    members_list = UserSerializer(source='members', many=True, read_only=True)
    
    class Meta:
        model = Patrol
        fields = ['id', 'village', 'village_name', 'site', 'site_name', 'date', 'start_time', 
                  'end_time', 'shift_leader', 'shift_leader_name', 'members', 'members_list',
                  'created_by', 'created_by_name', 'status', 'created_at', 'updated_at']


class AttendanceSerializer(serializers.ModelSerializer):
    member_name = serializers.CharField(source='member.username', read_only=True)
    patrol_info = serializers.CharField(source='patrol.__str__', read_only=True)
    
    class Meta:
        model = Attendance
        fields = ['id', 'patrol', 'patrol_info', 'member', 'member_name', 'status', 
                  'marked_by', 'marked_at', 'notes']


class PatrolReportSerializer(serializers.ModelSerializer):
    patrol_info = PatrolSerializer(source='patrol', read_only=True)
    submitted_by_name = serializers.CharField(source='submitted_by.username', read_only=True)
    
    class Meta:
        model = PatrolReport
        fields = ['id', 'patrol', 'patrol_info', 'submitted_by', 'submitted_by_name',
                  'observations', 'incidents', 'actions_taken', 'status', 'current_level',
                  'returned_comments', 'submitted_at', 'updated_at']

