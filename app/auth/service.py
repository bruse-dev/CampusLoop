# app/auth/service.py
# Provides profile-picker sign-in and sign-out helpers and the current user.
# Called by: app/auth/routes.py, app/web/render.py, every feature routes.py

from app.auth.local_auth import ProfilePickerAuth
from app.config import AUTH_PROVIDER, DEMO_COLLEGE_ID
from app.users.repository import get_all_users_for_college, get_user_by_id

AUTH_PROVIDERS = ['profile_picker']


def is_valid_auth_provider():
    return AUTH_PROVIDER in AUTH_PROVIDERS


def get_auth_provider():
    if AUTH_PROVIDER == 'profile_picker':
        return ProfilePickerAuth()
    raise RuntimeError('Unknown AUTH_PROVIDER in app/config.py.')


def get_current_user():
    user_id = get_auth_provider().get_current_user_id()
    if user_id is None:
        return None
    return get_user_by_id(user_id)


def sign_in_user(user_id):
    get_auth_provider().sign_in(user_id)


def sign_out_user():
    get_auth_provider().sign_out()


def get_profiles_for_picker():
    return get_all_users_for_college(DEMO_COLLEGE_ID)
