"""Reusable authorization policies for IRONDO application operations."""

from django.db.models import Q

from .models import Attendance, AuditLog, Location, Patrol, PatrolReport


ROLE_LOCATION_LEVELS = {
    'member': 'village',
    'shift_leader': 'village',
    'village_leader': 'village',
    'cell_leader': 'cell',
    'sector_leader': 'sector',
    'district_leader': 'district',
}

HIGHER_LEVEL_ROLES = ('cell_leader', 'sector_leader', 'district_leader')
AUDIT_LOG_ROLES = ('village_leader',) + HIGHER_LEVEL_ROLES
ACTIVE_PATROL_STATES = ('scheduled', 'in_progress')
SUBMITTABLE_PATROL_STATES = ('in_progress', 'completed')
SUBMITTABLE_REPORT_STATES = ('draft', 'returned')

# The current model cannot distinguish a report awaiting district review from
# one already approved by the district, so district approval fails closed.
REVIEWABLE_REPORT_STATES = {
    'village': ('submitted',),
    'cell': ('approved_cell',),
    'sector': ('approved_sector',),
}


def is_authenticated_active(user):
    """Return whether a user is authenticated and active."""
    return bool(
        user
        and getattr(user, 'is_authenticated', False)
        and getattr(user, 'is_active', False)
    )


def _has_model_permission(user, permission):
    if not is_authenticated_active(user):
        return False
    if user.is_superuser:
        return True
    return bool(user.is_staff and user.has_perm('core.%s' % permission))


def has_role(user, role):
    """Check a role only when the user's assigned location matches that role."""
    if not is_authenticated_active(user) or getattr(user, 'role', None) != role:
        return False

    expected_level = ROLE_LOCATION_LEVELS.get(role)
    location_id = getattr(user, 'location_id', None)
    if not expected_level or not location_id:
        return False
    return user.location.level == expected_level


def is_village_leader(user):
    return has_role(user, 'village_leader')


def is_shift_leader(user):
    return has_role(user, 'shift_leader')


def is_higher_level_leader(user):
    return any(has_role(user, role) for role in HIGHER_LEVEL_ROLES)


def locations_in_scope(user, permission='view_location'):
    """Return a user's assigned location and its valid administrative descendants."""
    if _has_model_permission(user, permission):
        return Location.objects.all()

    role = getattr(user, 'role', None)
    if role not in ROLE_LOCATION_LEVELS or not has_role(user, role):
        return Location.objects.none()

    location_id = user.location_id
    if role == 'district_leader':
        scope = (
            Q(pk=location_id, level='district')
            | Q(level='sector', parent_id=location_id)
            | Q(level='cell', parent__level='sector', parent__parent_id=location_id)
            | Q(
                level='village',
                parent__level='cell',
                parent__parent__level='sector',
                parent__parent__parent_id=location_id,
            )
        )
    elif role == 'sector_leader':
        scope = (
            Q(pk=location_id, level='sector')
            | Q(level='cell', parent_id=location_id)
            | Q(level='village', parent__level='cell', parent__parent_id=location_id)
        )
    elif role == 'cell_leader':
        scope = Q(pk=location_id, level='cell') | Q(level='village', parent_id=location_id)
    else:
        scope = Q(pk=location_id, level='village')

    return Location.objects.filter(scope).distinct()


def villages_in_scope(user, permission='view_patrol'):
    return locations_in_scope(user, permission=permission).filter(level='village')


def location_is_in_scope(user, location, permission='view_location'):
    if not is_authenticated_active(user) or location is None:
        return False
    return locations_in_scope(user, permission=permission).filter(pk=location.pk).exists()


def patrols_in_scope(user):
    if _has_model_permission(user, 'view_patrol'):
        return Patrol.objects.all()
    if is_village_leader(user):
        return Patrol.objects.filter(village_id=user.location_id)
    if is_shift_leader(user):
        return Patrol.objects.filter(shift_leader=user)
    if has_role(user, 'member'):
        return Patrol.objects.filter(members=user)
    if is_higher_level_leader(user):
        return Patrol.objects.filter(village__in=villages_in_scope(user))
    return Patrol.objects.none()


