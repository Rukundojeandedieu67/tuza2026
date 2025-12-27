from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.db import transaction
from core.models import User, Patrol, Attendance, PatrolReport, AuditLog, PatrolSite
from datetime import datetime, date
import json


@csrf_exempt
@require_POST
def ussd_handler(request):
    """
    USSD Handler - Processes USSD requests
    Expected POST parameters:
    - phoneNumber: User's phone number
    - sessionId: USSD session ID
    - text: User input (menu selections)
    """
    phone_number = request.POST.get('phoneNumber', '').strip()
    session_id = request.POST.get('sessionId', '')
    text = request.POST.get('text', '').strip()
    
    if not phone_number:
        return HttpResponse("END Invalid request. Phone number required.")
    
    # Get or create user
    try:
        user = User.objects.get(phone_number=phone_number)
    except User.DoesNotExist:
        return HttpResponse("END Your phone number is not registered. Please contact your Village Leader.")
    
    if not user.is_active:
        return HttpResponse("END Your account is inactive. Please contact your Village Leader.")
    
    # Parse user input
    menu_stack = text.split('*') if text else []
    
    # Route based on role and menu stack
    response = route_ussd_menu(user, menu_stack, session_id)
    
    return HttpResponse(response)


def route_ussd_menu(user, menu_stack, session_id):
    """Route USSD menu based on user role and current menu position"""
    role = user.role
    
    if not menu_stack:
        # Main menu based on role
        return get_main_menu(user)
    
    first_option = menu_stack[0]
    
    if role == 'village_leader':
        return handle_village_leader_menu(user, menu_stack, session_id)
    elif role == 'shift_leader':
        return handle_shift_leader_menu(user, menu_stack, session_id)
    elif role == 'member':
        return handle_member_menu(user, menu_stack, session_id)
    else:
        return "END Your role does not have USSD access. Please use the web dashboard."


def get_main_menu(user):
    """Generate main menu based on user role"""
    if user.role == 'village_leader':
        return """CON IRONDO RWANDA - Village Leader
1. Create Patrol
2. Assign Shift Leader
3. View Patrols
4. View Reports
0. Exit"""
    
    elif user.role == 'shift_leader':
        return """CON IRONDO RWANDA - Shift Leader
1. Mark Attendance
2. Submit Report
3. View My Patrols
0. Exit"""
    
    elif user.role == 'member':
        return """CON IRONDO RWANDA - Member
1. View Upcoming Patrols
2. View My Attendance
0. Exit"""
    
    return "END Access denied."


def handle_village_leader_menu(user, menu_stack, session_id):
    """Handle Village Leader USSD menu"""
    if len(menu_stack) == 1:
        option = menu_stack[0]
        
        if option == '1':  # Create Patrol
            return get_create_patrol_sites(user)
        elif option == '2':  # Assign Shift Leader
            return get_assign_shift_leader_patrols(user)
        elif option == '3':  # View Patrols
            return get_view_patrols(user)
        elif option == '4':  # View Reports
            return get_view_reports(user)
        elif option == '0':
            return "END Thank you for using IRONDO RWANDA."
        else:
            return "END Invalid option. Please try again."
    
    elif len(menu_stack) == 2:
        first = menu_stack[0]
        second = menu_stack[1]
        
        if first == '1':  # Create Patrol - Select Site
            return handle_create_patrol_site(user, second, menu_stack)
        elif first == '2':  # Assign Shift Leader - Select Patrol
            return handle_assign_shift_leader_patrol(user, second, menu_stack)
    
    # Handle deeper menu levels
    return handle_deep_menu(user, menu_stack, session_id)


def handle_shift_leader_menu(user, menu_stack, session_id):
    """Handle Shift Leader USSD menu"""
    if len(menu_stack) == 1:
        option = menu_stack[0]
        
        if option == '1':  # Mark Attendance
            return get_mark_attendance_patrols(user)
        elif option == '2':  # Submit Report
            return get_submit_report_patrols(user)
        elif option == '3':  # View My Patrols
            return get_shift_leader_patrols(user)
        elif option == '0':
            return "END Thank you for using IRONDO RWANDA."
        else:
            return "END Invalid option. Please try again."
    
    elif len(menu_stack) == 2:
        first = menu_stack[0]
        second = menu_stack[1]
        
        if first == '1':  # Mark Attendance - Select Patrol
            return handle_mark_attendance_patrol(user, second, menu_stack)
        elif first == '2':  # Submit Report - Select Patrol
            return handle_submit_report_patrol(user, second, menu_stack)
    
    # Handle deeper menu levels for attendance marking
    return handle_deep_menu(user, menu_stack, session_id)


