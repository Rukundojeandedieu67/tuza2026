"""
Settings module that loads the appropriate settings based on environment.
"""
from decouple import config
import os

# Determine which settings to load based on environment
ENVIRONMENT = config('DJANGO_ENV', default='development')

if ENVIRONMENT == 'production':
    from .production import *
else:
    from .development import *

