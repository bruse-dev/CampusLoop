# app/config.py
# Environment-based settings shared by the whole app.
# Read by: app/__init__.py, app/db.py, app/auth/routes.py, app/auth/service.py

import os
from pathlib import Path

PROJECT_FOLDER = Path(__file__).parent.parent
DEMO_COLLEGE_ID = 1
PRODUCTION = os.environ.get('RENDER') == 'true' or os.environ.get('FLASK_ENV') == 'production'


def env_flag(name, default=False):
    value = os.environ.get(name, '').strip().lower()
    if value == '':
        return default
    return value in ('1', 'true', 'yes', 'on')


def get_secret_key():
    key = os.environ.get('SECRET_KEY', '').strip()
    if PRODUCTION and not key:
        raise RuntimeError('SECRET_KEY must be set in production')
    if key:
        return key
    return 'campusloop-demo-secret'


SECRET_KEY = get_secret_key()
DATABASE_PATH = os.environ.get('DATABASE_PATH', '').strip()
if not DATABASE_PATH:
    DATABASE_PATH = str(PROJECT_FOLDER / 'data' / 'campusloop.db')
UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', '').strip()
if not UPLOAD_FOLDER:
    UPLOAD_FOLDER = str(PROJECT_FOLDER / 'data' / 'uploads')
MAX_PHOTO_BYTES = 2 * 1024 * 1024
SESSION_COOKIE_SECURE = env_flag('SESSION_COOKIE_SECURE', PRODUCTION)
