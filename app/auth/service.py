# app/auth/service.py
# Provides sign-in helpers and the current user to the rest of the app.
# Called by: app/auth/routes.py, app/web/render.py, every feature routes.py

from datetime import datetime

from werkzeug.security import check_password_hash, generate_password_hash

from app.auth.local_auth import ProfilePickerAuth
from app.auth.password_auth import PasswordAuth
from app.config import AUTH_PROVIDER, DEMO_COLLEGE_ID
from app.users.repository import (get_all_users_for_college, get_user_by_email,
                                  get_user_by_id, insert_user)


def get_auth_provider():
    if AUTH_PROVIDER == 'profile_picker':
        return ProfilePickerAuth()
    if AUTH_PROVIDER == 'password':
        return PasswordAuth()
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


def register_user(form):
    name = form.get('name', '').strip()
    email = form.get('email', '').strip().lower()
    password = form.get('password', '')
    if name == '':
        return 'Name is required.'
    if email == '' or '@' not in email:
        return 'Enter a valid email.'
    if len(password) < 8:
        return 'Password must be at least 8 characters.'
    if get_user_by_email(email) is not None:
        return 'This email is already registered.'
    now = datetime.now().strftime('%Y-%m-%dT%H:%M:%S')
    insert_user(name, email, generate_password_hash(password), DEMO_COLLEGE_ID, now)
    return ''


def login_user(form):
    email = form.get('email', '').strip().lower()
    password = form.get('password', '')
    user = get_user_by_email(email)
    if user is None or check_password_hash(user['password_hash'], password) is False:
        return 'Wrong email or password.'
    sign_in_user(user['id'])
    return ''


def sign_out_user():
    get_auth_provider().sign_out()
