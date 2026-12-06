from django.contrib.auth.models import AnonymousUser, Permission
from django.test import TestCase

from core.authorization import (
    audit_logs_in_scope,
    attendances_in_scope,
    can_approve_report,
    can_assign_shift_leader,
    can_create_patrol,
    can_manage_locations,
    can_manage_patrol,
    can_mark_attendance,
    can_return_report,
    can_submit_report,
    can_view_audit_logs,
    can_view_attendance,
    can_view_patrol,
    can_view_report,
    has_role,
    is_authenticated_active,
    is_higher_level_leader,
    is_shift_leader,
    is_village_leader,
    locations_in_scope,
    patrols_in_scope,
    reports_in_scope,
    villages_in_scope,
)
from core.models import Attendance, AuditLog, PatrolReport
from core.tests.factories import (
    AuthorizationFixtureMixin,
    create_patrol,
    create_user,
)


class CentralAuthorizationTests(AuthorizationFixtureMixin, TestCase):
    def test_anonymous_and_inactive_users_are_denied(self):
        self.assertFalse(is_authenticated_active(AnonymousUser()))
        self.assertFalse(can_view_patrol(AnonymousUser(), self.patrol_a))
        self.assertFalse(can_create_patrol(AnonymousUser(), self.branch_a['village']))
        self.assertFalse(can_view_report(AnonymousUser()))

        inactive_user = self.users['village_a']
        inactive_user.is_active = False
        inactive_user.save(update_fields=['is_active'])

        self.assertFalse(is_village_leader(inactive_user))
        self.assertFalse(can_view_patrol(inactive_user, self.patrol_a))
        self.assertFalse(can_create_patrol(inactive_user, self.branch_a['village']))

    def test_every_role_requires_a_matching_assigned_location(self):
        self.assertTrue(has_role(self.users['member_a'], 'member'))
        self.assertTrue(is_shift_leader(self.users['shift_a']))
        self.assertTrue(is_village_leader(self.users['village_a']))
        self.assertTrue(has_role(self.users['cell_a'], 'cell_leader'))
        self.assertTrue(has_role(self.users['sector_a'], 'sector_leader'))
        self.assertTrue(has_role(self.users['district_a'], 'district_leader'))
        self.assertTrue(is_higher_level_leader(self.users['cell_a']))
        self.assertTrue(is_higher_level_leader(self.users['sector_a']))
        self.assertTrue(is_higher_level_leader(self.users['district_a']))

        invalid_locations = {
            'member': self.branch_a['cell'],
            'shift_leader': self.branch_a['cell'],
            'village_leader': self.branch_a['cell'],
            'cell_leader': self.branch_a['village'],
            'sector_leader': self.branch_a['cell'],
            'district_leader': self.branch_a['sector'],
        }
        for role, invalid_location in invalid_locations.items():
            no_location = create_user('missing_%s_location' % role, role=role)
            wrong_level = create_user(
                'wrong_%s_location' % role,
                role=role,
                location=invalid_location,
            )
            self.assertFalse(has_role(no_location, role))
            self.assertFalse(has_role(wrong_level, role))
            if role in ('cell_leader', 'sector_leader', 'district_leader'):
                self.assertFalse(is_higher_level_leader(wrong_level))

    def test_location_scopes_follow_the_administrative_tree(self):
        self.assertSetEqual(
            set(villages_in_scope(self.users['cell_a']).values_list('pk', flat=True)),
            {self.branch_a['village'].pk, self.village_a_sibling.pk},
        )
        self.assertSetEqual(
            set(villages_in_scope(self.users['sector_a']).values_list('pk', flat=True)),
            {
                self.branch_a['village'].pk,
                self.village_a_sibling.pk,
                self.village_a2.pk,
            },
        )
        self.assertSetEqual(
            set(villages_in_scope(self.users['district_a']).values_list('pk', flat=True)),
            {
                self.branch_a['village'].pk,
                self.village_a_sibling.pk,
                self.village_a2.pk,
                self.village_a3.pk,
            },
        )
        self.assertSetEqual(
            set(villages_in_scope(self.users['district_b']).values_list('pk', flat=True)),
            {self.branch_b['village'].pk},
        )
        self.assertIn(self.branch_a['sector'], locations_in_scope(self.users['sector_a']))
        self.assertNotIn(self.branch_b['district'], locations_in_scope(self.users['district_a']))

    def test_patrol_read_scope_for_village_higher_leaders_and_owners(self):
        self.assertTrue(can_view_patrol(self.users['village_a'], self.patrol_a))
        self.assertFalse(can_view_patrol(self.users['village_a'], self.patrol_a2))

        self.assertTrue(can_view_patrol(self.users['cell_a'], self.patrol_a_sibling))
        self.assertFalse(can_view_patrol(self.users['cell_a'], self.patrol_a2))
        self.assertFalse(can_view_patrol(self.users['cell_a'], self.patrol_a3))
        self.assertFalse(can_view_patrol(self.users['cell_a2'], self.patrol_a))

        self.assertTrue(can_view_patrol(self.users['sector_a'], self.patrol_a2))
        self.assertFalse(can_view_patrol(self.users['sector_a'], self.patrol_a3))
        self.assertFalse(can_view_patrol(self.users['sector_a'], self.patrol_b))
        self.assertTrue(can_view_patrol(self.users['district_a'], self.patrol_a3))
        self.assertFalse(can_view_patrol(self.users['district_a'], self.patrol_b))

        self.assertTrue(can_view_patrol(self.users['shift_a'], self.patrol_a))
        self.assertFalse(can_view_patrol(self.users['shift_a'], self.patrol_a2))
        self.assertTrue(can_view_patrol(self.users['member_a'], self.patrol_a))
        self.assertFalse(can_view_patrol(self.users['member_a'], self.patrol_a2))
        self.assertIn(self.patrol_a, patrols_in_scope(self.users['member_a']))

    def test_patrol_creation_management_and_shift_assignment(self):
        self.assertTrue(
            can_create_patrol(
                self.users['village_a'],
                self.branch_a['village'],
                self.patrol_a.site,
            )
        )
        self.assertFalse(
            can_create_patrol(
                self.users['village_a'],
                self.branch_b['village'],
                self.patrol_b.site,
            )
        )
        self.assertFalse(can_create_patrol(self.users['member_a'], self.branch_a['village']))
        self.assertTrue(can_manage_patrol(self.users['village_a'], self.patrol_a))
        self.assertFalse(can_manage_patrol(self.users['village_a'], self.patrol_a2))
        self.assertTrue(
            can_assign_shift_leader(
                self.users['village_a'],
                self.patrol_a,
                self.users['shift_a'],
            )
        )
        self.assertFalse(
            can_assign_shift_leader(
                self.users['village_a'],
                self.patrol_a,
                self.users['shift_a2'],
            )
        )
        self.assertFalse(
            can_assign_shift_leader(
                self.users['village_a'],
                self.patrol_a2,
                self.users['shift_a2'],
            )
        )

        self.patrol_a.status = 'completed'
        self.assertFalse(can_manage_patrol(self.users['village_a'], self.patrol_a))
        self.assertFalse(
            can_assign_shift_leader(
                self.users['village_a'],
                self.patrol_a,
                self.users['shift_a'],
            )
        )

    def test_attendance_read_and_mark_policies(self):
        attendance = Attendance.objects.create(
            patrol=self.patrol_a,
            member=self.users['member_a'],
            marked_by=self.users['shift_a'],
            status='present',
        )
        other_attendance = Attendance.objects.create(
            patrol=self.patrol_a2,
            member=self.users['member_a2'],
            marked_by=self.users['shift_a2'],
            status='present',
        )

        self.assertTrue(can_view_attendance(self.users['shift_a'], attendance))
        self.assertFalse(can_view_attendance(self.users['shift_a'], other_attendance))
        self.assertTrue(can_view_attendance(self.users['member_a'], attendance))
        self.assertFalse(can_view_attendance(self.users['member_a'], other_attendance))
        self.assertFalse(can_view_attendance(self.users['member_a'], self.patrol_a))
        self.assertIn(attendance, attendances_in_scope(self.users['village_a']))
        self.assertNotIn(other_attendance, attendances_in_scope(self.users['village_a']))

        self.assertTrue(
            can_mark_attendance(
                self.users['shift_a'],
                self.patrol_a,
                self.users['member_a'],
                'late',
            )
        )
        self.assertFalse(
            can_mark_attendance(
                self.users['shift_a'],
                self.patrol_a,
                self.users['member_a2'],
                'present',
            )
        )
        self.assertFalse(
            can_mark_attendance(
                self.users['shift_a'],
                self.patrol_a,
                self.users['member_a'],
                'invalid',
            )
        )
        self.assertFalse(
            can_mark_attendance(
                self.users['shift_a2'],
                self.patrol_a,
                self.users['member_a'],
                'present',
            )
        )

    def test_report_read_submit_and_review_policies(self):
        village_report = PatrolReport.objects.create(
            patrol=self.patrol_a,
            submitted_by=self.users['shift_a'],
            observations='Village-stage report.',
            status='submitted',
            current_level='village',
        )
        cell_report = PatrolReport.objects.create(
            patrol=self.patrol_a2,
            submitted_by=self.users['shift_a2'],
            observations='Cell-stage report.',
            status='approved_cell',
            current_level='cell',
        )
        sector_report = PatrolReport.objects.create(
            patrol=self.patrol_a3,
            submitted_by=self.users['shift_a3'],
            observations='Sector-stage report.',
            status='approved_sector',
            current_level='sector',
        )
        district_report = PatrolReport.objects.create(
            patrol=self.patrol_b,
            submitted_by=self.users['shift_b'],
            observations='District-stage report.',
            status='approved_district',
            current_level='district',
        )

        self.assertTrue(can_view_report(self.users['shift_a'], village_report))
        self.assertTrue(can_view_report(self.users['village_a'], village_report))
        self.assertFalse(can_view_report(self.users['village_a'], cell_report))
        self.assertFalse(can_view_report(self.users['member_a'], village_report))
        self.assertTrue(can_view_report(self.users['sector_a2'], sector_report))
        self.assertFalse(can_view_report(self.users['sector_a'], sector_report))
        self.assertTrue(can_view_report(self.users['sector_a'], cell_report))
        self.assertFalse(can_view_report(self.users['sector_a'], district_report))
        self.assertIn(cell_report, reports_in_scope(self.users['sector_a']))
        self.assertNotIn(district_report, reports_in_scope(self.users['sector_a']))

        self.assertTrue(can_approve_report(self.users['village_a'], village_report))
        self.assertFalse(can_approve_report(self.users['cell_a'], village_report))
        self.assertTrue(can_approve_report(self.users['cell_a2'], cell_report))
        self.assertFalse(can_approve_report(self.users['cell_a'], cell_report))
        self.assertTrue(can_approve_report(self.users['sector_a2'], sector_report))
        self.assertFalse(can_approve_report(self.users['sector_a'], sector_report))
        self.assertFalse(can_approve_report(self.users['district_b'], district_report))
        self.assertTrue(can_return_report(self.users['village_a'], village_report, 'Needs detail.'))
        self.assertFalse(can_return_report(self.users['village_a'], village_report, '  '))

        draft_patrol = create_patrol(
            self.branch_a['village'],
            shift_leader=self.users['shift_a'],
            created_by=self.users['village_a'],
            members=[self.users['member_a']],
            status='in_progress',
        )
        draft_report = PatrolReport.objects.create(
            patrol=draft_patrol,
            submitted_by=self.users['shift_a'],
            observations='Draft observations.',
            status='draft',
        )
        self.assertTrue(can_submit_report(self.users['shift_a'], draft_report))
        self.assertFalse(can_submit_report(self.users['shift_a2'], self.patrol_a))
        self.assertFalse(can_submit_report(self.users['member_a'], self.patrol_a))

    def test_audit_log_scope_is_limited_to_the_leaders_jurisdiction(self):
        own_log = AuditLog.objects.create(
            user=self.users['village_a'],
            action='create_patrol',
            model_name='Patrol',
            object_id=self.patrol_a.pk,
        )
        other_log = AuditLog.objects.create(
            user=self.users['village_a2'],
            action='create_patrol',
            model_name='Patrol',
            object_id=self.patrol_a2.pk,
        )

        self.assertTrue(can_view_audit_logs(self.users['village_a']))
        self.assertTrue(can_view_audit_logs(self.users['village_a'], own_log))
        self.assertFalse(can_view_audit_logs(self.users['village_a'], other_log))
        self.assertFalse(can_view_audit_logs(self.users['member_a']))
        self.assertIn(own_log, audit_logs_in_scope(self.users['village_a']))
        self.assertNotIn(other_log, audit_logs_in_scope(self.users['village_a']))

    def test_location_management_is_scoped_and_staff_access_is_explicit(self):
        self.assertTrue(
            can_manage_locations(
                self.users['cell_a'],
                'view',
                self.branch_a['village'],
            )
        )
        self.assertFalse(
            can_manage_locations(
                self.users['cell_a'],
                'view',
                self.branch_b['village'],
            )
        )
        self.assertFalse(can_manage_locations(self.users['cell_a'], 'change'))

        staff_user = create_user(
            'staff_without_permission',
            location=self.branch_a['village'],
            is_staff=True,
        )
        self.assertFalse(can_manage_locations(staff_user, 'change'))
        change_locations = Permission.objects.get(
            content_type__app_label='core',
            codename='change_location',
        )
        staff_user.user_permissions.add(change_locations)
        staff_user = type(staff_user).objects.get(pk=staff_user.pk)
        self.assertTrue(can_manage_locations(staff_user, 'change'))

        superuser = create_user(
            'platform_superuser',
            location=None,
            is_staff=True,
            is_superuser=True,
        )
        self.assertTrue(can_manage_locations(superuser, 'delete', self.branch_b['district']))

    def test_report_submission_requires_a_permitted_patrol_state(self):
        patrol = create_patrol(
            self.branch_a['village'],
            shift_leader=self.users['shift_a'],
            created_by=self.users['village_a'],
            members=[self.users['member_a']],
            status='scheduled',
        )
        self.assertFalse(can_submit_report(self.users['shift_a'], patrol))
