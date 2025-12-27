from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.contrib import messages
from django.db.models import Q, Count, Sum
from django.utils import timezone
from django.http import JsonResponse
from core.models import (
    User, Location, Patrol, Attendance, PatrolReport, 
    AuditLog, PatrolSite
)
from core.permissions import IsVillageLeader, IsShiftLeader, IsHigherLevelLeader
from datetime import datetime, timedelta


@login_required
def dashboard_home(request):
    """
    Dashboard home page - shows different views based on role
    
    Access Control:
    - Superuser/Staff: Full admin dashboard with all data
    - Village Leader: Village-level dashboard with patrol management
    - Shift Leader: Personal dashboard with assigned patrols and reports
    - Cell/Sector/District Leader: Approval dashboard for reports
    - Member: Personal dashboard with assigned patrols and attendance
    """
    user = request.user
    
    context = {
        'user': user,
    }
    
    # Admin/Superuser Dashboard - Full access to all data
    if user.is_superuser or user.is_staff:
        patrols = Patrol.objects.all().order_by('-date')[:10]
        reports = PatrolReport.objects.all().order_by('-submitted_at')[:10]
        
        context.update({
            'patrols': patrols,
            'reports': reports,
            'total_patrols': Patrol.objects.count(),
            'pending_patrols': Patrol.objects.filter(shift_leader__isnull=True).count(),
            'pending_reports': PatrolReport.objects.filter(status__in=['submitted', 'approved_village', 'approved_cell', 'approved_sector']).count(),
        })
        return render(request, 'dashboard/admin_home.html', context)
    
    # Village Leader Dashboard - Manage village patrols
    elif user.role == 'village_leader':
        if not user.location:
            messages.error(request, 'Your account is not associated with a location. Please contact an administrator.')
            return redirect('login')
            
        patrols = Patrol.objects.filter(village=user.location).order_by('-date')[:10]
        reports = PatrolReport.objects.filter(patrol__village=user.location).order_by('-submitted_at')[:5]
        
        context.update({
            'patrols': patrols,
            'reports': reports,
            'pending_patrols': Patrol.objects.filter(village=user.location, shift_leader__isnull=True).count(),
            'total_patrols': Patrol.objects.filter(village=user.location).count(),
        })
        return render(request, 'dashboard/village_leader_home.html', context)
    
    # Shift Leader Dashboard - View assigned patrols and submit reports
    elif user.role == 'shift_leader':
        today = timezone.now().date()
        assigned_patrols = Patrol.objects.filter(
            shift_leader=user,
            date__gte=today
        ).order_by('date', 'start_time')[:10]
        
        context.update({
            'assigned_patrols': assigned_patrols,
            'pending_reports': Patrol.objects.filter(
                shift_leader=user,
                status='completed'
            ).exclude(report__isnull=False).count(),
        })
        return render(request, 'dashboard/shift_leader_home.html', context)
    
    # Higher Level Leader Dashboard (Cell, Sector, District) - Approve reports
    elif user.role in ['cell_leader', 'sector_leader', 'district_leader']:
        if not user.location:
            messages.error(request, 'Your account is not associated with a location. Please contact an administrator.')
            return redirect('login')
            
        level = user.role.replace('_leader', '')
        reports_queryset = PatrolReport.objects.filter(
            current_level=level,
            status__in=['submitted', 'approved_village', 'approved_cell', 'approved_sector']
        ).order_by('-submitted_at')
        reports = reports_queryset[:10]
        
        context.update({
            'reports': reports,
            'pending_approvals': reports_queryset.filter(status__in=['submitted', 'approved_village']).count(),
        })
        return render(request, 'dashboard/higher_leader_home.html', context)
    
    # Member Dashboard - View assigned patrols and attendance
    elif user.role == 'member':
        today = timezone.now().date()
        # Upcoming patrols
        upcoming_patrols = Patrol.objects.filter(
            members=user,
            date__gte=today
        ).prefetch_related('attendances').order_by('date', 'start_time')[:10]
        
        # Recent patrols (past 30 days)
        recent_patrols = Patrol.objects.filter(
            members=user,
            date__gte=today - timedelta(days=30),
            date__lt=today
        ).prefetch_related('attendances').order_by('-date', '-start_time')[:10]
        
        # Add user attendance to each patrol for template access
        all_patrols = list(upcoming_patrols) + list(recent_patrols)
        for patrol in all_patrols:
            patrol.user_attendance = patrol.attendances.filter(member=user).first()
        
        # Attendance statistics
        user_attendances = Attendance.objects.filter(member=user)
        total_attendance = user_attendances.count()
        present_count = user_attendances.filter(status='present').count()
        
        context.update({
            'upcoming_patrols': upcoming_patrols,
            'recent_patrols': recent_patrols,
            'total_attendance': total_attendance,
            'present_count': present_count,
        })
        return render(request, 'dashboard/member_home.html', context)
    
    # Unknown role - deny access
    else:
        messages.error(request, f'Your role ({user.get_role_display()}) does not have dashboard access. Please contact an administrator.')
        return redirect('login')


