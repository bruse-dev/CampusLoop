# app/auth/service.py
# Password-based sign-in, registration, sign-out and current-user lookup.
# Called by: app/auth/routes.py, app/web/render.py, every feature routes.py

import secrets

from flask import session
from werkzeug.security import check_password_hash, generate_password_hash

from app.config import DEMO_COLLEGE_ID
from app.users.repository import get_user_by_email, get_user_by_id, insert_user


def get_current_user():
    user_id = session.get('user_id')
    if user_id is None:
        return None
    return get_user_by_id(user_id)


def sign_in_user(user_id):
    # Clearing the session prevents a reused pre-login CSRF or session id.
    session.clear()
    session['user_id'] = user_id
    session['csrf_token'] = secrets.token_hex(16)


def sign_out_user():
    session.clear()


def authenticate_user(email, password):
    user = get_user_by_email(email.strip().lower())
    if user is None or user['password_hash'] == '':
        return None
    if not check_password_hash(user['password_hash'], password):
        return None
    return user


def is_valid_email(email):
    if len(email) > 120 or email.count('@') != 1:
        return False
    local, domain = email.split('@')
    if local == '' or '.' not in domain:
        return False
    for char in email:
        if char.isspace():
            return False
    return not domain.startswith('.') and not domain.endswith('.')


def register_user(form):
    name = form.get('name', '').strip()
    email = form.get('email', '').strip().lower()
    password = form.get('password', '')
    if name == '' or len(name) > 80:
        return None, 'Enter your name.'
    if not is_valid_email(email):
        return None, 'Enter a valid email address.'
    if len(password) < 8 or len(password) > 128:
        return None, 'Password must be at least 8 characters.'
    if get_user_by_email(email) is not None:
        return None, 'That email is already registered.'
    user_id = insert_user(name, email, DEMO_COLLEGE_ID, generate_password_hash(password))
    return user_id, ''
