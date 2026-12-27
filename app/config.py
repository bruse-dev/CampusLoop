# app/config.py
# Settings shared by the whole app.
# Read by: app/__init__.py, app/db.py, app/auth/routes.py, app/auth/service.py

from pathlib import Path

PROJECT_FOLDER = Path(__file__).parent.parent
DATABASE_PATH = str(PROJECT_FOLDER / 'data' / 'campusloop.db')
SECRET_KEY = 'campusloop-demo-secret'
DEMO_COLLEGE_ID = 1