@login_required
def patrol_list(request):
    """List all patrols based on user role"""
    user = request.user
    
    if user.role == 'village_leader':
        patrols = Patrol.objects.filter(village=user.location)
    elif user.role == 'shift_leader':
        patrols = Patrol.objects.filter(shift_leader=user)
    elif user.role == 'member':
        patrols = Patrol.objects.filter(members=user)
    elif user.role in ['cell_leader', 'sector_leader', 'district_leader']:
        # Show patrols in jurisdiction
        patrols = Patrol.objects.filter(
            village__parent__parent__parent=user.location
        )
    else:
        patrols = Patrol.objects.none()
    
    # Filtering
    status_filter = request.GET.get('status')
    if status_filter:
        patrols = patrols.filter(status=status_filter)
    
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    if date_from:
        patrols = patrols.filter(date__gte=date_from)
    if date_to:
        patrols = patrols.filter(date__lte=date_to)
    
    patrols = patrols.order_by('-date', '-start_time')
    
    context = {
        'patrols': patrols,
        'user': user,
    }
    return render(request, 'dashboard/patrol_list.html', context)


@login_required
def patrol_create(request):
    """Create a new patrol (Village Leader only)"""
    if request.user.role != 'village_leader':
        messages.error(request, 'Only Village Leaders can create patrols.')
        return redirect('dashboard_home')
    
    if request.method == 'POST':
        try:
            site_id = request.POST.get('site')
            date_str = request.POST.get('date')
            start_time_str = request.POST.get('start_time')
            end_time_str = request.POST.get('end_time')
            member_ids = request.POST.getlist('members')
            
            site = get_object_or_404(PatrolSite, id=site_id, village=request.user.location)
            
            patrol = Patrol.objects.create(
                village=request.user.location,
                site=site,
                date=datetime.strptime(date_str, '%Y-%m-%d').date(),
                start_time=datetime.strptime(start_time_str, '%H:%M').time(),
                end_time=datetime.strptime(end_time_str, '%H:%M').time(),
                created_by=request.user,
                status='scheduled'
            )
            
            # Add members
            members = User.objects.filter(id__in=member_ids, role='member', location=request.user.location)
            patrol.members.set(members)
            
            # Log action
            AuditLog.objects.create(
                user=request.user,
                action='create_patrol',
                model_name='Patrol',
                object_id=patrol.id,
                details=f'Created patrol at {site.name} on {patrol.date}',
                ip_address=get_client_ip(request)
            )
            
            messages.success(request, 'Patrol created successfully.')
            return redirect('patrol_detail', pk=patrol.id)
        except Exception as e:
            messages.error(request, f'Error creating patrol: {str(e)}')
    
    # GET request - show form
    sites = PatrolSite.objects.filter(village=request.user.location)
    members = User.objects.filter(role='member', location=request.user.location, is_active=True)
    
    context = {
        'sites': sites,
        'members': members,
    }
    return render(request, 'dashboard/patrol_create.html', context)


