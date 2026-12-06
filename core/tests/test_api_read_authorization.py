from django.contrib.auth.models import Permission
from django.test import TestCase
from rest_framework.test import APIClient

from core.models import Attendance, PatrolReport
from core.tests.factories import (
    AuthorizationFixtureMixin,
    create_user,
)


class ApiReadAuthorizationTests(AuthorizationFixtureMixin, TestCase):
    list_paths = {
        'locations': '/api/locations/',
        'patrols': '/api/patrols/',
        'attendance': '/api/attendance/',
        'reports': '/api/reports/',
    }

    def setUp(self):
        super().setUp()
        self.client = APIClient()

        self.attendances = {
            'a': self._create_attendance(
                self.patrol_a,
                self.users['member_a'],
                self.users['shift_a'],
            ),
            'a_sibling': self._create_attendance(
                self.patrol_a_sibling,
                self.users['member_a_sibling'],
                self.users['shift_a_sibling'],
            ),
            'a2': self._create_attendance(
                self.patrol_a2,
                self.users['member_a2'],
                self.users['shift_a2'],
            ),
            'a3': self._create_attendance(
                self.patrol_a3,
                self.users['member_a3'],
                self.users['shift_a3'],
            ),
            'b': self._create_attendance(
                self.patrol_b,
                self.users['member_b'],
                self.users['shift_b'],
            ),
        }
        self.reports = {
            'a': self._create_report(self.patrol_a, self.users['shift_a']),
            'a_sibling': self._create_report(
                self.patrol_a_sibling,
                self.users['shift_a_sibling'],
            ),
            'a2': self._create_report(self.patrol_a2, self.users['shift_a2']),
            'a3': self._create_report(self.patrol_a3, self.users['shift_a3']),
            'b': self._create_report(self.patrol_b, self.users['shift_b']),
        }

    def _create_attendance(self, patrol, member, shift_leader):
        return Attendance.objects.create(
            patrol=patrol,
            member=member,
            marked_by=shift_leader,
            status='present',
        )

    def _create_report(self, patrol, shift_leader):
        return PatrolReport.objects.create(
            patrol=patrol,
            submitted_by=shift_leader,
            observations='Patrol completed.',
            status='submitted',
        )

    def _get(self, user, path):
        self.client.force_authenticate(user=user)
        return self.client.get(path)

    def _response_ids(self, response):
        self.assertEqual(response.status_code, 200, response.data)
        self.assertIn('results', response.data)
        return {item['id'] for item in response.data['results']}

    def _assert_list_ids(self, user, path, expected):
        response = self._get(user, path)
        self.assertSetEqual(
            self._response_ids(response),
            set(expected),
            msg='Unexpected IDs for %s: %r' % (path, response.data),
        )

    def test_anonymous_and_inactive_users_cannot_read_protected_endpoints(self):
        detail_paths = [
            '/api/locations/%s/' % self.branch_a['village'].pk,
            '/api/patrols/%s/' % self.patrol_a.pk,
            '/api/attendance/%s/' % self.attendances['a'].pk,
            '/api/reports/%s/' % self.reports['a'].pk,
        ]
        paths = list(self.list_paths.values()) + detail_paths

        for path in paths:
            response = self._get(None, path)
            self.assertEqual(response.status_code, 403, path)

        inactive_user = self.users['village_a']
        inactive_user.is_active = False
        inactive_user.save(update_fields=['is_active'])
        for path in paths:
            response = self._get(inactive_user, path)
            self.assertEqual(response.status_code, 403, path)

    def test_location_lists_follow_each_users_administrative_scope(self):
        self._assert_list_ids(
            self.users['village_a'],
            self.list_paths['locations'],
            [self.branch_a['village'].pk],
        )
        self._assert_list_ids(
            self.users['cell_a'],
            self.list_paths['locations'],
            [
                self.branch_a['cell'].pk,
                self.branch_a['village'].pk,
                self.village_a_sibling.pk,
            ],
        )
        self._assert_list_ids(
            self.users['sector_a'],
            self.list_paths['locations'],
            [
                self.branch_a['sector'].pk,
                self.branch_a['cell'].pk,
                self.branch_a['village'].pk,
                self.village_a_sibling.pk,
                self.cell_a2.pk,
                self.village_a2.pk,
            ],
        )
        self._assert_list_ids(
            self.users['district_a'],
            self.list_paths['locations'],
            [
                self.branch_a['district'].pk,
                self.branch_a['sector'].pk,
                self.branch_a['cell'].pk,
                self.branch_a['village'].pk,
                self.village_a_sibling.pk,
                self.cell_a2.pk,
                self.village_a2.pk,
                self.sector_a2.pk,
                self.cell_a3.pk,
                self.village_a3.pk,
            ],
        )

    def test_patrol_lists_are_scoped_for_each_leadership_level_and_member(self):
        self._assert_list_ids(
            self.users['village_a'],
            self.list_paths['patrols'],
            [self.patrol_a.pk],
        )
        self._assert_list_ids(
            self.users['cell_a'],
            self.list_paths['patrols'],
            [self.patrol_a.pk, self.patrol_a_sibling.pk],
        )
        self._assert_list_ids(
            self.users['sector_a'],
            self.list_paths['patrols'],
            [self.patrol_a.pk, self.patrol_a_sibling.pk, self.patrol_a2.pk],
        )
        self._assert_list_ids(
            self.users['district_a'],
            self.list_paths['patrols'],
            [
                self.patrol_a.pk,
                self.patrol_a_sibling.pk,
                self.patrol_a2.pk,
                self.patrol_a3.pk,
            ],
        )
        self._assert_list_ids(
            self.users['shift_a'],
            self.list_paths['patrols'],
            [self.patrol_a.pk],
        )
        self._assert_list_ids(
            self.users['member_a'],
            self.list_paths['patrols'],
            [self.patrol_a.pk],
        )

    def test_attendance_lists_follow_patrol_jurisdiction_and_member_ownership(self):
        self._assert_list_ids(
            self.users['village_a'],
            self.list_paths['attendance'],
            [self.attendances['a'].pk],
        )
        self._assert_list_ids(
            self.users['cell_a'],
            self.list_paths['attendance'],
            [self.attendances['a'].pk, self.attendances['a_sibling'].pk],
        )
        self._assert_list_ids(
            self.users['sector_a'],
            self.list_paths['attendance'],
            [
                self.attendances['a'].pk,
                self.attendances['a_sibling'].pk,
                self.attendances['a2'].pk,
            ],
        )
        self._assert_list_ids(
            self.users['district_a'],
            self.list_paths['attendance'],
            [
                self.attendances['a'].pk,
                self.attendances['a_sibling'].pk,
                self.attendances['a2'].pk,
                self.attendances['a3'].pk,
            ],
        )
        self._assert_list_ids(
            self.users['shift_a'],
            self.list_paths['attendance'],
            [self.attendances['a'].pk],
        )
        self._assert_list_ids(
            self.users['member_a'],
            self.list_paths['attendance'],
            [self.attendances['a'].pk],
        )

    def test_report_lists_follow_jurisdiction_and_assigned_shift_leader(self):
        self._assert_list_ids(
            self.users['village_a'],
            self.list_paths['reports'],
            [self.reports['a'].pk],
        )
        self._assert_list_ids(
            self.users['cell_a'],
            self.list_paths['reports'],
            [self.reports['a'].pk, self.reports['a_sibling'].pk],
        )
        self._assert_list_ids(
            self.users['sector_a'],
            self.list_paths['reports'],
            [
                self.reports['a'].pk,
                self.reports['a_sibling'].pk,
                self.reports['a2'].pk,
            ],
        )
        self._assert_list_ids(
            self.users['district_a'],
            self.list_paths['reports'],
            [
                self.reports['a'].pk,
                self.reports['a_sibling'].pk,
                self.reports['a2'].pk,
                self.reports['a3'].pk,
            ],
        )
        self._assert_list_ids(
            self.users['shift_a'],
            self.list_paths['reports'],
            [self.reports['a'].pk],
        )
        response = self._get(self.users['member_a'], self.list_paths['reports'])
        self.assertEqual(response.status_code, 403)

    def test_retrieve_rejects_cross_jurisdiction_objects(self):
        cases = [
            (self.users['village_a'], '/api/patrols/%s/', self.patrol_a2),
            (self.users['cell_a'], '/api/patrols/%s/', self.patrol_a2),
            (self.users['sector_a'], '/api/patrols/%s/', self.patrol_a3),
            (self.users['district_a'], '/api/patrols/%s/', self.patrol_b),
            (self.users['member_a'], '/api/patrols/%s/', self.patrol_a_sibling),
            (
                self.users['district_a'],
                '/api/locations/%s/',
                self.branch_b['district'],
            ),
            (
                self.users['member_a'],
                '/api/attendance/%s/',
                self.attendances['a2'],
            ),
            (
                self.users['shift_a'],
                '/api/reports/%s/',
                self.reports['a2'],
            ),
            (
                self.users['village_a'],
                '/api/reports/%s/',
                self.reports['a_sibling'],
            ),
        ]
        for user, path_template, obj in cases:
            response = self._get(user, path_template % obj.pk)
            self.assertEqual(response.status_code, 404, path_template % obj.pk)

        self.assertEqual(
            self._get(
                self.users['member_a'],
                '/api/attendance/%s/' % self.attendances['a'].pk,
            ).status_code,
            200,
        )

    def test_retrieve_allows_objects_within_jurisdiction_and_assignment(self):
        cases = [
            (
                self.users['village_a'],
                '/api/locations/%s/',
                self.branch_a['village'],
            ),
            (self.users['cell_a'], '/api/patrols/%s/', self.patrol_a_sibling),
            (self.users['sector_a'], '/api/patrols/%s/', self.patrol_a2),
            (self.users['district_a'], '/api/patrols/%s/', self.patrol_a3),
            (self.users['shift_a'], '/api/attendance/%s/', self.attendances['a']),
            (self.users['member_a'], '/api/attendance/%s/', self.attendances['a']),
            (self.users['shift_a'], '/api/reports/%s/', self.reports['a']),
            (self.users['village_a'], '/api/reports/%s/', self.reports['a']),
        ]
        for user, path_template, obj in cases:
            response = self._get(user, path_template % obj.pk)
            self.assertEqual(response.status_code, 200, path_template % obj.pk)

    def test_role_with_missing_or_mismatched_location_cannot_read_records(self):
        users = (
            create_user('api_leader_without_location', role='village_leader'),
            create_user(
                'api_leader_with_wrong_location',
                role='village_leader',
                location=self.branch_a['cell'],
            ),
        )
        for user in users:
            for path in self.list_paths.values():
                self.assertEqual(self._get(user, path).status_code, 403, path)

    def test_staff_use_explicit_model_permissions_for_global_read_scope(self):
        staff_member = create_user(
            'staff_member_without_read_permissions',
            location=self.branch_a['village'],
            is_staff=True,
        )
        self.patrol_a.members.add(staff_member)
        self._assert_list_ids(
            staff_member,
            self.list_paths['patrols'],
            [self.patrol_a.pk],
        )
        response = self._get(staff_member, self.list_paths['reports'])
        self.assertEqual(response.status_code, 403)

        permission_codenames = (
            'view_location',
            'view_patrol',
            'view_attendance',
            'view_patrolreport',
        )
        for codename in permission_codenames:
            staff_member.user_permissions.add(
                Permission.objects.get(
                    content_type__app_label='core',
                    codename=codename,
                )
            )
        staff_member = type(staff_member).objects.get(pk=staff_member.pk)
        for codename in permission_codenames:
            self.assertTrue(staff_member.has_perm('core.%s' % codename), codename)

        self._assert_list_ids(
            staff_member,
            self.list_paths['locations'],
            [
                self.branch_a['district'].pk,
                self.branch_a['sector'].pk,
                self.branch_a['cell'].pk,
                self.branch_a['village'].pk,
                self.village_a_sibling.pk,
                self.cell_a2.pk,
                self.village_a2.pk,
                self.sector_a2.pk,
                self.cell_a3.pk,
                self.village_a3.pk,
                self.branch_b['district'].pk,
                self.branch_b['sector'].pk,
                self.branch_b['cell'].pk,
                self.branch_b['village'].pk,
            ],
        )
        self._assert_list_ids(
            staff_member,
            self.list_paths['patrols'],
            [patrol.pk for patrol in self._all_patrols()],
        )
        self._assert_list_ids(
            staff_member,
            self.list_paths['attendance'],
            [attendance.pk for attendance in self.attendances.values()],
        )
        self._assert_list_ids(
            staff_member,
            self.list_paths['reports'],
            [report.pk for report in self.reports.values()],
        )

    def _all_patrols(self):
        return (
            self.patrol_a,
            self.patrol_a_sibling,
            self.patrol_a2,
            self.patrol_a3,
            self.patrol_b,
        )

    def test_superuser_can_read_all_api_resources(self):
        superuser = create_user(
            'api_read_superuser',
            location=None,
            is_staff=True,
            is_superuser=True,
        )
        self._assert_list_ids(
            superuser,
            self.list_paths['patrols'],
            [patrol.pk for patrol in self._all_patrols()],
        )
        self._assert_list_ids(
            superuser,
            self.list_paths['attendance'],
            [attendance.pk for attendance in self.attendances.values()],
        )
        self._assert_list_ids(
            superuser,
            self.list_paths['reports'],
            [report.pk for report in self.reports.values()],
        )
        locations = [
            self.branch_a['district'],
            self.branch_a['sector'],
            self.branch_a['cell'],
            self.branch_a['village'],
            self.village_a_sibling,
            self.cell_a2,
            self.village_a2,
            self.sector_a2,
            self.cell_a3,
            self.village_a3,
            self.branch_b['district'],
            self.branch_b['sector'],
            self.branch_b['cell'],
            self.branch_b['village'],
        ]
        self._assert_list_ids(
            superuser,
            self.list_paths['locations'],
            [location.pk for location in locations],
        )

    def test_member_cannot_read_other_members_details_or_alternate_resources(self):
        other_member = create_user(
            'another_member_in_same_village',
            location=self.branch_a['village'],
        )
        self.patrol_a.members.add(other_member)
        response = self._get(
            self.users['member_a'],
            '/api/patrols/%s/' % self.patrol_a.pk,
        )
        self.assertEqual(response.status_code, 200)
        self.assertSetEqual(
            set(response.data['members']),
            {self.users['member_a'].pk},
        )
        self.assertEqual(
            [member['id'] for member in response.data['members_list']],
            [self.users['member_a'].pk],
        )
        self.assertNotIn(
            other_member.phone_number,
            str(response.data),
        )

        self._assert_list_ids(
            self.users['member_a'],
            self.list_paths['attendance'],
            [self.attendances['a'].pk],
        )
        for path in ('/api/users/', '/api/audit-logs/'):
            self.assertEqual(self._get(self.users['member_a'], path).status_code, 404)
        self.assertEqual(
            self._get(self.users['member_a'], self.list_paths['reports']).status_code,
            403,
        )

