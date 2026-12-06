from types import SimpleNamespace

from django.contrib.auth.models import AnonymousUser
from django.test import TestCase

from core.permissions import IsHigherLevelLeader, IsShiftLeader, IsVillageLeader
from core.tests.factories import AuthorizationFixtureMixin, create_user


class DrfRolePermissionTests(AuthorizationFixtureMixin, TestCase):
    def test_role_permissions_reject_anonymous_users(self):
        request = SimpleNamespace(user=AnonymousUser())

        self.assertFalse(IsVillageLeader().has_permission(request, None))
        self.assertFalse(IsShiftLeader().has_permission(request, None))
        self.assertFalse(IsHigherLevelLeader().has_permission(request, None))

    def test_role_permissions_accept_only_matching_active_roles_and_locations(self):
        self.assertTrue(
            IsVillageLeader().has_permission(
                SimpleNamespace(user=self.users['village_a']),
                None,
            )
        )
        self.assertTrue(
            IsShiftLeader().has_permission(
                SimpleNamespace(user=self.users['shift_a']),
                None,
            )
        )
        for username in ('cell_a', 'sector_a', 'district_a'):
            self.assertTrue(
                IsHigherLevelLeader().has_permission(
                    SimpleNamespace(user=self.users[username]),
                    None,
                )
            )

        inactive = self.users['village_a']
        inactive.is_active = False
        inactive.save(update_fields=['is_active'])
        self.assertFalse(
            IsVillageLeader().has_permission(SimpleNamespace(user=inactive), None)
        )

        wrong_location = create_user(
            'wrong_location_village_role',
            role='village_leader',
            location=self.branch_a['cell'],
        )
        self.assertFalse(
            IsVillageLeader().has_permission(
                SimpleNamespace(user=wrong_location),
                None,
            )
        )