@login_required
def patrol_detail(request, pk):
    """View patrol details with role-based access control"""
    patrol = get_object_or_404(Patrol, pk=pk)
    
    # Check permissions based on role
    user = request.user
    has_access = False
    
    if user.is_superuser or user.is_staff:
        # Admins can view all patrols
        has_access = True
    elif user.role == 'village_leader':
        # Village leaders can view patrols in their village
        has_access = patrol.village == user.location
    elif user.role == 'shift_leader':
        # Shift leaders can view their assigned patrols
        has_access = patrol.shift_leader == user
    elif user.role == 'member':
        # Members can view patrols they are assigned to
        has_access = user in patrol.members.all()
    elif user.role in ['cell_leader', 'sector_leader', 'district_leader']:
        # Higher level leaders can view patrols in their jurisdiction
        if user.location:
            # Check if patrol village is in their jurisdiction
            village = patrol.village
            if village:
                if user.role == 'cell_leader' and village.parent == user.location:
                    has_access = True
                elif user.role == 'sector_leader' and village.parent and village.parent.parent == user.location:
                    has_access = True
                elif user.role == 'district_leader' and village.parent and village.parent.parent and village.parent.parent.parent == user.location:
                    has_access = True
    
    if not has_access:
        messages.error(request, 'You do not have permission to view this patrol.')
        return redirect('patrol_list')
    
    # Get attendance records
    attendances = Attendance.objects.filter(patrol=patrol)
    
    # Get report if exists, or create draft if shift leader
    report = None
    try:
        report = patrol.report
    except PatrolReport.DoesNotExist:
        if user.role == 'shift_leader' and patrol.shift_leader == user and patrol.status in ['in_progress', 'completed']:
            # Create draft report for shift leader
            report = PatrolReport.objects.create(
                patrol=patrol,
                submitted_by=user,
                observations='',
                status='draft'
            )
    
    context = {
        'patrol': patrol,
        'attendances': attendances,
        'report': report,
        'can_assign_leader': user.role == 'village_leader' and not patrol.shift_leader,
        'can_mark_attendance': user.role == 'shift_leader' and patrol.shift_leader == user,
        'can_submit_report': user.role == 'shift_leader' and patrol.shift_leader == user and patrol.status in ['in_progress', 'completed'],
    }
    return render(request, 'dashboard/patrol_detail.html', context)


@login_required
def assign_shift_leader(request, pk):
    """Assign shift leader to patrol (Village Leader only)"""
    if request.user.role != 'village_leader':
        messages.error(request, 'Only Village Leaders can assign shift leaders.')
        return redirect('dashboard_home')
    
    patrol = get_object_or_404(Patrol, pk=pk, village=request.user.location)
    
    if request.method == 'POST':
        leader_id = request.POST.get('shift_leader')
        leader = get_object_or_404(User, id=leader_id, role='shift_leader', location=request.user.location)
        
        patrol.shift_leader = leader
        patrol.save()
        
        # Log action
        AuditLog.objects.create(
            user=request.user,
            action='assign_shift_leader',
            model_name='Patrol',
            object_id=patrol.id,
            details=f'Assigned {leader.username} as shift leader',
            ip_address=get_client_ip(request)
        )
        
        messages.success(request, f'Shift Leader {leader.username} assigned successfully.')
        return redirect('patrol_detail', pk=patrol.id)
    
    # GET request
    shift_leaders = User.objects.filter(role='shift_leader', location=request.user.location, is_active=True)
    
    context = {
        'patrol': patrol,
        'shift_leaders': shift_leaders,
    }
    return render(request, 'dashboard/assign_shift_leader.html', context)


