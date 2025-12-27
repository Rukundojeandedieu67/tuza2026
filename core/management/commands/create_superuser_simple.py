"""
Simple command to create superuser via environment variables.
Useful for Render deployment where you can set env vars.

Set these environment variables:
- ADMIN_USERNAME
- ADMIN_EMAIL
- ADMIN_PASSWORD
- ADMIN_PHONE (optional, defaults to +250788000000)
- ADMIN_ROLE (optional, defaults to village_leader)

Usage: python manage.py create_superuser_simple
"""
from django.core.management.base import BaseCommand
from core.models import User
import os


class Command(BaseCommand):
    help = 'Create a superuser from environment variables (for Render deployment)'

    def handle(self, *args, **options):
        username = os.environ.get('ADMIN_USERNAME')
        email = os.environ.get('ADMIN_EMAIL')
        password = os.environ.get('ADMIN_PASSWORD')
        phone = os.environ.get('ADMIN_PHONE', '+250788000000')
        role = os.environ.get('ADMIN_ROLE', 'village_leader')
        
        if not all([username, email, password]):
            self.stdout.write(self.style.ERROR('Error: Missing required environment variables:'))
            self.stdout.write('  - ADMIN_USERNAME')
            self.stdout.write('  - ADMIN_EMAIL')
            self.stdout.write('  - ADMIN_PASSWORD')
            self.stdout.write('')
            self.stdout.write('Optional:')
            self.stdout.write('  - ADMIN_PHONE (default: +250788000000)')
            self.stdout.write('  - ADMIN_ROLE (default: village_leader)')
            return
        
        # Check if user already exists
        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.WARNING(f'Superuser "{username}" already exists. Skipping.'))
            return
        
        if User.objects.filter(phone_number=phone).exists():
            self.stdout.write(self.style.WARNING(f'Phone number "{phone}" already exists. Skipping.'))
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

