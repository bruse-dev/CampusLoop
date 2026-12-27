# app/auth/service.py
# Provides profile-picker sign-in and sign-out helpers and the current user.
# Called by: app/auth/routes.py, app/web/render.py, every feature routes.py

from flask import session

from app.config import DEMO_COLLEGE_ID
from app.users.repository import get_all_users_for_college, get_user_by_id


def get_current_user():
    user_id = session.get('user_id')
    if user_id is None:
        return None
    return get_user_by_id(user_id)


def sign_in_user(user_id):
    session['user_id'] = user_id


def sign_out_user():
    session.pop('user_id', None)


def get_profiles_for_picker():
    return get_all_users_for_college(DEMO_COLLEGE_ID)