@login_required
def attendance_view(request, patrol_id):
    """View attendance for a patrol with role-based access control"""
    patrol = get_object_or_404(Patrol, pk=patrol_id)
    
    # Check permissions based on role
    user = request.user
    has_access = False
    can_mark = False
    
    if user.is_superuser or user.is_staff:
        # Admins can view all attendance
        has_access = True
    elif user.role == 'shift_leader':
        # Shift leaders can view and mark attendance for their assigned patrols
        has_access = patrol.shift_leader == user
        can_mark = has_access
    elif user.role == 'village_leader':
        # Village leaders can view attendance for patrols in their village
        has_access = patrol.village == user.location
    elif user.role == 'member':
        # Members can view attendance for patrols they are part of
        has_access = user in patrol.members.all()
    elif user.role in ['cell_leader', 'sector_leader', 'district_leader']:
        # Higher level leaders can view attendance in their jurisdiction
        if user.location and patrol.village:
            village = patrol.village
            if user.role == 'cell_leader' and village.parent == user.location:
                has_access = True
            elif user.role == 'sector_leader' and village.parent and village.parent.parent == user.location:
                has_access = True
            elif user.role == 'district_leader' and village.parent and village.parent.parent and village.parent.parent.parent == user.location:
                has_access = True
    
    if not has_access:
        messages.error(request, 'You do not have permission to view this attendance.')
        return redirect('patrol_list')
    
    attendances = Attendance.objects.filter(patrol=patrol)
    members = patrol.members.all()
    
    # Create attendance records for members without records
    for member in members:
        if not attendances.filter(member=member).exists():
            Attendance.objects.create(
                patrol=patrol,
                member=member,
                status='absent',
                marked_by=user if user.role == 'shift_leader' else None
            )
    
    attendances = Attendance.objects.filter(patrol=patrol)
    
    context = {
        'patrol': patrol,
        'attendances': attendances,
        'can_mark': can_mark,
    }
    return render(request, 'dashboard/attendance_view.html', context)


@login_required
def mark_attendance(request, patrol_id):
    """Mark attendance for patrol members (Shift Leader only)"""
    patrol = get_object_or_404(Patrol, pk=patrol_id)
    
    if request.user.role != 'shift_leader' or patrol.shift_leader != request.user:
        messages.error(request, 'Only the assigned Shift Leader can mark attendance.')
        return redirect('dashboard_home')
    
    if request.method == 'POST':
        try:
            attendance_data = request.POST.getlist('attendance')
            
            for data in attendance_data:
                member_id, status = data.split('-')
                member = get_object_or_404(User, id=member_id, role='member')
                
                attendance, created = Attendance.objects.update_or_create(
                    patrol=patrol,
                    member=member,
                    defaults={
                        'status': status,
                        'marked_by': request.user,
                    }
                )
                
                # Log action
                AuditLog.objects.create(
                    user=request.user,
                    action='mark_attendance',
                    model_name='Attendance',
                    object_id=attendance.id,
                    details=f'Marked {member.username} as {status}',
                    ip_address=get_client_ip(request)
                )
            
            # Update patrol status
            if patrol.status == 'scheduled':
                patrol.status = 'in_progress'
                patrol.save()
            
            messages.success(request, 'Attendance marked successfully.')
            return redirect('attendance_view', patrol_id=patrol.id)
        except Exception as e:
            messages.error(request, f'Error marking attendance: {str(e)}')
    
    return redirect('attendance_view', patrol_id=patrol.id)


