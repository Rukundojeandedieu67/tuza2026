"""
Django management command to create a superuser with custom fields.
Usage: python manage.py createsuperuser_custom
"""
from django.core.management.base import BaseCommand
from django.core.management import call_command
from core.models import User
import getpass


class Command(BaseCommand):
    help = 'Create a superuser with custom fields (phone number and role)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--username',
            type=str,
            help='Username for the superuser',
        )
        parser.add_argument(
            '--email',
            type=str,
            help='Email for the superuser',
        )
        parser.add_argument(
            '--phone',
            type=str,
            help='Phone number for the superuser (format: +250XXXXXXXXX)',
        )
        parser.add_argument(
            '--role',
            type=str,
            choices=['member', 'shift_leader', 'village_leader', 'cell_leader', 'sector_leader', 'district_leader'],
            default='village_leader',
            help='Role for the superuser (default: village_leader)',
        )
        parser.add_argument(
            '--noinput',
            action='store_true',
            help='Run in non-interactive mode (requires all arguments)',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Creating superuser...'))
        
        # Interactive mode
        if not options['noinput']:
            username = options.get('username') or input('Username: ')
            email = options.get('email') or input('Email address: ')
            phone = options.get('phone') or input('Phone number (+250XXXXXXXXX): ')
            password = getpass.getpass('Password: ')
            password_confirm = getpass.getpass('Password (again): ')
            
            if password != password_confirm:
                self.stdout.write(self.style.ERROR('Error: Passwords do not match.'))
                return
            
            role = options.get('role') or input('Role [village_leader]: ') or 'village_leader'
        else:
            # Non-interactive mode
            username = options.get('username')
            email = options.get('email')
            phone = options.get('phone')
            password = options.get('password')
            role = options.get('role', 'village_leader')
            
            if not all([username, email, phone, password]):
                self.stdout.write(self.style.ERROR('Error: All fields required in non-interactive mode.'))
                self.stdout.write('Required: --username, --email, --phone, --password')
                return
        
        # Check if user already exists
        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.ERROR(f'Error: Username "{username}" already exists.'))
            return
        
        if User.objects.filter(phone_number=phone).exists():
            self.stdout.write(self.style.ERROR(f'Error: Phone number "{phone}" already exists.'))
            return
        
        # Create superuser
        try:
            user = User.objects.create_superuser(
                username=username,
                email=email,
                password=password,
                phone_number=phone,
                role=role
            )
            self.stdout.write(self.style.SUCCESS(f'Superuser "{username}" created successfully!'))
            self.stdout.write(f'  - Email: {email}')
            self.stdout.write(f'  - Phone: {phone}')
            self.stdout.write(f'  - Role: {role}')
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error creating superuser: {str(e)}'))

