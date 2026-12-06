from django.test import TestCase
from rest_framework.test import APIClient

from core.models import Attendance, PatrolReport
from core.tests.factories import AuthorizationFixtureMixin


class ExistingApiContractTests(AuthorizationFixtureMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.client = APIClient()
        self.client.force_authenticate(user=self.users['village_a'])
        self.attendance = Attendance.objects.create(
            patrol=self.patrol_a,
            member=self.users['member_a'],
            marked_by=self.users['shift_a'],
            status='present',
        )
        self.report = PatrolReport.objects.create(
            patrol=self.patrol_a,
            submitted_by=self.users['shift_a'],
            observations='Patrol completed without incident.',
            status='submitted',
        )

    def _results(self, response):
        self.assertEqual(response.status_code, 200)
        self.assertIn('count', response.data)
        self.assertIn('next', response.data)
        self.assertIn('previous', response.data)
        self.assertIn('results', response.data)
        return response.data['results']

    def test_location_list_response_fields(self):
        results = self._results(self.client.get('/api/locations/'))
        self.assertTrue(results)
        self.assertEqual(
            set(results[0]),
            {'id', 'name', 'level', 'parent', 'code', 'full_path', 'created_at'},
        )

    def test_patrol_list_response_fields(self):
        results = self._results(self.client.get('/api/patrols/'))
        patrol_data = next(item for item in results if item['id'] == self.patrol_a.pk)

        self.assertEqual(
            set(patrol_data),
            {
                'id', 'village', 'village_name', 'site', 'site_name', 'date',
                'start_time', 'end_time', 'shift_leader', 'shift_leader_name',
                'members', 'members_list', 'created_by', 'created_by_name',
                'status', 'created_at', 'updated_at',
            },
        )
        self.assertEqual(
            set(patrol_data['members_list'][0]),
            {'id', 'username', 'phone_number', 'role', 'location'},
        )

    def test_attendance_list_response_fields(self):
        results = self._results(self.client.get('/api/attendance/'))
        attendance_data = next(item for item in results if item['id'] == self.attendance.pk)

        self.assertEqual(
            set(attendance_data),
            {
                'id', 'patrol', 'patrol_info', 'member', 'member_name', 'status',
                'marked_by', 'marked_at', 'notes',
            },
        )

    def test_report_list_response_fields(self):
        results = self._results(self.client.get('/api/reports/'))
        report_data = next(item for item in results if item['id'] == self.report.pk)

        self.assertEqual(
            set(report_data),
            {
                'id', 'patrol', 'patrol_info', 'submitted_by', 'submitted_by_name',
                'observations', 'incidents', 'actions_taken', 'status',
                'current_level', 'returned_comments', 'submitted_at', 'updated_at',
            },
        )
