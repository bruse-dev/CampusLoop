# app/auth/service.py
# Provides sign-in helpers and the current user to the rest of the app.
# Called by: app/auth/routes.py, app/web/render.py, every feature routes.py

from app.auth.local_auth import ProfilePickerAuth
from app.config import AUTH_PROVIDER, DEMO_COLLEGE_ID
from app.users.repository import get_all_users_for_college, get_user_by_id


def get_auth_provider():
    if AUTH_PROVIDER == 'profile_picker':
        return ProfilePickerAuth()
    raise ValueError('Unknown auth provider')


def get_current_user():
    user_id = get_auth_provider().get_current_user_id()
    if user_id is None:
        return None
    return get_user_by_id(user_id)


def sign_in_user(user_id):
    get_auth_provider().sign_in(user_id)


def get_profiles_for_picker():
    return get_all_users_for_college(DEMO_COLLEGE_ID)


def get_login_url():
    if AUTH_PROVIDER == 'profile_picker':
        return '/profiles'
    return '/login'