@login_required
def report_list(request):
    """List reports based on user role with access control"""
    user = request.user
    
    # Members don't have access to reports
    if user.role == 'member':
        messages.error(request, 'Members do not have access to reports. Please contact your shift leader or village leader for report information.')
        return redirect('dashboard_home')
    
    if user.is_superuser or user.is_staff:
        # Admins can see all reports
        reports = PatrolReport.objects.all()
    elif user.role == 'shift_leader':
        reports = PatrolReport.objects.filter(submitted_by=user)
    elif user.role == 'village_leader':
        if not user.location:
            messages.error(request, 'Your account is not associated with a location.')
            return redirect('dashboard_home')
        reports = PatrolReport.objects.filter(patrol__village=user.location)
    elif user.role in ['cell_leader', 'sector_leader', 'district_leader']:
        level = user.role.replace('_leader', '')
        reports = PatrolReport.objects.filter(current_level=level)
    else:
        reports = PatrolReport.objects.none()
    
    # Filtering
    status_filter = request.GET.get('status')
    if status_filter:
        reports = reports.filter(status=status_filter)
    
    reports = reports.order_by('-submitted_at')
    
    context = {
        'reports': reports,
        'user': user,
    }
    return render(request, 'dashboard/report_list.html', context)


@login_required
def report_detail(request, pk):
    """View report details"""
    report = get_object_or_404(PatrolReport, pk=pk)
    
    # Check permissions
    user = request.user
    can_approve = False
    can_return = False
    
    if user.role == 'shift_leader' and report.submitted_by == user:
        pass  # Can view own reports
    elif user.role == 'village_leader' and report.patrol.village == user.location:
        pass  # Can view village reports
    elif user.role in ['cell_leader', 'sector_leader', 'district_leader']:
        level = user.role.replace('_leader', '')
        if report.current_level == level and report.status not in ['returned', 'draft']:
            can_approve = True
            can_return = True
    
    context = {
        'report': report,
        'patrol': report.patrol,
        'can_approve': can_approve,
        'can_return': can_return,
        'can_submit': user.role == 'shift_leader' and report.submitted_by == user and report.status == 'draft',
    }
    return render(request, 'dashboard/report_detail.html', context)


@login_required
def submit_report(request, pk):
    """Submit patrol report (Shift Leader only)"""
    patrol = get_object_or_404(Patrol, pk=pk)
    
    if request.user.role != 'shift_leader' or patrol.shift_leader != request.user:
        messages.error(request, 'You can only submit reports for your assigned patrols.')
        return redirect('dashboard_home')
    
    # Get or create report
    report, created = PatrolReport.objects.get_or_create(
        patrol=patrol,
        defaults={
            'submitted_by': request.user,
            'observations': '',
            'status': 'draft',
        }
    )
    
    if request.method == 'POST':
        report.observations = request.POST.get('observations', '')
        report.incidents = request.POST.get('incidents', '')
        report.actions_taken = request.POST.get('actions_taken', '')
        report.status = 'submitted'
        report.current_level = 'village'
        report.save()
        
        # Update patrol status
        report.patrol.status = 'completed'
        report.patrol.save()
        
        # Log action
        AuditLog.objects.create(
            user=request.user,
            action='submit_report',
            model_name='PatrolReport',
            object_id=report.id,
            details='Report submitted',
            ip_address=get_client_ip(request)
        )
        
        messages.success(request, 'Report submitted successfully.')
        return redirect('report_detail', pk=report.id)
    
    context = {
        'report': report,
        'patrol': report.patrol,
    }
    return render(request, 'dashboard/report_submit.html', context)


@login_required
def approve_report(request, pk):
    """Approve report (Higher level leaders)"""
    report = get_object_or_404(PatrolReport, pk=pk)
    
    if request.user.role not in ['cell_leader', 'sector_leader', 'district_leader']:
        messages.error(request, 'You do not have permission to approve reports.')
        return redirect('dashboard_home')
    
    level = request.user.role.replace('_leader', '')
    if report.current_level != level:
        messages.error(request, 'This report is not at your level for approval.')
        return redirect('report_detail', pk=report.id)
    
    if request.method == 'POST':
        report.approve(request.user)
        messages.success(request, 'Report approved and escalated.')
        return redirect('report_detail', pk=report.id)
    
    return redirect('report_detail', pk=report.id)


