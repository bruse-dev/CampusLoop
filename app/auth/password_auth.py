# app/auth/password_auth.py
# Stores the signed-in user in the Flask session for password login.
# Called by: app/auth/service.py

from flask import session

from app.auth.base import AuthProvider


class PasswordAuth(AuthProvider):
    def get_current_user_id(self):
        return session.get('user_id')

    def sign_in(self, user_id):
        session['user_id'] = user_id

    def sign_out(self):
        session.pop('user_id', None)