def attendances_in_scope(user):
    if _has_model_permission(user, 'view_attendance'):
        return Attendance.objects.all()
    if is_shift_leader(user):
        return Attendance.objects.filter(patrol__shift_leader=user)
    if is_village_leader(user):
        return Attendance.objects.filter(patrol__village_id=user.location_id)
    if has_role(user, 'member'):
        return Attendance.objects.filter(member=user)
    if is_higher_level_leader(user):
        return Attendance.objects.filter(patrol__village__in=villages_in_scope(user))
    return Attendance.objects.none()


def reports_in_scope(user):
    if _has_model_permission(user, 'view_patrolreport'):
        return PatrolReport.objects.all()
    if is_shift_leader(user):
        return PatrolReport.objects.filter(submitted_by=user, patrol__shift_leader=user)
    if is_village_leader(user):
        return PatrolReport.objects.filter(patrol__village_id=user.location_id)
    if is_higher_level_leader(user):
        return PatrolReport.objects.filter(patrol__village__in=villages_in_scope(user))
    return PatrolReport.objects.none()


def audit_logs_in_scope(user):
    if _has_model_permission(user, 'view_auditlog'):
        return AuditLog.objects.all()
    if not any(has_role(user, role) for role in AUDIT_LOG_ROLES):
        return AuditLog.objects.none()

    patrols = patrols_in_scope(user)
    attendance_ids = Attendance.objects.filter(patrol__in=patrols).values('pk')
    report_ids = PatrolReport.objects.filter(patrol__in=patrols).values('pk')
    return AuditLog.objects.filter(
        Q(model_name='Patrol', object_id__in=patrols.values('pk'))
        | Q(model_name='Attendance', object_id__in=attendance_ids)
        | Q(model_name='PatrolReport', object_id__in=report_ids)
    ).distinct()


def can_view_patrol(user, patrol=None):
    if patrol is None:
        return bool(
            _has_model_permission(user, 'view_patrol')
            or is_village_leader(user)
            or is_shift_leader(user)
            or has_role(user, 'member')
            or is_higher_level_leader(user)
        )
    if not is_authenticated_active(user):
        return False
    return patrols_in_scope(user).filter(pk=patrol.pk).exists()


def can_create_patrol(user, village=None, site=None):
    if _has_model_permission(user, 'add_patrol'):
        if village is not None and village.level != 'village':
            return False
        return site is None or village is None or site.village_id == village.pk

    if not is_village_leader(user):
        return False
    if village is not None and village.pk != user.location_id:
        return False
    if site is not None and site.village_id != user.location_id:
        return False
    return village is None or village.level == 'village'


def can_manage_patrol(user, patrol, operation='change'):
    if not is_authenticated_active(user) or patrol is None:
        return False

    permission = {
        'change': 'change_patrol',
        'delete': 'delete_patrol',
    }.get(operation)
    if permission is None:
        return False
    if _has_model_permission(user, permission):
        return True

    if not is_village_leader(user) or patrol.village_id != user.location_id:
        return False
    if operation == 'delete':
        return patrol.status == 'scheduled'
    return patrol.status in ACTIVE_PATROL_STATES


def can_assign_shift_leader(user, patrol, shift_leader=None):
    if not is_authenticated_active(user) or patrol is None or patrol.status != 'scheduled':
        return False

    authorized = _has_model_permission(user, 'change_patrol')
    if not authorized:
        authorized = is_village_leader(user) and patrol.village_id == user.location_id
    if not authorized:
        return False

    if shift_leader is None:
        return True
    return bool(
        is_shift_leader(shift_leader)
        and shift_leader.location_id == patrol.village_id
    )


