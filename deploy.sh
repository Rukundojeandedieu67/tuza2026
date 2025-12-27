#!/bin/bash
# Deployment script for IRONDO RWANDA
# This script sets up the production environment

set -e  # Exit on error

echo "Starting deployment..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install/upgrade dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create logs directory
mkdir -p logs
mkdir -p staticfiles
mkdir -p media

# Run migrations
echo "Running database migrations..."
python manage.py migrate --noinput

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

# Create superuser if needed (uncomment if needed)
# python manage.py createsuperuser --noinput || true

echo "Deployment completed successfully!"

