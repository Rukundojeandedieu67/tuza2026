#!/usr/bin/env python
"""
Script to create a superuser for Render deployment.
This can be run via Render's shell or added to build.sh temporarily.
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'irondo_rwanda.settings')
django.setup()

from core.models import User

def create_superuser():
    username = os.environ.get('ADMIN_USERNAME', 'admin')
    email = os.environ.get('ADMIN_EMAIL', 'admin@irondo-rwanda.com')
    password = os.environ.get('ADMIN_PASSWORD', 'changeme123')
    
    if not User.objects.filter(username=username).exists():
        User.objects.create_superuser(
            username=username,
            email=email,
            password=password,
            phone_number='+250788000000',  # Default phone
            role='village_leader'  # Default role
        )
        print(f"Superuser '{username}' created successfully!")
    else:
        print(f"Superuser '{username}' already exists.")

if __name__ == '__main__':
    create_superuser()