def can_view_attendance(user, target=None):
    if target is None:
        return bool(
            _has_model_permission(user, 'view_attendance')
            or is_shift_leader(user)
            or is_village_leader(user)
            or is_higher_level_leader(user)
            or has_role(user, 'member')
        )
    if not is_authenticated_active(user):
        return False

    if isinstance(target, Attendance):
        if _has_model_permission(user, 'view_attendance'):
            return True
        if has_role(user, 'member'):
            return target.member_id == user.pk and target.patrol.members.filter(pk=user.pk).exists()
        return can_view_attendance(user, target.patrol)

    if isinstance(target, Patrol):
        if _has_model_permission(user, 'view_attendance'):
            return True
        if has_role(user, 'member'):
            return False
        return can_view_patrol(user, target)
    return False


def can_mark_attendance(user, patrol, member=None, status=None):
    if not is_authenticated_active(user) or patrol is None:
        return False
    if patrol.status not in ACTIVE_PATROL_STATES:
        return False
    if status is not None and status not in dict(Attendance.STATUS_CHOICES):
        return False

    if _has_model_permission(user, 'add_attendance') and _has_model_permission(user, 'change_attendance'):
        authorized = True
    else:
        authorized = is_shift_leader(user) and patrol.shift_leader_id == user.pk
    if not authorized:
        return False

    if member is not None:
        return bool(
            has_role(member, 'member')
            and member.location_id == patrol.village_id
            and patrol.members.filter(pk=member.pk).exists()
        )
    return True


def can_view_report(user, report=None):
    if report is None:
        return bool(
            _has_model_permission(user, 'view_patrolreport')
            or is_shift_leader(user)
            or is_village_leader(user)
            or is_higher_level_leader(user)
        )
    if not is_authenticated_active(user):
        return False
    return reports_in_scope(user).filter(pk=report.pk).exists()


def can_submit_report(user, target):
    if not is_authenticated_active(user) or target is None:
        return False

    report = target if isinstance(target, PatrolReport) else None
    patrol = report.patrol if report is not None else target
    if not isinstance(patrol, Patrol) or patrol.status not in SUBMITTABLE_PATROL_STATES:
        return False

    if report is not None:
        if report.status not in SUBMITTABLE_REPORT_STATES:
            return False
        if report.submitted_by_id not in (None, user.pk):
            return False
    else:
        existing = PatrolReport.objects.filter(patrol=patrol).first()
        if existing and (
            existing.status not in SUBMITTABLE_REPORT_STATES
            or existing.submitted_by_id not in (None, user.pk)
        ):
            return False

    if (
        _has_model_permission(user, 'add_patrolreport')
        and _has_model_permission(user, 'change_patrolreport')
    ):
        return True
    return is_shift_leader(user) and patrol.shift_leader_id == user.pk


def _report_is_reviewable(report):
    return report.status in REVIEWABLE_REPORT_STATES.get(report.current_level, ())


def can_approve_report(user, report):
    if (
        not is_authenticated_active(user)
        or report is None
        or not _report_is_reviewable(report)
    ):
        return False
    if not can_view_report(user, report):
        return False

    if _has_model_permission(user, 'change_patrolreport'):
        return True
    role_for_level = {
        'village': 'village_leader',
        'cell': 'cell_leader',
        'sector': 'sector_leader',
    }.get(report.current_level)
    return bool(role_for_level and has_role(user, role_for_level))


def can_return_report(user, report, comments):
    if not isinstance(comments, str) or not comments.strip():
        return False
    return can_approve_report(user, report)


def can_view_audit_logs(user, audit_log=None):
    if _has_model_permission(user, 'view_auditlog'):
        return True
    if not any(has_role(user, role) for role in AUDIT_LOG_ROLES):
        return False
    if audit_log is None:
        return True
    return audit_logs_in_scope(user).filter(pk=audit_log.pk).exists()


def can_manage_locations(user, operation='view', location=None):
    if operation == 'view':
        if location is None:
            return bool(
                _has_model_permission(user, 'view_location')
                or any(has_role(user, role) for role in ROLE_LOCATION_LEVELS)
            )
        return location_is_in_scope(user, location)

    permission = {
        'create': 'add_location',
        'add': 'add_location',
        'change': 'change_location',
        'delete': 'delete_location',
    }.get(operation)
    return bool(permission and _has_model_permission(user, permission))