@login_required
def return_report(request, pk):
    """Return report for correction (Higher level leaders)"""
    report = get_object_or_404(PatrolReport, pk=pk)
    
    if request.user.role not in ['cell_leader', 'sector_leader', 'district_leader']:
        messages.error(request, 'You do not have permission to return reports.')
        return redirect('dashboard_home')
    
    level = request.user.role.replace('_leader', '')
    if report.current_level != level:
        messages.error(request, 'This report is not at your level.')
        return redirect('report_detail', pk=report.id)
    
    if request.method == 'POST':
        comments = request.POST.get('comments', '')
        if not comments:
            messages.error(request, 'Please provide comments for returning the report.')
            return redirect('report_detail', pk=report.id)
        
        report.return_report(request.user, comments)
        messages.success(request, 'Report returned for correction.')
        return redirect('report_detail', pk=report.id)
    
    context = {
        'report': report,
    }
    return render(request, 'dashboard/return_report.html', context)


@login_required
def analytics_view(request):
    """Analytics dashboard for leaders"""
    user = request.user
    
    if not (user.is_superuser or user.is_staff) and user.role not in ['village_leader', 'cell_leader', 'sector_leader', 'district_leader']:
        messages.error(request, 'You do not have access to analytics.')
        return redirect('dashboard_home')
    
    # Get date range
    date_from = request.GET.get('date_from', (timezone.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
    date_to = request.GET.get('date_to', timezone.now().strftime('%Y-%m-%d'))
    
    # Filter patrols based on role
    if user.is_superuser or user.is_staff:
        # Admin can see all patrols
        patrols = Patrol.objects.filter(date__range=[date_from, date_to])
    elif user.role == 'village_leader':
        patrols = Patrol.objects.filter(village=user.location, date__range=[date_from, date_to])
    elif user.role in ['cell_leader', 'sector_leader', 'district_leader']:
        patrols = Patrol.objects.filter(
            village__parent__parent__parent=user.location,
            date__range=[date_from, date_to]
        )
    else:
        patrols = Patrol.objects.none()
    
    # Calculate statistics
    total_patrols = patrols.count()
    completed_patrols = patrols.filter(status='completed').count()
    
    # Attendance statistics
    attendances = Attendance.objects.filter(patrol__in=patrols)
    total_attendance = attendances.count()
    present_count = attendances.filter(status='present').count()
    absent_count = attendances.filter(status='absent').count()
    
    # Report statistics
    reports = PatrolReport.objects.filter(patrol__in=patrols)
    total_reports = reports.count()
    approved_reports = reports.filter(status__startswith='approved').count()
    
    context = {
        'user': user,
        'date_from': date_from,
        'date_to': date_to,
        'total_patrols': total_patrols,
        'completed_patrols': completed_patrols,
        'total_attendance': total_attendance,
        'present_count': present_count,
        'absent_count': absent_count,
        'total_reports': total_reports,
        'approved_reports': approved_reports,
    }
    return render(request, 'dashboard/analytics.html', context)


@login_required
def audit_logs(request):
    """View audit logs"""
    user = request.user
    
    if not (user.is_superuser or user.is_staff) and user.role not in ['village_leader', 'cell_leader', 'sector_leader', 'district_leader']:
        messages.error(request, 'You do not have access to audit logs.')
        return redirect('dashboard_home')
    
    logs_queryset = AuditLog.objects.all().order_by('-created_at')
    
    # Filter by action if provided
    action_filter = request.GET.get('action')
    if action_filter:
        logs_queryset = logs_queryset.filter(action=action_filter)
    
    logs = logs_queryset[:100]
    
    context = {
        'logs': logs,
    }
    return render(request, 'dashboard/audit_logs.html', context)


@login_required
def logout_view(request):
    """Custom logout view that accepts GET requests"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')


def get_client_ip(request):
    """Get client IP address from request"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

