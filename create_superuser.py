#!/usr/bin/env python
"""
Standalone script to create a superuser for Render deployment.
This can be run via Render's shell or added to build.sh temporarily.

Usage:
1. Set environment variables:
   - ADMIN_USERNAME
   - ADMIN_EMAIL
   - ADMIN_PASSWORD
   - ADMIN_PHONE (optional, defaults to +250788000000)
   - ADMIN_ROLE (optional, defaults to village_leader)

2. Run: python create_superuser.py

Or use the Django management command instead:
   python manage.py create_superuser_simple
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'irondo_rwanda.settings')
django.setup()

from core.models import User

def create_superuser():
    username = os.environ.get('ADMIN_USERNAME')
    email = os.environ.get('ADMIN_EMAIL')
    password = os.environ.get('ADMIN_PASSWORD')
    phone = os.environ.get('ADMIN_PHONE', '+250788000000')
    role = os.environ.get('ADMIN_ROLE', 'village_leader')
    
    if not all([username, email, password]):
        print("Error: Missing required environment variables:")
        print("  - ADMIN_USERNAME")
        print("  - ADMIN_EMAIL")
        print("  - ADMIN_PASSWORD")
        print("\nOptional:")
        print("  - ADMIN_PHONE (default: +250788000000)")
        print("  - ADMIN_ROLE (default: village_leader)")
        sys.exit(1)
    
    # Check if user already exists
    if User.objects.filter(username=username).exists():
        print(f"Superuser '{username}' already exists. Skipping.")
        return
    
    if User.objects.filter(phone_number=phone).exists():
        print(f"Phone number '{phone}' already exists. Skipping.")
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
        print(f"✓ Superuser '{username}' created successfully!")
        print(f"  - Email: {email}")
        print(f"  - Phone: {phone}")
        print(f"  - Role: {role}")
    except Exception as e:
        print(f"Error creating superuser: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    create_superuser()

