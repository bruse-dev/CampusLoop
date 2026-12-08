# app/config.py
# Settings shared by the whole app.
# Read by: app/__init__.py, app/db.py, app/auth/service.py

from pathlib import Path

PROJECT_FOLDER = Path(__file__).parent.parent
DATABASE_PATH = str(PROJECT_FOLDER / 'campusloop.db')
SECRET_KEY = 'campusloop-demo-secret'
DEMO_COLLEGE_ID = 1
AUTH_PROVIDER = 'profile_picker'
FEATURES = {'multiple_colleges': False, 'messaging': False, 'saved_items': False, 'ratings': False, 'geolocation': False}
