from django.test import TestCase

from core.models import Attendance, PatrolReport
from core.tests.factories import AuthorizationFixtureMixin


class CoreModelRelationshipTests(AuthorizationFixtureMixin, TestCase):
    def test_user_role_and_location_relationships(self):
        member = self.users['member_a']

        self.assertEqual(member.role, 'member')
        self.assertEqual(member.location, self.branch_a['village'])
        self.assertIn(member, self.branch_a['village'].users.all())
        self.assertEqual(self.branch_a['village'].parent, self.branch_a['cell'])

    def test_patrol_shift_leader_and_member_relationships(self):
        self.assertEqual(self.patrol_a.shift_leader, self.users['shift_a'])
        self.assertEqual(self.patrol_a.created_by, self.users['village_a'])
        self.assertIn(self.users['member_a'], self.patrol_a.members.all())
        self.assertIn(self.patrol_a, self.users['shift_a'].assigned_patrols.all())

    def test_attendance_and_report_relationships(self):
        attendance = Attendance.objects.create(
            patrol=self.patrol_a,
            member=self.users['member_a'],
            marked_by=self.users['shift_a'],
            status='present',
        )
        report = PatrolReport.objects.create(
            patrol=self.patrol_a2,
            submitted_by=self.users['shift_a2'],
            observations='Patrol completed without incident.',
            status='submitted',
        )

        self.assertEqual(attendance.patrol, self.patrol_a)
        self.assertEqual(attendance.member, self.users['member_a'])
        self.assertEqual(attendance.marked_by, self.users['shift_a'])
        self.assertEqual(report.patrol.report, report)
        self.assertEqual(report.submitted_by, self.users['shift_a2'])
