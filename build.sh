#!/usr/bin/env bash
# Build script for Render deployment
# This script runs during the build phase

set -o errexit  # Exit on error

echo "Starting build process..."

# Install Python dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Collect static files (required for WhiteNoise)
echo "Collecting static files..."
python manage.py collectstatic --noinput

# Run migrations
echo "Running migrations..."
python manage.py migrate --noinput

echo "Build completed successfully!"

