from datetime import date, time

from core.models import Location, Patrol, PatrolSite, User


def create_branch(prefix):
    district = Location.objects.create(name='%s District' % prefix, level='district')
    sector = Location.objects.create(
        name='%s Sector' % prefix,
        level='sector',
        parent=district,
    )
    cell = Location.objects.create(name='%s Cell' % prefix, level='cell', parent=sector)
    village = Location.objects.create(
        name='%s Village' % prefix,
        level='village',
        parent=cell,
    )
    return {
        'district': district,
        'sector': sector,
        'cell': cell,
        'village': village,
    }


def create_user(username, role='member', location=None, **extra_fields):
    suffix = User.objects.count() + 1
    return User.objects.create_user(
        username=username,
        password='test-password',
        phone_number='+25078%07d' % suffix,
        role=role,
        location=location,
        **extra_fields
    )


def create_patrol(village, shift_leader=None, created_by=None, members=(), status='scheduled'):
    site = PatrolSite.objects.create(name='%s Patrol Site' % village.name, village=village)
    patrol = Patrol.objects.create(
        village=village,
        site=site,
        date=date(2026, 12, 1),
        start_time=time(20, 0),
        end_time=time(22, 0),
        shift_leader=shift_leader,
        created_by=created_by,
        status=status,
    )
    patrol.members.set(members)
    return patrol


class AuthorizationFixtureMixin:
    def setUp(self):
        super().setUp()

        self.branch_a = create_branch('A')
        self.village_a_sibling = Location.objects.create(
            name='A Village 1B',
            level='village',
            parent=self.branch_a['cell'],
        )
        self.cell_a2 = Location.objects.create(
            name='A Cell 2',
            level='cell',
            parent=self.branch_a['sector'],
        )
        self.village_a2 = Location.objects.create(
            name='A Village 2',
            level='village',
            parent=self.cell_a2,
        )
        self.sector_a2 = Location.objects.create(
            name='A Sector 2',
            level='sector',
            parent=self.branch_a['district'],
        )
        self.cell_a3 = Location.objects.create(
            name='A Cell 3',
            level='cell',
            parent=self.sector_a2,
        )
        self.village_a3 = Location.objects.create(
            name='A Village 3',
            level='village',
            parent=self.cell_a3,
        )
        self.branch_b = create_branch('B')

        self.users = {
            'member_a': create_user('member_a', location=self.branch_a['village']),
            'member_a_sibling': create_user(
                'member_a_sibling',
                location=self.village_a_sibling,
            ),
            'member_a2': create_user('member_a2', location=self.village_a2),
            'member_a3': create_user('member_a3', location=self.village_a3),
            'member_b': create_user('member_b', location=self.branch_b['village']),
            'shift_a': create_user(
                'shift_a',
                role='shift_leader',
                location=self.branch_a['village'],
            ),
            'shift_a_sibling': create_user(
                'shift_a_sibling',
                role='shift_leader',
                location=self.village_a_sibling,
            ),
            'shift_a2': create_user(
                'shift_a2',
                role='shift_leader',
                location=self.village_a2,
            ),
            'shift_a3': create_user(
                'shift_a3',
                role='shift_leader',
                location=self.village_a3,
            ),
            'shift_b': create_user(
                'shift_b',
                role='shift_leader',
                location=self.branch_b['village'],
            ),
            'village_a': create_user(
                'village_a',
                role='village_leader',
                location=self.branch_a['village'],
            ),
            'village_a_sibling': create_user(
                'village_a_sibling',
                role='village_leader',
                location=self.village_a_sibling,
            ),
            'village_a2': create_user(
                'village_a2',
                role='village_leader',
                location=self.village_a2,
            ),
            'village_a3': create_user(
                'village_a3',
                role='village_leader',
                location=self.village_a3,
            ),
            'village_b': create_user(
                'village_b',
                role='village_leader',
                location=self.branch_b['village'],
            ),
            'cell_a': create_user(
                'cell_a',
                role='cell_leader',
                location=self.branch_a['cell'],
            ),
            'cell_a2': create_user(
                'cell_a2',
                role='cell_leader',
                location=self.cell_a2,
            ),
            'cell_b': create_user(
                'cell_b',
                role='cell_leader',
                location=self.branch_b['cell'],
            ),
            'sector_a': create_user(
                'sector_a',
                role='sector_leader',
                location=self.branch_a['sector'],
            ),
            'sector_a2': create_user(
                'sector_a2',
                role='sector_leader',
                location=self.sector_a2,
            ),
            'sector_b': create_user(
                'sector_b',
                role='sector_leader',
                location=self.branch_b['sector'],
            ),
            'district_a': create_user(
                'district_a',
                role='district_leader',
                location=self.branch_a['district'],
            ),
            'district_b': create_user(
                'district_b',
                role='district_leader',
                location=self.branch_b['district'],
            ),
        }

        self.patrol_a = create_patrol(
            self.branch_a['village'],
            shift_leader=self.users['shift_a'],
            created_by=self.users['village_a'],
            members=[self.users['member_a']],
        )
        self.patrol_a_sibling = create_patrol(
            self.village_a_sibling,
            shift_leader=self.users['shift_a_sibling'],
            created_by=self.users['village_a_sibling'],
            members=[self.users['member_a_sibling']],
        )
        self.patrol_a2 = create_patrol(
            self.village_a2,
            shift_leader=self.users['shift_a2'],
            created_by=self.users['village_a2'],
            members=[self.users['member_a2']],
        )
        self.patrol_a3 = create_patrol(
            self.village_a3,
            shift_leader=self.users['shift_a3'],
            created_by=self.users['village_a3'],
            members=[self.users['member_a3']],
        )
        self.patrol_b = create_patrol(
            self.branch_b['village'],
            shift_leader=self.users['shift_b'],
            created_by=self.users['village_b'],
            members=[self.users['member_b']],
        )