def handle_member_menu(user, menu_stack, session_id):
    """Handle Member USSD menu"""
    if len(menu_stack) == 1:
        option = menu_stack[0]
        
        if option == '1':  # View Upcoming Patrols
            return get_member_upcoming_patrols(user)
        elif option == '2':  # View My Attendance
            return get_member_attendance(user)
        elif option == '0':
            return "END Thank you for using IRONDO RWANDA."
        else:
            return "END Invalid option. Please try again."
    
    return "END Invalid option. Please try again."


def get_create_patrol_sites(user):
    """Get list of patrol sites for creating patrol"""
    sites = PatrolSite.objects.filter(village=user.location)
    if not sites.exists():
        return "END No patrol sites found. Please create sites first."
    
    menu = "CON Select Patrol Site:\n"
    for idx, site in enumerate(sites, 1):
        menu += f"{idx}. {site.name}\n"
    menu += "0. Back"
    
    return menu


def handle_create_patrol_site(user, site_option, menu_stack):
    """Handle site selection for patrol creation"""
    sites = list(PatrolSite.objects.filter(village=user.location))
    
    if site_option == '0':
        return get_main_menu(user)
    
    try:
        site_idx = int(site_option) - 1
        if 0 <= site_idx < len(sites):
            # Store in session (simplified - in production use proper session storage)
            return "CON Enter patrol date (DD-MM-YYYY):\n0. Back"
    except ValueError:
        return "END Invalid selection. Please try again."
    
    return "END Invalid selection. Please try again."


def get_assign_shift_leader_patrols(user):
    """Get list of patrols without shift leader"""
    patrols = Patrol.objects.filter(
        village=user.location,
        shift_leader__isnull=True,
        status='scheduled'
    ).order_by('date', 'start_time')[:10]
    
    if not patrols.exists():
        return "END No unassigned patrols found."
    
    menu = "CON Select Patrol:\n"
    for idx, patrol in enumerate(patrols, 1):
        menu += f"{idx}. {patrol.site.name} - {patrol.date}\n"
    menu += "0. Back"
    
    return menu


def handle_assign_shift_leader_patrol(user, patrol_option, menu_stack):
    """Handle patrol selection for shift leader assignment"""
    patrols = list(Patrol.objects.filter(
        village=user.location,
        shift_leader__isnull=True,
        status='scheduled'
    ).order_by('date', 'start_time')[:10])
    
    if patrol_option == '0':
        return get_main_menu(user)
    
    try:
        patrol_idx = int(patrol_option) - 1
        if 0 <= patrol_idx < len(patrols):
            patrol = patrols[patrol_idx]
            # Get available shift leaders
            shift_leaders = User.objects.filter(
                role='shift_leader',
                location=user.location
            )[:10]
            
            if not shift_leaders.exists():
                return "END No shift leaders available."
            
            menu = "CON Select Shift Leader:\n"
            for idx, leader in enumerate(shift_leaders, 1):
                menu += f"{idx}. {leader.username}\n"
            menu += "0. Back"
            
            return menu
    except ValueError:
        return "END Invalid selection. Please try again."
    
    return "END Invalid selection. Please try again."


def get_mark_attendance_patrols(user):
    """Get list of assigned patrols for attendance marking"""
    today = timezone.now().date()
    patrols = Patrol.objects.filter(
        shift_leader=user,
        status__in=['scheduled', 'in_progress'],
        date__lte=today
    ).order_by('-date', '-start_time')[:10]
    
    if not patrols.exists():
        return "END No assigned patrols found."
    
    menu = "CON Select Patrol:\n"
    for idx, patrol in enumerate(patrols, 1):
        menu += f"{idx}. {patrol.site.name} - {patrol.date}\n"
    menu += "0. Back"
    
    return menu


def handle_mark_attendance_patrol(user, patrol_option, menu_stack):
    """Handle patrol selection for attendance marking"""
    patrols = list(Patrol.objects.filter(
        shift_leader=user,
        status__in=['scheduled', 'in_progress']
    ).order_by('-date', '-start_time')[:10])
    
    if patrol_option == '0':
        return get_main_menu(user)
    
    try:
        patrol_idx = int(patrol_option) - 1
        if 0 <= patrol_idx < len(patrols):
            patrol = patrols[patrol_idx]
            members = patrol.members.all()
            
            if not members.exists():
                return "END No members assigned to this patrol."
            
            menu = "CON Mark Attendance:\n"
            for idx, member in enumerate(members, 1):
                # Check if already marked
                existing = Attendance.objects.filter(patrol=patrol, member=member).first()
                status_icon = "✓" if existing else "○"
                menu += f"{idx}. {status_icon} {member.username}\n"
            menu += "0. Back"
            
            return menu
    except ValueError:
        return "END Invalid selection. Please try again."
    
    return "END Invalid selection. Please try again."


def get_submit_report_patrols(user):
    """Get list of completed patrols for report submission"""
    patrols = Patrol.objects.filter(
        shift_leader=user,
        status='completed'
    ).exclude(report__isnull=False).order_by('-date')[:10]
    
    if not patrols.exists():
        return "END No patrols requiring reports."
    
    menu = "CON Select Patrol for Report:\n"
    for idx, patrol in enumerate(patrols, 1):
        menu += f"{idx}. {patrol.site.name} - {patrol.date}\n"
    menu += "0. Back"
    
    return menu


def handle_submit_report_patrol(user, patrol_option, menu_stack):
    """Handle patrol selection for report submission"""
    patrols = list(Patrol.objects.filter(
        shift_leader=user,
        status='completed'
    ).exclude(report__isnull=False).order_by('-date')[:10])
    
    if patrol_option == '0':
        return get_main_menu(user)
    
    try:
        patrol_idx = int(patrol_option) - 1
        if 0 <= patrol_idx < len(patrols):
            return "CON Enter observations:\n(Text input required)\n0. Back"
    except ValueError:
        return "END Invalid selection. Please try again."
    
    return "END Invalid selection. Please try again."


def get_view_patrols(user):
    """View patrols for village leader"""
    patrols = Patrol.objects.filter(village=user.location).order_by('-date')[:5]
    
    if not patrols.exists():
        return "END No patrols found."
    
    response = "END Recent Patrols:\n"
    for patrol in patrols:
        response += f"{patrol.site.name} - {patrol.date}\n"
        response += f"Leader: {patrol.shift_leader.username if patrol.shift_leader else 'Unassigned'}\n"
        response += f"Status: {patrol.get_status_display()}\n\n"
    
    return response


def get_view_reports(user):
    """View reports for village leader"""
    reports = PatrolReport.objects.filter(
        patrol__village=user.location
    ).order_by('-submitted_at')[:5]
    
    if not reports.exists():
        return "END No reports found."
    
    response = "END Recent Reports:\n"
    for report in reports:
        response += f"Patrol: {report.patrol.site.name} - {report.patrol.date}\n"
        response += f"Status: {report.get_status_display()}\n"
        response += f"Level: {report.current_level}\n\n"
    
    return response


def get_shift_leader_patrols(user):
    """View assigned patrols for shift leader"""
    patrols = Patrol.objects.filter(shift_leader=user).order_by('-date')[:5]
    
    if not patrols.exists():
        return "END No assigned patrols found."
    
    response = "END My Patrols:\n"
    for patrol in patrols:
        response += f"{patrol.site.name} - {patrol.date}\n"
        response += f"Status: {patrol.get_status_display()}\n\n"
    
    return response


def get_member_upcoming_patrols(user):
    """View upcoming patrols for member"""
    today = timezone.now().date()
    patrols = Patrol.objects.filter(
        members=user,
        date__gte=today,
        status='scheduled'
    ).order_by('date', 'start_time')[:5]
    
    if not patrols.exists():
        return "END No upcoming patrols."
    
    response = "END Upcoming Patrols:\n"
    for patrol in patrols:
        response += f"{patrol.site.name}\n"
        response += f"Date: {patrol.date}\n"
        response += f"Time: {patrol.start_time}\n\n"
    
    return response


def get_member_attendance(user):
    """View attendance history for member"""
    attendances = Attendance.objects.filter(member=user).order_by('-marked_at')[:5]
    
    if not attendances.exists():
        return "END No attendance records found."
    
    response = "END My Attendance:\n"
    for att in attendances:
        response += f"{att.patrol.site.name} - {att.patrol.date}\n"
        response += f"Status: {att.get_status_display()}\n\n"
    
    return response


def handle_deep_menu(user, menu_stack, session_id):
    """Handle deeper menu levels (simplified - expand as needed)"""
    # This is a placeholder for more complex menu handling
    # In production, implement proper state management
    return "END Menu navigation not fully implemented. Please contact support."

